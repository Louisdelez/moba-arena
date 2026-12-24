//go:build installeur && windows

// Le fichier que l'on telecharge pour avoir le serveur dedie de Moba Arena. On l'ouvre : il pose le serveur a cote de lui, dans
// « Moba Arena Serveur ». On le rouvre plus tard : il ne telecharge que ce qui a change.
//
// Il lit la meme sorte de liste qu'Epicube Hub (liste.go). La nouvelle version se construit a cote, dans des fichiers « .neuf » ;
// l'ancienne n'est touchee qu'a la fin, quand tout est la. Une coupure ne perd rien : ce qui est deja la est reconnu a son empreinte.
// Les reglages (serveur.json...), les mods et les mondes ne sont jamais touches.
//
//	go build -tags installeur -o moba-arena-serveur.exe .
//	moba-arena-serveur.exe [-auto] [dossier]     -auto : sans attendre Entree ni ouvrir le dossier
package main

import (
	"bufio"
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"net"
	"net/http"
	"os"
	"os/exec"
	"os/signal"
	"path/filepath"
	"runtime"
	"sort"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
	"unsafe"
)

const (
	adresseListe = origine + "Louisdelez/moba-arena/releases/latest/download/moba-arena-serveur.json"
	nomDossier   = "Moba Arena Serveur"
	dossierEtat  = ".installation"
	listeMax     = 64 << 20
	demandeMax   = 16 << 20
	demandes     = 6
	margeDisque  = 256 << 20
	silence      = 30 * time.Second // sans un octet pendant ce temps, on redemande
	ratesMax     = 8                // d'affilee, quand la reponse n'est pas la bonne ; une coupure, elle, s'attend sans limite
)

// Ces fichiers appartiennent a la personne des qu'ils existent.
var aElle = map[string]bool{"serveur.json": true, "serveur-survie.json": true}

// ------------------------------------------------------------------ Textes
type cleTexte int

const (
	tCherche cleTexte = iota
	tVerifie
	tTelecharge
	tCoupure
	tPret
	tAJour
	tLance
	tPlusTard
	tEntree
	tEchec
	tReprise
	tPlace
	tTourne
	tPasLa
	tReste
)

var textes = map[cleTexte][2]string{
	tCherche:    {"Recherche de la dernière version...", "Looking for the latest version..."},
	tVerifie:    {"Vérification", "Checking"},
	tTelecharge: {"Téléchargement", "Downloading"},
	tCoupure:    {"Connexion perdue, la suite reprendra toute seule", "Connection lost, it will resume by itself"},
	tPret:       {"Le serveur est prêt (version %s) :", "The server is ready (version %s):"},
	tAJour:      {"Le serveur est déjà à jour (version %s) :", "The server is already up to date (version %s):"},
	tLance:      {"Ouvrez « Lancer le serveur.bat » pour le démarrer.", "Open \"Start the server.bat\" to start it."},
	tPlusTard:   {"Pour le mettre à jour plus tard, rouvrez ce fichier.", "To update it later, open this file again."},
	tEntree:     {"Appuyez sur Entrée pour fermer.", "Press Enter to close."},
	tEchec:      {"Le serveur n'a pas pu être installé :", "The server could not be installed:"},
	tReprise:    {"Rouvrez ce fichier : il reprendra où il en était.", "Open this file again: it will pick up where it left off."},
	tPlace:      {"il manque %s sur ce disque", "%s more is needed on this drive"},
	tTourne:     {"le serveur est ouvert. Fermez sa fenêtre d'abord", "the server is running. Close its window first"},
	tPasLa:      {"la dernière version est introuvable (%s)", "the latest version could not be found (%s)"},
	tReste:      {"reste", "left:"},
}

var anglais = func() bool {
	l, _, _ := noyau.NewProc("GetUserDefaultUILanguage").Call()
	return l&0x3ff != 0x0c // tout ce qui n'est pas du francais
}()

func dit(c cleTexte, v ...any) string {
	i := 0
	if anglais {
		i = 1
	}
	if len(v) == 0 {
		return textes[c][i]
	}
	return fmt.Sprintf(textes[c][i], v...)
}

func grandeur(n int64) string {
	u := [2][2]string{{"Go", "Mo"}, {"GB", "MB"}}[0]
	if anglais {
		u = [2]string{"GB", "MB"}
	}
	t := fmt.Sprintf("%.0f %s", float64(n)/1e6, u[1])
	if n >= 1e9 {
		t = fmt.Sprintf("%.1f %s", float64(n)/1e9, u[0])
	}
	if !anglais {
		t = strings.Replace(t, ".", ",", 1)
	}
	return t
}

// ------------------------------------------------------------------ Windows
var (
	noyau        = syscall.NewLazyDLL("kernel32.dll")
	placeDisque_ = noyau.NewProc("GetDiskFreeSpaceExW")
)

func placeDisque(dossier string) (int64, bool) {
	p, err := syscall.UTF16PtrFromString(dossier)
	if err != nil {
		return 0, false
	}
	var libre uint64
	ok, _, _ := placeDisque_.Call(uintptr(unsafe.Pointer(p)), uintptr(unsafe.Pointer(&libre)), 0, 0)
	return int64(libre), ok != 0
}

// occupe dit si un autre programme tient ce fichier (le serveur en marche).
func occupe(chemin string) bool {
	p, err := syscall.UTF16PtrFromString(chemin)
	if err != nil {
		return false
	}
	h, err := syscall.CreateFile(p, syscall.GENERIC_READ|syscall.GENERIC_WRITE, 0, nil, syscall.OPEN_EXISTING, syscall.FILE_ATTRIBUTE_NORMAL, 0)
	if err == nil {
		syscall.CloseHandle(h)
		return false
	}
	return err == syscall.Errno(32) || err == syscall.ERROR_ACCESS_DENIED // 32 : deja ouvert ailleurs
}

func fenetre() bool {
	var m uint32
	return syscall.GetConsoleMode(syscall.Handle(os.Stdout.Fd()), &m) == nil
}

// ------------------------------------------------------------------ Depart
func main() {
	auto := flag.Bool("auto", false, "sans attendre Entrée ni ouvrir le dossier")
	flag.Parse()
	ctx, arret := signal.NotifyContext(context.Background(), os.Interrupt)
	defer arret()
	fmt.Print("\n  MOBA ARENA\n\n")
	dossier, err := choisitDossier(flag.Arg(0))
	code := 0
	if err == nil {
		p := &pose{dossier: dossier, reseau: &http.Client{Transport: &http.Transport{Proxy: http.ProxyFromEnvironment, DialContext: (&net.Dialer{Timeout: 15 * time.Second}).DialContext,
			TLSHandshakeTimeout: 15 * time.Second, ResponseHeaderTimeout: silence, MaxIdleConnsPerHost: demandes, ForceAttemptHTTP2: false}}, ecran: fenetre()}
		var change bool
		if change, err = p.installe(ctx); err == nil {
			t := tAJour
			if change {
				t = tPret
			}
			fmt.Printf("\n  %s\n  %s\n\n  %s\n  %s\n", dit(t, p.liste.Version), dossier, dit(tLance), dit(tPlusTard))
			if !*auto {
				exec.Command("explorer.exe", dossier).Start()
			}
		}
	}
	if err != nil {
		code = 1
		fmt.Printf("\n  %s\n  %v\n\n  %s\n", dit(tEchec), err, dit(tReprise))
	}
	if !*auto && ctx.Err() == nil {
		fmt.Printf("\n  %s", dit(tEntree))
		bufio.NewReader(os.Stdin).ReadString('\n')
	}
	os.Exit(code)
}

// choisitDossier : a cote de ce programme, ou la ou il est deja s'il a ete range dans le dossier du serveur.
func choisitDossier(demande string) (string, error) {
	if demande != "" {
		return filepath.Abs(demande)
	}
	moi, err := os.Executable()
	if err != nil {
		return "", err
	}
	ici := filepath.Dir(moi)
	if _, err := os.Stat(filepath.Join(ici, dossierEtat, nomListe)); err == nil {
		return ici, nil
	}
	return filepath.Join(ici, nomDossier), nil
}

// ------------------------------------------------------------------ Pose
type pose struct {
	dossier string
	reseau  *http.Client
	ecran   bool
	liste   *Liste

	attente time.Duration // premiere attente apres un echec ; les essais la raccourcissent
	mu      sync.Mutex    // les fichiers en construction
	ouverts map[string]*os.File

	fait, total atomic.Int64
	coupe       atomic.Bool
}

// vu : ce que l'on savait d'un fichier a la derniere installation. Taille et date identiques : inutile de tout relire.
type vu struct {
	Taille int64  `json:"taille"`
	Date   int64  `json:"date"`
	Sha256 string `json:"sha256"`
}

type endroit struct {
	chemin   string
	position int64
}

func (p *pose) sur(c string) string { return filepath.Join(p.dossier, filepath.FromSlash(c)) }

// installe pose la derniere version, ou met la presente a jour. Rend faux s'il n'y avait rien a faire.
func (p *pose) installe(ctx context.Context) (bool, error) {
	if p.attente == 0 {
		p.attente = time.Second
	}
	p.ouverts = map[string]*os.File{}
	defer p.ferme()
	fmt.Printf("  %s\n", dit(tCherche))
	brut, err := p.derniereListe(ctx)
	if err != nil {
		return false, err
	}
	if err := os.MkdirAll(filepath.Join(p.dossier, dossierEtat), 0o755); err != nil {
		return false, err
	}
	avant, _ := lisListe(filepath.Join(p.dossier, dossierEtat, nomListe)) // absente ou abimee : on fait sans
	if avant == nil {
		avant = &Liste{}
	}
	etat := map[string]vu{}
	if o, err := os.ReadFile(filepath.Join(p.dossier, dossierEtat, "etat.json")); err == nil {
		json.Unmarshal(o, &etat)
	}

	aFaire, intacts, err := p.trie(ctx, etat)
	if err != nil {
		return false, err
	}
	if len(aFaire) > 0 {
		if err := p.construit(ctx, avant, aFaire, intacts); err != nil {
			return false, err
		}
		if err := p.metEnPlace(aFaire); err != nil {
			return false, err
		}
	}
	retire := p.retire(avant)
	// L'etat s'ecrit en dernier : interrompu avant, le prochain passage reverifie tout.
	for _, f := range p.liste.Fichiers {
		if i, err := os.Stat(p.sur(f.Chemin)); err == nil && !aElle[strings.ToLower(f.Chemin)] {
			etat[f.Chemin] = vu{i.Size(), i.ModTime().UnixNano(), f.Sha256}
		}
	}
	o, _ := json.Marshal(etat)
	if err := errors.Join(ecritSur(filepath.Join(p.dossier, dossierEtat, nomListe), brut), ecritSur(filepath.Join(p.dossier, dossierEtat, "etat.json"), o)); err != nil {
		return false, err
	}
	return len(aFaire) > 0 || retire, nil
}

func ecritSur(chemin string, o []byte) error {
	if err := os.WriteFile(chemin+".tmp", o, 0o644); err != nil {
		return err
	}
	return os.Rename(chemin+".tmp", chemin)
}

func (p *pose) derniereListe(ctx context.Context) ([]byte, error) {
	var brut []byte
	var err error
	for i := range 5 {
		if i > 0 && !dort(ctx, p.attente<<i) {
			return nil, ctx.Err()
		}
		if brut, err = p.prendListe(ctx); err == nil {
			break
		}
	}
	if err != nil {
		return nil, errors.New(dit(tPasLa, err))
	}
	l := new(Liste)
	if err := json.Unmarshal(brut, l); err != nil {
		return nil, errors.New(dit(tPasLa, err))
	}
	if err := l.valide(); err != nil {
		return nil, errors.New(dit(tPasLa, err))
	}
	p.liste = l
	return brut, nil
}

func (p *pose) prendListe(ctx context.Context) ([]byte, error) {
	ctx, f := context.WithTimeout(ctx, 2*time.Minute)
	defer f()
	q, err := http.NewRequestWithContext(ctx, http.MethodGet, adresseListe, nil)
	if err != nil {
		return nil, err
	}
	r, err := p.reseau.Do(q)
	if err != nil {
		return nil, errors.New("internet")
	}
	defer r.Body.Close()
	if r.StatusCode != http.StatusOK {
		return nil, errors.New(r.Status)
	}
	return io.ReadAll(io.LimitReader(r.Body, listeMax))
}

// trie separe ce qui est deja bon de ce qu'il faut refaire.
func (p *pose) trie(ctx context.Context, etat map[string]vu) (aFaire, intacts []*Fichier, err error) {
	var lire []*Fichier
	var octets int64
	for i := range p.liste.Fichiers {
		f := &p.liste.Fichiers[i]
		s, err := os.Stat(p.sur(f.Chemin))
		switch {
		case err != nil && !errors.Is(err, fs.ErrNotExist):
			return nil, nil, err
		case err == nil && aElle[strings.ToLower(f.Chemin)]:
		case err != nil || s.Size() != f.Taille:
			aFaire = append(aFaire, f)
		case etat[f.Chemin] == vu{s.Size(), s.ModTime().UnixNano(), f.Sha256}:
			intacts = append(intacts, f)
		default:
			lire = append(lire, f)
			octets += f.Taille
		}
	}
	if len(lire) == 0 {
		return aFaire, intacts, nil
	}
	fin := p.montre(tVerifie, octets)
	defer fin()
	for _, f := range lire {
		bons := p.compare(ctx, p.sur(f.Chemin), f)
		if ctx.Err() != nil {
			return nil, nil, ctx.Err()
		}
		if len(bons) == len(f.Morceaux) {
			intacts = append(intacts, f)
		} else {
			aFaire = append(aFaire, f)
		}
	}
	return aFaire, intacts, nil
}

// compare dit quels morceaux de f sont deja a leur place dans ce fichier.
func (p *pose) compare(ctx context.Context, chemin string, f *Fichier) map[int]bool {
	bons := map[int]bool{}
	o, err := os.Open(chemin)
	if err != nil {
		p.fait.Add(f.Taille)
		return bons
	}
	defer o.Close()
	type travail struct {
		n        int
		position int64
	}
	file := make(chan travail)
	var mu sync.Mutex
	var g sync.WaitGroup
	for range max(2, runtime.GOMAXPROCS(0)/2) {
		g.Go(func() {
			t := make([]byte, tailleMax)
			for v := range file {
				m := p.liste.Morceaux[f.Morceaux[v.n]]
				if _, err := o.ReadAt(t[:m.Taille], v.position); err == nil && sha256.Sum256(t[:m.Taille]) == m.Empreinte {
					mu.Lock()
					bons[v.n] = true
					mu.Unlock()
				}
				p.fait.Add(m.Taille)
			}
		})
	}
	var position int64
	for n, i := range f.Morceaux {
		if ctx.Err() != nil {
			break
		}
		file <- travail{n, position}
		position += p.liste.Morceaux[i].Taille
	}
	close(file)
	g.Wait()
	return bons
}

// construit remplit les « .neuf » : d'abord avec ce qui est deja sur ce disque, le reste par internet.
func (p *pose) construit(ctx context.Context, avant *Liste, aFaire, intacts []*Fichier) error {
	vers := map[int][]endroit{} // ou va chaque morceau
	source := map[empreinte]endroit{}
	place := func(l *Liste, f *Fichier, chemin string) {
		var position int64
		for _, i := range f.Morceaux {
			source[l.Morceaux[i].Empreinte] = endroit{chemin, position}
			position += l.Morceaux[i].Taille
		}
	}
	for i := range avant.Fichiers {
		if f := &avant.Fichiers[i]; !aElle[strings.ToLower(f.Chemin)] {
			if s, err := os.Stat(p.sur(f.Chemin)); err == nil && s.Size() == f.Taille {
				place(avant, f, p.sur(f.Chemin))
			}
		}
	}
	for _, f := range intacts {
		place(p.liste, f, p.sur(f.Chemin))
	}

	// Ce qu'une installation interrompue avait deja pose
	var deja, besoin int64
	for _, f := range aFaire {
		if s, err := os.Stat(p.sur(f.Chemin) + ".neuf"); err == nil {
			deja += f.Taille
			besoin -= min(s.Size(), f.Taille)
		}
		besoin += f.Taille
	}
	if libre, ok := placeDisque(p.dossier); ok && libre < besoin+margeDisque {
		return errors.New(dit(tPlace, grandeur(besoin+margeDisque-libre)))
	}
	fin := p.montre(tVerifie, deja)
	for _, f := range aFaire {
		n := p.sur(f.Chemin) + ".neuf"
		var bons map[int]bool
		if _, err := os.Stat(n); err == nil {
			bons = p.compare(ctx, n, f)
		}
		var position int64
		for k, i := range f.Morceaux {
			if bons[k] {
				source[p.liste.Morceaux[i].Empreinte] = endroit{n, position}
			} else {
				vers[i] = append(vers[i], endroit{n, position})
			}
			position += p.liste.Morceaux[i].Taille
		}
		if err := p.prepare(n, f.Taille); err != nil {
			fin()
			return err
		}
	}
	fin()
	if ctx.Err() != nil {
		return ctx.Err()
	}

	ordre := make([]int, 0, len(vers))
	var total int64
	for i := range vers {
		ordre = append(ordre, i)
		total += p.liste.Morceaux[i].Taille
	}
	sort.Slice(ordre, func(a, b int) bool {
		x, y := p.liste.Morceaux[ordre[a]], p.liste.Morceaux[ordre[b]]
		return x.Paquet < y.Paquet || x.Paquet == y.Paquet && x.Position < y.Position
	})
	fin = p.montre(tTelecharge, total)
	defer fin()
	var manque []int
	t := make([]byte, tailleMax)
	for _, i := range ordre {
		if ctx.Err() != nil {
			return ctx.Err()
		}
		m := p.liste.Morceaux[i]
		s, ok := source[m.Empreinte]
		if ok = ok && litMorceau(s, t[:m.Taille]) && sha256.Sum256(t[:m.Taille]) == m.Empreinte; !ok {
			manque = append(manque, i)
			continue
		}
		if err := p.ecrit(t[:m.Taille], vers[i]); err != nil {
			return err
		}
		p.fait.Add(m.Taille)
	}
	if err := p.telecharge(ctx, manque, vers); err != nil {
		return err
	}
	return p.ferme()
}

func litMorceau(s endroit, t []byte) bool {
	f, err := os.Open(s.chemin)
	if err != nil {
		return false
	}
	defer f.Close()
	_, err = f.ReadAt(t, s.position)
	return err == nil
}

func (p *pose) prepare(neuf string, taille int64) error {
	if err := os.MkdirAll(filepath.Dir(neuf), 0o755); err != nil {
		return err
	}
	f, err := os.OpenFile(neuf, os.O_RDWR|os.O_CREATE, 0o644)
	if err != nil {
		return err
	}
	return errors.Join(f.Truncate(taille), f.Close())
}

func (p *pose) ecrit(o []byte, ou []endroit) error {
	for _, e := range ou {
		p.mu.Lock()
		f := p.ouverts[e.chemin]
		if f == nil {
			var err error
			if f, err = os.OpenFile(e.chemin, os.O_RDWR, 0o644); err != nil {
				p.mu.Unlock()
				return err
			}
			p.ouverts[e.chemin] = f
		}
		p.mu.Unlock()
		if _, err := f.WriteAt(o, e.position); err != nil {
			return err
		}
	}
	return nil
}

func (p *pose) ferme() (err error) {
	p.mu.Lock()
	defer p.mu.Unlock()
	for _, f := range p.ouverts {
		err = errors.Join(err, f.Sync(), f.Close())
	}
	p.ouverts = map[string]*os.File{}
	return err
}

// ------------------------------------------------------------------ Telechargement
var errReponse = errors.New("réponse inattendue") // le contenu en ligne n'est pas le bon : inutile d'insister longtemps

type erreurDisque struct{ error }

// telecharge demande les morceaux par longues tranches qui se suivent, six a la fois.
func (p *pose) telecharge(ctx context.Context, manque []int, vers map[int][]endroit) error {
	var tranches [][]int
	var taille int64
	for k, i := range manque {
		m := p.liste.Morceaux[i]
		if k > 0 {
			d := p.liste.Morceaux[manque[k-1]]
			if d.Paquet == m.Paquet && d.Position+d.Taille == m.Position && taille+m.Taille <= demandeMax {
				tranches[len(tranches)-1] = append(tranches[len(tranches)-1], i)
				taille += m.Taille
				continue
			}
		}
		tranches = append(tranches, []int{i})
		taille = m.Taille
	}
	ctx, arret := context.WithCancelCause(ctx)
	defer arret(nil)
	file := make(chan []int)
	var g sync.WaitGroup
	for range demandes {
		g.Go(func() {
			t := make([]byte, tailleMax)
			for v := range file {
				rates, attente := 0, p.attente
				for len(v) > 0 && ctx.Err() == nil {
					n, err := p.tranche(ctx, v, vers, t)
					v = v[n:]
					if n > 0 {
						rates, attente = 0, p.attente
						p.coupe.Store(false)
					}
					if err == nil || ctx.Err() != nil {
						continue
					}
					var d erreurDisque
					if errors.As(err, &d) {
						arret(d.error)
						return
					}
					if errors.Is(err, errReponse) {
						if rates++; rates >= ratesMax {
							arret(err)
							return
						}
					} else {
						p.coupe.Store(true)
					}
					dort(ctx, attente)
					attente = min(attente*2, 30*p.attente)
				}
			}
		})
	}
	for _, v := range tranches {
		select {
		case file <- v:
		case <-ctx.Done():
		}
	}
	close(file)
	g.Wait()
	return context.Cause(ctx)
}

// tranche telecharge des morceaux qui se suivent ; rend combien sont poses, meme si la connexion coupe en route.
func (p *pose) tranche(ctx context.Context, v []int, vers map[int][]endroit, t []byte) (int, error) {
	ctx, coupe := context.WithCancel(ctx)
	defer coupe()
	garde := time.AfterFunc(silence, coupe)
	defer garde.Stop()
	a, z := p.liste.Morceaux[v[0]], p.liste.Morceaux[v[len(v)-1]]
	q, err := http.NewRequestWithContext(ctx, http.MethodGet, p.liste.Paquets[a.Paquet].URL, nil)
	if err != nil {
		return 0, err
	}
	q.Header.Set("Range", fmt.Sprintf("bytes=%d-%d", a.Position, z.Position+z.Taille-1))
	r, err := p.reseau.Do(q)
	if err != nil {
		return 0, err
	}
	defer r.Body.Close()
	if r.StatusCode >= 500 || r.StatusCode == http.StatusTooManyRequests {
		return 0, errors.New(r.Status)
	}
	if r.StatusCode != http.StatusPartialContent || !strings.HasPrefix(r.Header.Get("Content-Range"), fmt.Sprintf("bytes %d-", a.Position)) {
		return 0, fmt.Errorf("%w (%s)", errReponse, r.Status)
	}
	for n, i := range v {
		m := p.liste.Morceaux[i]
		for lu := 0; lu < int(m.Taille); {
			k, err := r.Body.Read(t[lu:m.Taille])
			lu += k
			if k > 0 {
				garde.Reset(silence)
			}
			if err != nil && lu < int(m.Taille) {
				return n, err
			}
		}
		if sha256.Sum256(t[:m.Taille]) != m.Empreinte {
			return n, fmt.Errorf("%w (empreinte)", errReponse)
		}
		if err := p.ecrit(t[:m.Taille], vers[i]); err != nil {
			return n, erreurDisque{err}
		}
		p.fait.Add(m.Taille)
	}
	return len(v), nil
}

func dort(ctx context.Context, d time.Duration) bool {
	select {
	case <-ctx.Done():
		return false
	case <-time.After(d):
		return true
	}
}

// ------------------------------------------------------------------ Fin
// metEnPlace remplace les fichiers. Rien ne bouge si l'un d'eux est pris : le serveur doit etre ferme.
func (p *pose) metEnPlace(l []*Fichier) error {
	for _, f := range l {
		if c := p.sur(f.Chemin); occupe(c) {
			return errors.New(dit(tTourne))
		}
	}
	for _, f := range l {
		if err := os.Rename(p.sur(f.Chemin)+".neuf", p.sur(f.Chemin)); err != nil {
			return err
		}
	}
	return nil
}

// retire enleve ce que la version d'avant avait pose et dont la nouvelle ne se sert plus, si personne ne l'a change.
func (p *pose) retire(avant *Liste) (fait bool) {
	la := map[string]bool{}
	for _, f := range p.liste.Fichiers {
		la[strings.ToLower(f.Chemin)] = true
	}
	for _, f := range avant.Fichiers {
		if c := strings.ToLower(f.Chemin); la[c] || aElle[c] {
			continue
		}
		if s, err := os.Stat(p.sur(f.Chemin)); err == nil && s.Size() == f.Taille && os.Remove(p.sur(f.Chemin)) == nil {
			fait = true
		}
	}
	return fait
}

// montre tient la ligne d'avancement a jour jusqu'a l'appel de la fonction rendue.
func (p *pose) montre(quoi cleTexte, total int64) func() {
	p.fait.Store(0)
	p.total.Store(total)
	p.coupe.Store(false)
	if total == 0 {
		return func() {}
	}
	stop, fini := make(chan struct{}), make(chan struct{})
	go func() {
		defer close(fini)
		type point struct {
			t time.Time
			n int64
		}
		passe := []point{{time.Now(), 0}}
		dixieme := int64(-1)
		trace := func() {
			n := min(p.fait.Load(), total)
			passe = append(passe, point{time.Now(), n})
			if len(passe) > 40 { // le debit des vingt dernieres secondes
				passe = passe[1:]
			}
			debit := float64(n-passe[0].n) / max(0.001, time.Since(passe[0].t).Seconds())
			l := fmt.Sprintf("  %s  %3d %%   %s / %s", dit(quoi), n*100/total, grandeur(n), grandeur(total))
			if p.coupe.Load() {
				l += "   " + dit(tCoupure)
			} else if n < total && debit > 1e4 {
				l += fmt.Sprintf("   %s/s   %s %s", grandeur(int64(debit)), dit(tReste), duree(float64(total-n)/debit))
			}
			if p.ecran {
				fmt.Printf("\r%-110s", l)
			} else if d := n * 10 / total; d != dixieme {
				dixieme = d
				fmt.Println(l)
			}
		}
		h := time.NewTicker(500 * time.Millisecond)
		defer h.Stop()
		for {
			select {
			case <-h.C:
				trace()
			case <-stop:
				trace()
				if p.ecran {
					fmt.Println()
				}
				return
			}
		}
	}()
	var une sync.Once
	return func() { une.Do(func() { close(stop); <-fini }) }
}

func duree(s float64) string {
	switch {
	case s < 60:
		return fmt.Sprintf("%.0f s", s)
	case s < 3600:
		return fmt.Sprintf("%.0f min", s/60)
	default:
		return fmt.Sprintf("%.0f h %02.0f", float64(int(s/3600)), float64(int(s/60)%60))
	}
}
