package main

import (
	"context"
	"crypto/ed25519"
	"crypto/rand"
	"crypto/sha256"
	"crypto/subtle"
	"encoding/base64"
	"encoding/hex"
	"errors"
	"fmt"
	"regexp"
	"strings"
	"sync"
	"time"
	"unicode"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
	"golang.org/x/crypto/argon2"
	"golang.org/x/text/unicode/norm"
)

// Dit : une phrase pour le joueur. Toute autre erreur reste dans le journal, il ne voit que « reessayez ».
type Dit string

func (d Dit) Error() string { return string(d) }

const (
	erreurIdent   = Dit("Identifiant ou mot de passe incorrect")
	erreurSession = Dit("Reconnectez-vous")
	erreurInterne = Dit("Le service a eu un souci : réessayez dans un instant")
)

// ------------------------------------------------------------------ Mots de passe
// Argon2id avec les valeurs conseillees par l'OWASP. Deux calculs a la fois au plus : chacun prend 19 Mo.
var guichet = make(chan struct{}, 2)

func derive(mdp string, sel []byte) []byte {
	guichet <- struct{}{}
	defer func() { <-guichet }()
	return argon2.IDKey([]byte(norm.NFKC.String(mdp)), sel, 2, 19*1024, 1, 32)
}

func hache(mdp string) string {
	sel := hasard(16)
	return "argon2id$2$19456$1$" + base64.RawStdEncoding.EncodeToString(sel) + "$" + base64.RawStdEncoding.EncodeToString(derive(mdp, sel))
}

func verifie(mdp, garde string) bool {
	p := strings.Split(garde, "$")
	if len(p) != 6 || p[0] != "argon2id" {
		return false
	}
	sel, e1 := base64.RawStdEncoding.DecodeString(p[4])
	h, e2 := base64.RawStdEncoding.DecodeString(p[5])
	return e1 == nil && e2 == nil && subtle.ConstantTimeCompare(derive(mdp, sel), h) == 1
}

// leurre : un compte qui n'existe pas prend autant de temps a refuser qu'un mauvais mot de passe.
var leurre = sync.OnceValue(func() string { return hache("personne") })

func hasard(n int) []byte {
	o := make([]byte, n)
	if _, err := rand.Read(o); err != nil {
		panic(err)
	}
	return o
}

func jeton() string { return hex.EncodeToString(hasard(16)) }

func empreinte(jeton string) []byte { h := sha256.Sum256([]byte(jeton)); return h[:] }

// codeSecours : seize lettres et chiffres faciles a recopier, par groupes de quatre.
func codeSecours() string {
	const a = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789" // 32 signes : ni I, ni O, ni 0, ni 1
	s := ""
	for i, x := range hasard(16) {
		if i > 0 && i%4 == 0 {
			s += "-"
		}
		s += string(a[x&31])
	}
	return s
}

func propreSecours(s string) string {
	return strings.Map(func(r rune) rune {
		if r = unicode.ToUpper(r); r >= 'A' && r <= 'Z' || r >= '0' && r <= '9' {
			return r
		}
		return -1
	}, s)
}

// ------------------------------------------------------------------ Regles
var (
	formeIdent  = regexp.MustCompile(`^[a-z0-9][a-z0-9_.\-]{3,23}$`)
	formePseudo = regexp.MustCompile(`^[\p{Latin}0-9][\p{Latin}0-9 _.\-]*[\p{Latin}0-9]$`)
	tropSimples = map[string]bool{"12345678": true, "123456789": true, "1234567890": true, "password": true, "motdepasse": true, "azertyuiop": true, "qwertyuiop": true, "azerty123": true, "qwerty123": true, "password1": true, "iloveyou": true, "11111111": true, "00000000": true, "abcd1234": true, "mobaarena": true, "football": true, "princess": true, "doudou123": true}
)

func clePseudo(s string) string {
	var b strings.Builder
	for _, r := range norm.NFKD.String(strings.ToLower(s)) {
		if unicode.IsLetter(r) || unicode.IsDigit(r) {
			b.WriteRune(r)
		}
	}
	return b.String()
}

func regleIdent(s string) (string, error) {
	s = strings.ToLower(strings.TrimSpace(s))
	if !formeIdent.MatchString(s) {
		return "", Dit("L’identifiant doit avoir de 4 à 24 lettres sans accent, chiffres, points ou tirets")
	}
	return s, nil
}

func reglePseudo(s string) (string, error) {
	s = strings.Join(strings.Fields(norm.NFC.String(s)), " ")
	if n := len([]rune(s)); n < 3 || n > 16 {
		return "", Dit("Le pseudo doit avoir de 3 à 16 caractères")
	}
	if !formePseudo.MatchString(s) || len(clePseudo(s)) < 3 {
		return "", Dit("Le pseudo ne peut contenir que des lettres, des chiffres, des espaces et des tirets")
	}
	return s, nil
}

func regleMdp(mdp, ident, pseudo string) error {
	n := len([]rune(mdp))
	if n < 8 {
		return Dit("Le mot de passe doit avoir au moins 8 caractères")
	}
	if n > 128 {
		return Dit("Ce mot de passe est trop long")
	}
	b := strings.ToLower(mdp)
	if tropSimples[b] || b == ident || b == strings.ToLower(pseudo) {
		return Dit("Ce mot de passe est trop facile à deviner")
	}
	return nil
}

// ------------------------------------------------------------------ Freins : au plus « max » essais par « duree », pour chaque cle
type Frein struct {
	mu    sync.Mutex
	max   int
	duree time.Duration
	vus   map[string][]time.Time
}

func nouveauFrein(max int, duree time.Duration) *Frein {
	return &Frein{max: max, duree: duree, vus: map[string][]time.Time{}}
}

func (f *Frein) recents(cle string, now time.Time) []time.Time {
	l := f.vus[cle]
	i := 0
	for i < len(l) && now.Sub(l[i]) > f.duree {
		i++
	}
	return l[i:]
}

// Passe compte un essai et dit s'il est permis.
func (f *Frein) Passe(cle string) bool {
	f.mu.Lock()
	defer f.mu.Unlock()
	now := time.Now()
	if len(f.vus) > 20000 {
		for k := range f.vus {
			if len(f.recents(k, now)) == 0 {
				delete(f.vus, k)
			}
		}
	}
	l := f.recents(cle, now)
	if len(l) >= f.max {
		f.vus[cle] = l
		return false
	}
	f.vus[cle] = append(l, now)
	return true
}

// Rend un essai qui a reussi : a plusieurs derriere une meme adresse, les bonnes connexions ne bloquent personne.
func (f *Frein) Rend(cle string) {
	f.mu.Lock()
	if n := len(f.vus[cle]); n > 0 {
		f.vus[cle] = f.vus[cle][:n-1]
	}
	f.mu.Unlock()
}

func (f *Frein) Oublie(cle string) { f.mu.Lock(); delete(f.vus, cle); f.mu.Unlock() }

// ------------------------------------------------------------------ Inscription, connexion
type Comptes struct {
	b                          *Base
	parIP, parCompte, creation *Frein
	epicube                    ed25519.PublicKey // cle publique d'Epicube ; nulle, les comptes sont tenus ici
	hub                        *hubEpicube       // et son service de comptes
}

func nouveauxComptes(b *Base) *Comptes {
	return &Comptes{b: b, parIP: nouveauFrein(30, 10*time.Minute), parCompte: nouveauFrein(8, 10*time.Minute), creation: nouveauFrein(6, time.Hour)}
}

type Identite struct {
	ID     int64
	Pseudo string
}

// Inscrit cree le compte. Le code de secours n'est montre qu'ici : seule son empreinte est gardee.
func (c *Comptes) Inscrit(ctx context.Context, ip, ident, pseudo, mdp string) (Identite, string, error) {
	ident, err := regleIdent(ident)
	if err != nil {
		return Identite{}, "", err
	}
	if pseudo, err = reglePseudo(pseudo); err != nil {
		return Identite{}, "", err
	}
	if err = regleMdp(mdp, ident, pseudo); err != nil {
		return Identite{}, "", err
	}
	if !c.parIP.Passe(ip) {
		return Identite{}, "", Dit("Trop d’essais : attendez quelques minutes")
	}
	var pris1, pris2 bool
	if err = c.b.QueryRow(ctx, "select exists(select 1 from comptes where identifiant = $1), exists(select 1 from comptes where pseudo_cle = $2)", ident, clePseudo(pseudo)).Scan(&pris1, &pris2); err != nil {
		return Identite{}, "", err
	}
	if pris1 {
		return Identite{}, "", Dit("Cet identifiant est déjà pris")
	}
	if pris2 {
		return Identite{}, "", Dit("Ce pseudo est déjà pris")
	}
	if !c.creation.Passe(ip) {
		return Identite{}, "", Dit("Trop de comptes créés d’ici : réessayez dans une heure")
	}
	code := codeSecours()
	id := Identite{Pseudo: pseudo}
	h, hs := hache(mdp), hache(propreSecours(code))
	err = pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error {
		if err := t.QueryRow(ctx, "insert into comptes (identifiant, pseudo, pseudo_cle, mot_de_passe, secours) values ($1, $2, $3, $4, $5) returning id", ident, pseudo, clePseudo(pseudo), h, hs).Scan(&id.ID); err != nil {
			return err
		}
		_, err := t.Exec(ctx, "insert into profils (compte) values ($1)", id.ID)
		return err
	})
	var pg *pgconn.PgError
	if errors.As(err, &pg) && pg.Code == "23505" { // deux personnes au meme instant
		return Identite{}, "", Dit("Ce pseudo est déjà pris")
	}
	if err != nil {
		return Identite{}, "", err
	}
	return id, code, nil
}

func (c *Comptes) Connecte(ctx context.Context, ip, ident, mdp string) (Identite, error) {
	ident = strings.ToLower(strings.TrimSpace(ident))
	if len(ident) > 64 || len(mdp) > 1024 {
		return Identite{}, erreurIdent
	}
	if !c.parIP.Passe(ip) || !c.parCompte.Passe(ident) {
		return Identite{}, Dit("Trop d’essais : attendez quelques minutes")
	}
	var id Identite
	var h string
	err := c.b.QueryRow(ctx, "select id, pseudo, mot_de_passe from comptes where identifiant = $1", ident).Scan(&id.ID, &id.Pseudo, &h)
	if errors.Is(err, pgx.ErrNoRows) {
		verifie(mdp, leurre())
		return Identite{}, erreurIdent
	}
	if err != nil {
		return Identite{}, err
	}
	if !verifie(mdp, h) {
		return Identite{}, erreurIdent
	}
	c.parCompte.Oublie(ident)
	c.parIP.Rend(ip)
	return id, c.permis(ctx, id.ID)
}

func (c *Comptes) permis(ctx context.Context, id int64) error {
	var j *time.Time
	var m string
	if err := c.b.QueryRow(ctx, "select banni_jusqua, banni_motif from comptes where id = $1", id).Scan(&j, &m); err != nil {
		return err
	}
	if j != nil && j.After(time.Now()) {
		return Dit("Ce compte est suspendu jusqu’au " + j.Format("02/01/2006"))
	}
	return nil
}

// OuvreSession rend un jeton que le jeu garde pour revenir sans retaper le mot de passe.
func (c *Comptes) OuvreSession(ctx context.Context, id int64) (string, error) {
	j := hex.EncodeToString(hasard(32))
	_, err := c.b.Exec(ctx, "insert into sessions (jeton, compte, expire) select $1, id, now() + case when epicube is null then interval '30 days' else interval '"+sessionEpicube+"' end from comptes where id = $2", empreinte(j), id)
	return j, err
}

func (c *Comptes) Reprend(ctx context.Context, ip, jeton string) (Identite, error) {
	if len(jeton) != 64 { // pas de frein ici : un jeton de 256 bits ne se devine pas, et un refus deconnecterait pour de bon
		return Identite{}, erreurSession
	}
	var id Identite
	err := c.b.QueryRow(ctx, "update sessions s set expire = case when c.epicube is null then now() + interval '30 days' else s.expire end from comptes c where s.jeton = $1 and s.expire > now() and c.id = s.compte returning c.id, c.pseudo", empreinte(jeton)).Scan(&id.ID, &id.Pseudo)
	if errors.Is(err, pgx.ErrNoRows) {
		return Identite{}, erreurSession
	}
	if err != nil {
		return Identite{}, err
	}
	return id, c.permis(ctx, id.ID)
}

func (c *Comptes) FermeSession(ctx context.Context, jeton string) {
	c.b.Exec(ctx, "delete from sessions where jeton = $1", empreinte(jeton))
}

// Secours change le mot de passe avec le code donne a l'inscription, et rend un nouveau code.
func (c *Comptes) Secours(ctx context.Context, ip, ident, code, mdp string) (Identite, string, error) {
	ident = strings.ToLower(strings.TrimSpace(ident))
	if !c.parIP.Passe(ip) || !c.parCompte.Passe(ident) {
		return Identite{}, "", Dit("Trop d’essais : attendez quelques minutes")
	}
	var id Identite
	var h string
	err := c.b.QueryRow(ctx, "select id, pseudo, secours from comptes where identifiant = $1", ident).Scan(&id.ID, &id.Pseudo, &h)
	faux := Dit("Identifiant ou code de secours incorrect")
	if errors.Is(err, pgx.ErrNoRows) {
		verifie(code, leurre())
		return Identite{}, "", faux
	}
	if err != nil {
		return Identite{}, "", err
	}
	if !verifie(propreSecours(code), h) {
		return Identite{}, "", faux
	}
	if err := regleMdp(mdp, ident, id.Pseudo); err != nil {
		return Identite{}, "", err
	}
	if err := c.permis(ctx, id.ID); err != nil {
		return Identite{}, "", err
	}
	neuf := codeSecours()
	hm, hs := hache(mdp), hache(propreSecours(neuf))
	err = pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error {
		if _, err := t.Exec(ctx, "update comptes set mot_de_passe = $2, secours = $3 where id = $1", id.ID, hm, hs); err != nil {
			return err
		}
		_, err := t.Exec(ctx, "delete from sessions where compte = $1", id.ID)
		return err
	})
	return id, neuf, err
}

// ChangeMdp demande l'ancien mot de passe et ferme les autres sessions.
func (c *Comptes) ChangeMdp(ctx context.Context, id int64, ancien, neuf, garde string) error {
	if ep, pseudo, err := c.estEpicube(ctx, id); err != nil {
		return err
	} else if ep {
		return c.epicubeChangeMdp(ctx, id, pseudo, ancien, neuf, garde)
	}
	var ident, pseudo, h string
	if err := c.b.QueryRow(ctx, "select identifiant, pseudo, mot_de_passe from comptes where id = $1", id).Scan(&ident, &pseudo, &h); err != nil {
		return err
	}
	if !c.parCompte.Passe(ident) {
		return Dit("Trop d’essais : attendez quelques minutes")
	}
	if !verifie(ancien, h) {
		return Dit("L’ancien mot de passe est incorrect")
	}
	if err := regleMdp(neuf, ident, pseudo); err != nil {
		return err
	}
	c.parCompte.Oublie(ident)
	hm := hache(neuf)
	return pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error {
		if _, err := t.Exec(ctx, "update comptes set mot_de_passe = $2 where id = $1", id, hm); err != nil {
			return err
		}
		_, err := t.Exec(ctx, "delete from sessions where compte = $1 and jeton <> $2", id, empreinte(garde))
		return err
	})
}

// Supprime efface le compte et tout ce qui s'y rattache. Le compte Epicube lui-meme reste : il sert aussi ailleurs.
func (c *Comptes) Supprime(ctx context.Context, id int64, mdp string) error {
	if ep, pseudo, err := c.estEpicube(ctx, id); err != nil {
		return err
	} else if ep {
		jeton, err := c.memeEpicube(ctx, id, pseudo, mdp, Dit("Mot de passe incorrect"))
		if err != nil {
			return err
		}
		c.hub.quitte(jeton)
		_, err = c.b.Exec(ctx, "delete from comptes where id = $1", id)
		return err
	}
	var ident, h string
	if err := c.b.QueryRow(ctx, "select identifiant, mot_de_passe from comptes where id = $1", id).Scan(&ident, &h); err != nil {
		return err
	}
	if !c.parCompte.Passe(ident) {
		return Dit("Trop d’essais : attendez quelques minutes")
	}
	if !verifie(mdp, h) {
		return Dit("Mot de passe incorrect")
	}
	_, err := c.b.Exec(ctx, "delete from comptes where id = $1", id)
	return err
}

func (i Identite) String() string { return fmt.Sprintf("%s (%d)", i.Pseudo, i.ID) }
