package main

import (
	"archive/zip"
	"compress/flate"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path"
	"path/filepath"
	"sort"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

// GitHub refuse les fichiers de 2 Gio et plus.
const paquetMax = 1_900_000_000

var errArret = errors.New("arret")

type options struct {
	Dossier    string
	Version    string
	Executable string
	Adresse    string // dossier des telechargements de la release
	Nom        string
	Avant      []string // listes deja publiees (version d'avant, autre partie du meme jeu), facultatif
	Sortie     string
	Exclus     []string // chemins du jeu a laisser de cote
	PaquetMax  int64
}

type bilan struct {
	Liste         *Liste
	NouveauxPoids int64    // octets a telecharger pour qui a la version d'avant
	Paquets       []string // nouveaux paquets, a joindre a la release
	Archive       string
}

// prefixe commence le nom de tous les paquets de cette version.
func (o *options) prefixe() string { return o.Nom + "-" + o.Version + "-" }

func (o *options) verifie() error {
	for nom, v := range map[string]string{"-dossier": o.Dossier, "-version": o.Version, "-executable": o.Executable,
		"-adresse": o.Adresse, "-nom": o.Nom, "-sortie": o.Sortie} {
		if v == "" {
			return fmt.Errorf("il manque %s", nom)
		}
	}
	if !strings.HasPrefix(o.Adresse, origine) {
		return fmt.Errorf("-adresse doit commencer par %s : le lanceur refuse le reste", origine)
	}
	if strings.ContainsAny(o.Nom+o.Version, `/\:*?"<>| `) {
		return errors.New("-nom et -version servent a nommer les paquets : ni espace ni caractere special")
	}
	if o.PaquetMax == 0 {
		o.PaquetMax = paquetMax
	}
	return nil
}

// inventaire rend les fichiers du jeu, toujours dans le meme ordre.
func inventaire(o options) ([]Fichier, error) {
	exclus := map[string]bool{}
	for _, e := range o.Exclus {
		exclus[strings.ToLower(strings.Trim(filepath.ToSlash(e), "/"))] = true
	}
	var l []Fichier
	err := filepath.WalkDir(o.Dossier, func(p string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		r, err := filepath.Rel(o.Dossier, p)
		if err != nil {
			return err
		}
		c := filepath.ToSlash(r)
		if bas := strings.ToLower(c); exclus[bas] {
			delete(exclus, bas)
			if d.IsDir() {
				return filepath.SkipDir
			}
			return nil
		}
		if d.IsDir() {
			return nil
		}
		if !d.Type().IsRegular() {
			return fmt.Errorf("%s n'est pas un fichier ordinaire", p)
		}
		if err := verifieChemin(c); err != nil {
			return err
		}
		i, err := d.Info()
		if err != nil {
			return err
		}
		l = append(l, Fichier{Chemin: c, Taille: i.Size(), Morceaux: []int{}})
		return nil
	})
	// Une exclusion mal ecrite publierait ce qu'on voulait garder pour soi.
	for e := range exclus {
		if err == nil {
			err = fmt.Errorf("-exclure %s : rien de ce nom dans %s", e, o.Dossier)
		}
	}
	sort.Slice(l, func(i, j int) bool { return l[i].Chemin < l[j].Chemin })
	return l, err
}

// paquets ecrit les nouveaux morceaux a la suite, et change de fichier avant d'etre trop gros.
type paquets struct {
	o       options
	f       *os.File
	faits   []Paquet
	chemins []string
}

func (p *paquets) ajoute(d []byte) (paquet int, position int64, err error) {
	n := len(p.faits) - 1
	if n < 0 || p.faits[n].Taille+int64(len(d)) > p.o.PaquetMax {
		if err := p.ferme(); err != nil {
			return 0, 0, err
		}
		nom := fmt.Sprintf("%s%02d.morceaux", p.o.prefixe(), len(p.faits)+1)
		c := filepath.Join(p.o.Sortie, nom)
		if p.f, err = os.OpenFile(c, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644); err != nil {
			return 0, 0, err
		}
		p.faits = append(p.faits, Paquet{URL: strings.TrimRight(p.o.Adresse, "/") + "/" + nom})
		p.chemins = append(p.chemins, c)
		n++
	}
	if _, err := p.f.Write(d); err != nil {
		return 0, 0, err
	}
	position = p.faits[n].Taille
	p.faits[n].Taille += int64(len(d))
	return n, position, nil
}

func (p *paquets) ferme() error {
	if p.f == nil {
		return nil
	}
	f := p.f
	p.f = nil
	return f.Close()
}

// fabrique decoupe le jeu, ecrit les paquets des morceaux nouveaux, la liste et l'archive qui la porte.
func fabrique(o options) (*bilan, error) {
	if err := o.verifie(); err != nil {
		return nil, err
	}
	// Les morceaux deja en ligne, et leurs paquets a la suite les uns des autres.
	anciens := map[empreinte]Morceau{}
	var dAvant []Paquet
	for _, chemin := range o.Avant {
		l, err := lisListe(chemin)
		if err != nil {
			return nil, err
		}
		for _, p := range l.Paquets {
			if strings.HasPrefix(path.Base(p.URL), o.prefixe()) {
				return nil, fmt.Errorf("%s decrit deja la version %s : il faut un nouveau numero", chemin, o.Version)
			}
		}
		for _, m := range l.Morceaux {
			if _, connu := anciens[m.Empreinte]; !connu {
				m.Paquet += len(dAvant)
				anciens[m.Empreinte] = m
			}
		}
		dAvant = append(dAvant, l.Paquets...)
	}
	fichiers, err := inventaire(o)
	if err != nil {
		return nil, err
	}
	if err := os.MkdirAll(o.Sortie, 0o755); err != nil {
		return nil, err
	}
	if deja, _ := filepath.Glob(filepath.Join(o.Sortie, o.prefixe()+"*.morceaux")); len(deja) > 0 {
		return nil, fmt.Errorf("%s contient deja des paquets de la version %s : videz-le d'abord", o.Sortie, o.Version)
	}

	l := &Liste{Format: format, Version: o.Version, Executable: o.Executable, Fichiers: fichiers, Morceaux: []Morceau{}}

	sortie := &paquets{o: o}
	c := nouvelleChaine()
	defer c.ferme()

	// L'ecrivain recoit les morceaux dans l'ordre : c'est lui seul qui remplit la liste, toujours pareille.
	type envoi struct {
		b *bloc
		f *Fichier
	}
	aEcrire := make(chan envoi, nbBlocs)
	var arret atomic.Bool // l'ecriture a echoue (disque plein...) : inutile de lire la suite
	ecrit := make(chan error, 1)
	go func() {
		vus := map[empreinte]int{}
		var echec error
		for v := range aEcrire {
			<-v.b.pret
			n, connu := vus[v.b.e]
			if !connu && echec == nil {
				n = len(l.Morceaux)
				vus[v.b.e] = n
				m, ancien := anciens[v.b.e]
				if !ancien {
					// Provisoirement apres les anciens paquets ; renumerote les range a la fin.
					m = Morceau{Empreinte: v.b.e, Taille: int64(len(v.b.d))}
					var p int
					p, m.Position, echec = sortie.ajoute(v.b.d)
					m.Paquet = len(dAvant) + p
				}
				l.Morceaux = append(l.Morceaux, m)
				arret.Store(echec != nil)
			}
			v.f.Morceaux = append(v.f.Morceaux, n)
			c.rend(v.b)
		}
		ecrit <- errors.Join(echec, sortie.ferme())
	}()

	var entiers sync.WaitGroup
	tampon := make([]byte, 4*tailleMax)
	for i := range fichiers {
		f := &fichiers[i]
		// L'empreinte du fichier entier se calcule dans l'ordre, a cote de celles des morceaux.
		suite := make(chan *bloc, nbBlocs)
		entiers.Go(func() {
			h := sha256.New()
			for b := range suite {
				h.Write(b.d)
				c.rend(b)
			}
			f.Sha256 = hex.EncodeToString(h.Sum(nil))
		})
		var lu int64
		err = lisFichier(filepath.Join(o.Dossier, filepath.FromSlash(f.Chemin)), tampon, func(d []byte) error {
			if arret.Load() {
				return errArret
			}
			b := c.prend(2)
			b.d = append(b.d[:0], d...)
			lu += int64(len(d))
			c.aHacher <- b
			suite <- b
			aEcrire <- envoi{b, f}
			return nil
		})
		close(suite)
		if err == nil && lu != f.Taille {
			err = fmt.Errorf("%s a change pendant la lecture", f.Chemin)
		}
		if err != nil {
			break
		}
		l.Taille += lu
	}
	close(aEcrire)
	entiers.Wait()
	if e := <-ecrit; e != nil {
		return nil, e
	}
	if err != nil {
		return nil, err
	}

	renumerote(l, append(dAvant, sortie.faits...))
	if err := l.valide(); err != nil {
		return nil, err
	}
	b := &bilan{Liste: l, Paquets: sortie.chemins}
	for _, p := range sortie.faits {
		b.NouveauxPoids += p.Taille
	}
	b.Archive, err = ecrisListe(l, o)
	return b, err
}

// renumerote ne garde que les paquets qui servent encore, et renumerote les morceaux.
func renumerote(l *Liste, tous []Paquet) {
	numeros := make([]int, len(tous))
	for _, m := range l.Morceaux {
		numeros[m.Paquet] = 1
	}
	l.Paquets = []Paquet{}
	for i, sert := range numeros {
		if sert == 1 {
			numeros[i] = len(l.Paquets)
			l.Paquets = append(l.Paquets, tous[i])
		}
	}
	for i := range l.Morceaux {
		l.Morceaux[i].Paquet = numeros[l.Morceaux[i].Paquet]
	}
}

func lisFichier(chemin string, tampon []byte, donne func([]byte) error) error {
	f, err := os.Open(chemin)
	if err != nil {
		return err
	}
	defer f.Close()
	return decoupe(f, tampon, donne)
}

// ecrisListe pose morceaux.json, et la petite archive que le serveur du Hub prend pour le jeu.
func ecrisListe(l *Liste, o options) (string, error) {
	texte, err := json.Marshal(l)
	if err != nil {
		return "", err
	}
	if err := os.WriteFile(filepath.Join(o.Sortie, nomListe), texte, 0o644); err != nil {
		return "", err
	}
	archive := filepath.Join(o.Sortie, o.Nom+"-windows-x86_64.zip")
	f, err := os.Create(archive)
	if err != nil {
		return "", err
	}
	z := zip.NewWriter(f)
	z.RegisterCompressor(zip.Deflate, func(w io.Writer) (io.WriteCloser, error) {
		return flate.NewWriter(w, flate.BestCompression)
	})
	// Date fixe : la meme liste donne la meme archive, donc la meme empreinte.
	w, err := z.CreateHeader(&zip.FileHeader{Name: nomListe, Method: zip.Deflate,
		Modified: time.Date(2000, 1, 1, 0, 0, 0, 0, time.UTC)})
	if err == nil {
		_, err = w.Write(texte)
	}
	return archive, errors.Join(err, z.Close(), f.Close())
}

// suspects rend les dossiers qui ressemblent aux donnees de ce PC (comptes, sauvegardes, journaux)
// plutot qu'au jeu : ils n'ont rien a faire dans une version publique.
func suspects(l *Liste) []string {
	vus := map[string]bool{}
	var s []string
	for _, f := range l.Fichiers {
		if strings.Contains(strings.ToLower(f.Chemin), "/content/") {
			continue // des donnees du jeu, malgre leur nom
		}
		for d := path.Dir(f.Chemin); d != "."; d = path.Dir(d) {
			if n := strings.ToLower(path.Base(d)); (n == "saved" || n == "donnees") && !vus[d] {
				vus[d] = true
				s = append(s, d)
			}
		}
	}
	return s
}

func sommeMorceaux(l *Liste) (t int64) {
	for _, m := range l.Morceaux {
		t += m.Taille
	}
	return t
}

func poids(n int64) string {
	switch {
	case n >= 1e9:
		return fmt.Sprintf("%.2f Go", float64(n)/1e9)
	case n >= 1e6:
		return fmt.Sprintf("%.1f Mo", float64(n)/1e6)
	default:
		return fmt.Sprintf("%.1f Ko", float64(n)/1e3)
	}
}
