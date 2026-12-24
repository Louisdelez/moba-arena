package main

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"io"
	"log"
	"net/http"
	"net/url"
	"strings"
	"time"

	"github.com/jackc/pgx/v5"
)

// Se connecter et creer un compte depuis le jeu, avec le compte d'Epicube Hub : le service pose la question au service de comptes d'Epicube,
// qui garde les mots de passe. Ils ne font que passer ici : jamais ecrits, ni dans la base, ni dans le journal.

const (
	erreurHub       = Dit("Le service des comptes ne répond pas : réessayez dans un instant")
	erreurPseudoMdp = Dit("Pseudo ou mot de passe incorrect")
	erreurTrop      = Dit("Trop d’essais : attendez quelques minutes")
)

type hubEpicube struct {
	adresse string
	c       *http.Client
}

// nouveauHub : l'adresse du service de comptes, par exemple https://epicube.ch, ou son adresse interne quand il tourne a cote.
func nouveauHub(adresse string) (*hubEpicube, error) {
	if adresse == "" {
		return nil, nil
	}
	u, err := url.Parse(adresse)
	if err != nil || (u.Scheme != "https" && u.Scheme != "http") || u.Host == "" {
		return nil, errors.New("« epicube_service » : adresse illisible, par exemple https://epicube.ch")
	}
	// Une redirection emporterait le mot de passe ailleurs : on n'en suit aucune
	return &hubEpicube{adresse: strings.TrimRight(adresse, "/"), c: &http.Client{Timeout: 12 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}}, nil
}

type reponseHub struct {
	Token string `json:"token"`
	User  struct {
		ID       string `json:"id"`
		Username string `json:"username"`
	} `json:"user"`
	Verifie bool   `json:"verification_required"`
	Erreur  string `json:"error"`
}

func (h *hubEpicube) demande(ctx context.Context, chemin, jeton string, corps any) (int, reponseHub, error) {
	var r reponseHub
	o, err := json.Marshal(corps)
	if err != nil {
		return 0, r, err
	}
	q, err := http.NewRequestWithContext(ctx, "POST", h.adresse+"/api/auth/"+chemin, bytes.NewReader(o))
	if err != nil {
		return 0, r, err
	}
	q.Header.Set("Content-Type", "application/json")
	if jeton != "" {
		q.Header.Set("Authorization", "Bearer "+jeton)
	}
	s, err := h.c.Do(q)
	if err != nil {
		return 0, r, err
	}
	defer s.Body.Close()
	b, err := io.ReadAll(io.LimitReader(s.Body, 64<<10))
	if err != nil {
		return 0, r, err
	}
	if json.Unmarshal(b, &r) != nil && s.StatusCode < 300 {
		return 0, r, errors.New("reponse illisible")
	}
	return s.StatusCode, r, nil
}

// refus traduit ce que repond Epicube en une phrase du jeu ; « faux » est celle d'un mauvais mot de passe.
func refusHub(code int, r reponseHub, err error, faux Dit) error {
	switch {
	case err != nil || code >= 500 || code == 0:
		log.Printf("comptes Epicube : reponse %d, %v", code, err)
		return erreurHub
	case code < 300:
		return nil
	case code == http.StatusTooManyRequests:
		return erreurTrop
	case code == http.StatusForbidden:
		return Dit("Ce compte est suspendu")
	case code == http.StatusUnauthorized && strings.HasPrefix(r.Erreur, "Confirmez votre adresse"):
		return Dit("Confirmez votre adresse avec l’e-mail reçu, puis connectez-vous")
	}
	return faux
}

// quitte ferme la session ouverte chez Epicube : elle n'a servi qu'a verifier le mot de passe.
func (h *hubEpicube) quitte(jeton string) {
	if jeton == "" {
		return
	}
	go func() {
		ctx, f := context.WithTimeout(context.Background(), 12*time.Second)
		defer f()
		h.demande(ctx, "logout", jeton, struct{}{})
	}()
}

func (h *hubEpicube) entre(ctx context.Context, login, mdp string) (CompteEpicube, string, error) {
	code, r, err := h.demande(ctx, "login", "", M{"login": login, "password": mdp})
	if err := refusHub(code, r, err, erreurPseudoMdp); err != nil {
		return CompteEpicube{}, "", err
	}
	e := CompteEpicube{Uuid: strings.ToLower(r.User.ID), Pseudo: r.User.Username}
	if r.Token == "" || !formeUuid.MatchString(e.Uuid) || !formeEpicube.MatchString(e.Pseudo) {
		h.quitte(r.Token)
		return CompteEpicube{}, "", errors.New("compte Epicube inattendu")
	}
	return e, r.Token, nil
}

// EpicubeConnecte : pseudo ou adresse e-mail, et mot de passe d'Epicube Hub.
func (c *Comptes) EpicubeConnecte(ctx context.Context, ip, login, mdp string) (Identite, error) {
	login = strings.ToLower(strings.TrimSpace(login))
	if login == "" || len(login) > 254 || mdp == "" || len(mdp) > 256 {
		return Identite{}, erreurPseudoMdp
	}
	if !c.parIP.Passe(ip) || !c.parCompte.Passe(login) {
		return Identite{}, erreurTrop
	}
	e, jeton, err := c.hub.entre(ctx, login, mdp)
	if err != nil {
		return Identite{}, err
	}
	c.hub.quitte(jeton)
	c.parCompte.Oublie(login)
	c.parIP.Rend(ip)
	return c.trouveEpicube(ctx, e)
}

// EpicubeInscrit cree le compte Epicube. « attend » : il faut d'abord ouvrir l'e-mail de confirmation.
func (c *Comptes) EpicubeInscrit(ctx context.Context, ip, pseudo, courriel, mdp string) (id Identite, attend bool, err error) {
	pseudo, courriel = strings.TrimSpace(pseudo), strings.ToLower(strings.TrimSpace(courriel))
	if !formeEpicube.MatchString(pseudo) {
		return id, false, Dit("Le pseudo doit avoir de 3 à 16 lettres sans accent, chiffres ou tirets")
	}
	if i := strings.IndexByte(courriel, '@'); i < 1 || len(courriel) > 254 || strings.Count(courriel, "@") != 1 || !strings.Contains(courriel[i:], ".") || strings.ContainsAny(courriel, " \t\r\n") {
		return id, false, Dit("Cette adresse e-mail n’est pas valable")
	}
	if err := regleMdp(mdp, courriel, pseudo); err != nil {
		return id, false, err
	}
	if !c.parIP.Passe(ip) {
		return id, false, erreurTrop
	}
	if !c.creation.Passe(ip) {
		return id, false, Dit("Trop de comptes créés d’ici : réessayez dans une heure")
	}
	code, r, err := c.hub.demande(ctx, "register", "", M{"username": pseudo, "email": courriel, "password": mdp})
	if code == http.StatusConflict {
		c.creation.Rend(ip)
		return id, false, Dit("Ce pseudo ou cette adresse e-mail est déjà pris")
	}
	if err := refusHub(code, r, err, Dit("Choisissez un autre mot de passe")); err != nil {
		c.creation.Rend(ip)
		return id, false, err
	}
	if r.Verifie || r.Token == "" {
		return id, true, nil
	}
	c.hub.quitte(r.Token)
	e := CompteEpicube{Uuid: strings.ToLower(r.User.ID), Pseudo: r.User.Username}
	if !formeUuid.MatchString(e.Uuid) || !formeEpicube.MatchString(e.Pseudo) {
		return id, false, errors.New("compte Epicube inattendu")
	}
	id, err = c.trouveEpicube(ctx, e)
	return id, false, err
}

// EpicubeOubli fait envoyer l'e-mail qui permet de choisir un nouveau mot de passe. La reponse ne dit pas si le compte existe.
func (c *Comptes) EpicubeOubli(ctx context.Context, ip, courriel string) error {
	courriel = strings.ToLower(strings.TrimSpace(courriel))
	if !strings.Contains(courriel, "@") || len(courriel) > 254 {
		return Dit("Cette adresse e-mail n’est pas valable")
	}
	if !c.parIP.Passe(ip) || !c.parCompte.Passe("oubli:"+courriel) {
		return erreurTrop
	}
	code, r, err := c.hub.demande(ctx, "recover", "", M{"email": courriel})
	if code >= 400 && code < 500 && code != http.StatusTooManyRequests {
		return nil
	}
	return refusHub(code, r, err, erreurHub)
}

// memeEpicube redemande le mot de passe de cette personne. Rend la session ouverte chez Epicube, a refermer.
func (c *Comptes) memeEpicube(ctx context.Context, id int64, pseudo, mdp string, faux Dit) (string, error) {
	if c.hub == nil {
		return "", erreurHub
	}
	cle := strings.ToLower(pseudo)
	if mdp == "" || len(mdp) > 256 {
		return "", faux
	}
	if !c.parCompte.Passe(cle) {
		return "", erreurTrop
	}
	e, jeton, err := c.hub.entre(ctx, pseudo, mdp)
	if err == erreurPseudoMdp {
		return "", faux
	}
	if err != nil {
		return "", err
	}
	var meme bool
	if err := c.b.QueryRow(ctx, "select epicube = $2::uuid from comptes where id = $1", id, e.Uuid).Scan(&meme); err != nil || !meme { // le pseudo a change de mains chez Epicube
		c.hub.quitte(jeton)
		return "", errors.Join(err, erreurSession)
	}
	c.parCompte.Oublie(cle)
	return jeton, nil
}

func (c *Comptes) epicubeChangeMdp(ctx context.Context, id int64, pseudo, ancien, neuf, garde string) error {
	if err := regleMdp(neuf, "", pseudo); err != nil {
		return err
	}
	jeton, err := c.memeEpicube(ctx, id, pseudo, ancien, Dit("L’ancien mot de passe est incorrect"))
	if err != nil {
		return err
	}
	code, r, err := c.hub.demande(ctx, "password", jeton, M{"current_password": ancien, "new_password": neuf})
	c.hub.quitte(jeton)
	if err := refusHub(code, r, err, Dit("Choisissez un autre mot de passe")); err != nil {
		return err
	}
	c.hub.quitte(r.Token)
	_, err = c.b.Exec(ctx, "delete from sessions where compte = $1 and jeton <> $2", id, empreinte(garde))
	return err
}

// trouveEpicube ouvre le compte de jeu de cette personne, et le cree la premiere fois. Son pseudo est toujours celui d'Epicube.
func (c *Comptes) trouveEpicube(ctx context.Context, e CompteEpicube) (Identite, error) {
	id := Identite{Pseudo: e.Pseudo}
	var err error
	for range 3 { // deux connexions du meme compte au meme instant : la seconde retrouve ce que la premiere vient d'ecrire
		err = pgx.BeginFunc(ctx, c.b, func(t pgx.Tx) error { return ouvreEpicube(ctx, t, e, c.cle(e.Pseudo), &id) })
		if !dejaPris(err) {
			break
		}
	}
	if err != nil {
		return Identite{}, err
	}
	return id, c.permis(ctx, id.ID)
}
