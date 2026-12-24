package main

import (
	"context"
	"crypto/ed25519"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"regexp"
	"strings"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgconn"
)

// Compte Epicube. Epicube Hub lance le jeu avec un jeton signe : un JWT EdDSA qui porte le numero du compte, le pseudo, une date de fin et
// la cle publique de la session. Le service le verifie avec la seule cle publique d'Epicube, sans jamais le contacter ni voir de mot de passe.
// Un jeton intercepte ne sert a rien : il faut aussi signer le defi du service avec la cle privee de la session, que seul le jeu detient.

// sessionEpicube : on reste connecte un mois. Ensuite, le mot de passe est redemande : c'est Epicube qui dit si le compte est encore ouvert.
const sessionEpicube = "30 days"

var formeEpicube = regexp.MustCompile(`^[A-Za-z0-9_-]{3,16}$`)
var formeUuid = regexp.MustCompile(`^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$`)

// lUrl accepte les deux ecritures du base64 des adresses, avec ou sans « = ».
func lUrl(s string) ([]byte, error) {
	return base64.RawURLEncoding.DecodeString(strings.TrimRight(strings.TrimSpace(s), "="))
}

func cleEpicube(s string) (ed25519.PublicKey, error) {
	if s == "" {
		return nil, nil
	}
	o, err := lUrl(s)
	if err != nil || len(o) != ed25519.PublicKeySize {
		return nil, errors.New("« epicube » : clé publique illisible (32 octets en base64 attendus)")
	}
	return o, nil
}

// CompteEpicube : ce que dit un jeton verifie.
type CompteEpicube struct {
	Uuid, Pseudo string
}

// preuveEpicube : ce que le jeu signe. L'adresse du service en fait partie : une preuve donnee ailleurs ne vaut rien ici.
func preuveEpicube(hote, defi string) []byte {
	return []byte("moba-arena/central/1\n" + strings.ToLower(hote) + "\n" + defi)
}

func litEpicube(service ed25519.PublicKey, jeton, preuve, hote, defi string, now time.Time) (CompteEpicube, error) {
	var c CompteEpicube
	p := strings.Split(strings.TrimSpace(jeton), ".")
	if service == nil || len(jeton) > 4096 || len(p) != 3 || defi == "" {
		return c, erreurSession
	}
	tete, e1 := lUrl(p[0])
	corps, e2 := lUrl(p[1])
	signe, e3 := lUrl(p[2])
	if errors.Join(e1, e2, e3) != nil || len(signe) != ed25519.SignatureSize || !ed25519.Verify(service, []byte(p[0]+"."+p[1]), signe) {
		return c, erreurSession
	}
	var h struct {
		Alg string `json:"alg"`
	}
	var d struct {
		Sub  string `json:"sub"`
		Name string `json:"name"`
		Exp  int64  `json:"exp"`
		Key  string `json:"key"`
	}
	if json.Unmarshal(tete, &h) != nil || h.Alg != "EdDSA" || json.Unmarshal(corps, &d) != nil {
		return c, erreurSession
	}
	if d.Exp <= now.Unix() {
		return c, erreurSession
	}
	cle, err := lUrl(d.Key)
	if err != nil || len(cle) != ed25519.PublicKeySize {
		return c, erreurSession
	}
	s, err := lUrl(preuve)
	if err != nil || len(s) != ed25519.SignatureSize || !ed25519.Verify(cle, preuveEpicube(hote, defi), s) {
		return c, erreurSession
	}
	c = CompteEpicube{Uuid: strings.ToLower(d.Sub), Pseudo: d.Name}
	if !formeUuid.MatchString(c.Uuid) || !formeEpicube.MatchString(c.Pseudo) {
		return CompteEpicube{}, erreurSession
	}
	return c, nil
}

func nouveauDefi() string { return hex.EncodeToString(hasard(32)) }

// cle : ce qui rend un pseudo unique. Chez Epicube, « Jean_1 » et « Jean1 » sont deux personnes ; ailleurs, deux noms trop proches sont le meme.
func (c *Comptes) cle(pseudo string) string {
	if c.epicube != nil {
		return strings.ToLower(strings.TrimSpace(pseudo))
	}
	return clePseudo(pseudo)
}

// Epicube entre avec le jeton donne par Epicube Hub au lancement du jeu : rien a taper.
func (c *Comptes) Epicube(ctx context.Context, ip, jeton, preuve, hote, defi string) (Identite, error) {
	if !c.parIP.Passe(ip) {
		return Identite{}, Dit("Trop d’essais : attendez quelques minutes")
	}
	e, err := litEpicube(c.epicube, jeton, preuve, hote, defi, time.Now())
	if err != nil {
		return Identite{}, err
	}
	c.parIP.Rend(ip)
	return c.trouveEpicube(ctx, e)
}

// dejaPris : la base refuse deux fois la meme valeur.
func dejaPris(err error) bool {
	var pg *pgconn.PgError
	return errors.As(err, &pg) && pg.Code == "23505"
}

func ouvreEpicube(ctx context.Context, t pgx.Tx, e CompteEpicube, cle string, id *Identite) error {
	// Epicube decide des pseudos : si un autre compte porte encore celui-ci, c'est qu'il en a change ou qu'il n'existe plus.
	// Il recoit un nom d'attente, et reprendra le sien a sa prochaine connexion.
	if _, err := t.Exec(ctx, `update comptes set pseudo = 'joueur_' || id, pseudo_cle = '?' || id where pseudo_cle = $1 and epicube is distinct from $2::uuid`, cle, e.Uuid); err != nil {
		return err
	}
	err := t.QueryRow(ctx, "update comptes set pseudo = $2, pseudo_cle = $3 where epicube = $1::uuid returning id", e.Uuid, e.Pseudo, cle).Scan(&id.ID)
	if !errors.Is(err, pgx.ErrNoRows) {
		return err
	}
	if err := t.QueryRow(ctx, "insert into comptes (identifiant, pseudo, pseudo_cle, epicube) values ($1, $2, $3, $4::uuid) returning id", "epicube:"+e.Uuid, e.Pseudo, cle, e.Uuid).Scan(&id.ID); err != nil {
		return err
	}
	_, err = t.Exec(ctx, "insert into profils (compte) values ($1)", id.ID)
	return err
}

// estEpicube dit si ce compte vient d'Epicube : il n'a alors pas de mot de passe ici.
func (c *Comptes) estEpicube(ctx context.Context, id int64) (oui bool, pseudo string, err error) {
	err = c.b.QueryRow(ctx, "select epicube is not null, pseudo from comptes where id = $1", id).Scan(&oui, &pseudo)
	return
}

func (e CompteEpicube) String() string { return fmt.Sprintf("%s (Epicube)", e.Pseudo) }
