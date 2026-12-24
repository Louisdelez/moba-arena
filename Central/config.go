package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"strconv"
	"strings"
	"time"
)

// Config : central.json. Chaque valeur a un defaut, sauf l'adresse de la base.
type Config struct {
	Ecoute          string `json:"ecoute"`           // port TCP des jeux et des serveurs
	Relais          string `json:"relais"`           // port UDP du relais
	AdresseRelais   string `json:"adresse_relais"`   // adresse du relais vue par les joueurs ; vide : la meme que celle du service
	Base            string `json:"base"`             // postgres://utilisateur:mot-de-passe@adresse:port/base
	Domaine         string `json:"domaine"`          // avec un nom de domaine : certificat Let's Encrypt automatique
	Certificat      string `json:"certificat"`       // ou un certificat deja fait (« central certificat » en fabrique un)
	Cle             string `json:"cle"`              //
	SansChiffrement bool   `json:"sans_chiffrement"` // interdit ailleurs que sur cette machine, sauf demande ecrite ici
	Donnees         string `json:"donnees"`          // dossier du certificat automatique
	Mandataires     string `json:"mandataires"`      // serveurs web places devant nous (adresses ou plages, separees par des virgules) : eux seuls disent la vraie adresse du joueur
	Epicube         string `json:"epicube"`          // cle publique d'Epicube : on n'entre alors qu'avec un compte Epicube
	EpicubeService  string `json:"epicube_service"`  // adresse du service de comptes d'Epicube, pour se connecter et s'inscrire depuis le jeu

	NiveauDraft   int `json:"niveau_draft"`
	NiveauClassee int `json:"niveau_classee"`
	// Secondes
	Accepter    int `json:"accepter"`    // pour accepter une partie trouvee
	Ordinateurs int `json:"ordinateurs"` // d'attente avant de completer une partie rapide avec l'ordinateur
	Ouverture   int `json:"ouverture"`   // laissees a un serveur pour se montrer
	PlacesGM    int `json:"places_grand_maitre"`
	PlacesCh    int `json:"places_challenger"`

	Rythme float64 `json:"-"` // les essais raccourcissent la selection
	Temps  float64 `json:"-"` // et comptent leurs parties plus longues qu'elles ne sont
}

func configDefaut() Config {
	return Config{Ecoute: "127.0.0.1:7790", Relais: ":7790", Donnees: "donnees", NiveauDraft: 1, NiveauClassee: 3, Accepter: 12, Ordinateurs: 45, Ouverture: 60, PlacesGM: 100, PlacesCh: 50, Rythme: 1, Temps: 1}
}

// litConfig lit le fichier, puis laisse l'environnement (CENTRAL_BASE, CENTRAL_ECOUTE...) avoir le dernier mot : pratique avec Docker et systemd.
func litConfig(fichier string) (Config, error) {
	c := configDefaut()
	o, err := os.ReadFile(fichier)
	if err == nil {
		if err := json.Unmarshal(o, &c); err != nil {
			return c, fmt.Errorf("%s est illisible : %w", fichier, err)
		}
	} else if !errors.Is(err, os.ErrNotExist) {
		return c, err
	}
	for k, v := range map[string]*string{"CENTRAL_BASE": &c.Base, "CENTRAL_ECOUTE": &c.Ecoute, "CENTRAL_RELAIS": &c.Relais, "CENTRAL_ADRESSE_RELAIS": &c.AdresseRelais, "CENTRAL_DOMAINE": &c.Domaine, "CENTRAL_CERTIFICAT": &c.Certificat, "CENTRAL_CLE": &c.Cle, "CENTRAL_DONNEES": &c.Donnees, "CENTRAL_MANDATAIRES": &c.Mandataires, "CENTRAL_EPICUBE": &c.Epicube, "CENTRAL_EPICUBE_SERVICE": &c.EpicubeService} {
		if e := os.Getenv(k); e != "" {
			*v = e
		}
	}
	if e := os.Getenv("CENTRAL_SANS_CHIFFREMENT"); e != "" {
		c.SansChiffrement, _ = strconv.ParseBool(e)
	}
	if v, err := strconv.ParseFloat(os.Getenv("CENTRAL_RYTHME"), 64); err == nil && v > 0 && v <= 1 {
		c.Rythme = v
	}
	if v, err := strconv.ParseFloat(os.Getenv("CENTRAL_TEMPS"), 64); err == nil && v >= 1 {
		c.Temps = v
	}
	if f := os.Getenv("CENTRAL_BASE_FICHIER"); f != "" { // un secret de Docker : le mot de passe ne se montre pas dans l'environnement
		o, err := os.ReadFile(f)
		if err != nil {
			return c, err
		}
		c.Base = strings.TrimSpace(string(o))
	}
	if c.Base == "" {
		return c, errors.New("l'adresse de la base manque : « base » dans central.json, ou la variable CENTRAL_BASE")
	}
	if _, err := cleEpicube(c.Epicube); err != nil {
		return c, err
	}
	if _, err := nouveauHub(c.EpicubeService); err != nil {
		return c, err
	}
	if (c.Epicube == "") != (c.EpicubeService == "") {
		return c, errors.New("« epicube » et « epicube_service » vont ensemble : il manque l'un des deux")
	}
	if _, err := plages(c.Mandataires); err != nil {
		return c, err
	}
	return c, nil
}

func secondes(n int) time.Duration { return time.Duration(n) * time.Second }
