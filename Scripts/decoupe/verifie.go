package main

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"os"
	"path"
	"path/filepath"
	"strings"
)

// verifie reconstruit chaque fichier depuis les paquets locaux et compare toutes les empreintes.
// Avec `vers`, les fichiers sont aussi ecrits dans ce dossier.
func verifie(liste string, dossiers []string, vers string) (*Liste, error) {
	l, err := lisListe(liste)
	if err != nil {
		return nil, err
	}
	ouverts, err := ouvrePaquets(l, dossiers)
	defer func() {
		for _, f := range ouverts {
			f.Close()
		}
	}()
	if err != nil {
		return nil, err
	}
	c := nouvelleChaine()
	defer c.ferme()
	for i := range l.Fichiers {
		if err := refait(c, l, &l.Fichiers[i], ouverts, vers); err != nil {
			return nil, fmt.Errorf("%s : %w", l.Fichiers[i].Chemin, err)
		}
	}
	return l, nil
}

func ouvrePaquets(l *Liste, dossiers []string) ([]*os.File, error) {
	var ouverts []*os.File
	var absents []string
	for _, p := range l.Paquets {
		nom := path.Base(p.URL)
		var f *os.File
		for _, d := range dossiers {
			if g, err := os.Open(filepath.Join(d, nom)); err == nil {
				f = g
				break
			}
		}
		if f == nil {
			absents = append(absents, nom)
			continue
		}
		ouverts = append(ouverts, f)
		if i, err := f.Stat(); err != nil {
			return ouverts, err
		} else if i.Size() != p.Taille {
			return ouverts, fmt.Errorf("%s fait %d octets au lieu de %d", nom, i.Size(), p.Taille)
		}
	}
	if len(absents) > 0 {
		return ouverts, fmt.Errorf("paquets introuvables : %s", strings.Join(absents, ", "))
	}
	return ouverts, nil
}

func refait(c *chaine, l *Liste, f *Fichier, ouverts []*os.File, vers string) (resultat error) {
	var sortie io.Writer = io.Discard
	if vers != "" {
		p := filepath.Join(vers, filepath.FromSlash(f.Chemin))
		if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
			return err
		}
		g, err := os.OpenFile(p, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
		if err != nil {
			return err
		}
		sortie = g
		defer func() { resultat = errors.Join(resultat, g.Close()) }()
	}
	suite := make(chan *bloc, nbBlocs)
	fait := make(chan error, 1)
	go func() {
		h := sha256.New()
		var echec error
		n := 0
		for b := range suite {
			<-b.pret
			if echec == nil {
				if m := l.Morceaux[f.Morceaux[n]]; b.e != m.Empreinte {
					echec = fmt.Errorf("morceau abime dans %s, a l'octet %d", path.Base(l.Paquets[m.Paquet].URL), m.Position)
				} else {
					h.Write(b.d)
					_, echec = sortie.Write(b.d)
				}
			}
			n++
			c.rend(b)
		}
		if echec == nil && hex.EncodeToString(h.Sum(nil)) != f.Sha256 {
			echec = errors.New("empreinte du fichier differente")
		}
		fait <- echec
	}()
	var err error
	for _, i := range f.Morceaux {
		m := l.Morceaux[i]
		b := c.prend(1)
		b.d = b.d[:m.Taille]
		if _, err = ouverts[m.Paquet].ReadAt(b.d, m.Position); err != nil {
			c.rend(b)
			break
		}
		c.aHacher <- b
		suite <- b
	}
	close(suite)
	return errors.Join(err, <-fait)
}
