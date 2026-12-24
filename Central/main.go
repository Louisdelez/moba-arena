// Le service central de Moba Arena : comptes, amis, recherche de parties, classement, et le relais qui permet d'heberger sans ouvrir de port.
//
//	central                       demarre le service
//	central local                 pareil, avec sa propre base PostgreSQL sur cette machine
//	central local -seul           pareil, lance par le jeu : il s'arrete quand plus personne ne s'en sert
//	central cle « nom »           fabrique la cle d'un serveur public reconnu (il pourra tenir des parties classees)
//	central saison                commence une nouvelle saison classee
//	central suspend pseudo jours  suspend un compte (0 jour : le retablit)
//	central certificat adresse    fabrique un certificat pour une machine sans nom de domaine
//	central sante                 dit si le service de cette machine repond (pour Docker)
package main

import (
	"context"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/tls"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/hex"
	"encoding/pem"
	"errors"
	"flag"
	"fmt"
	"log"
	"math/big"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"
	"time"

	"golang.org/x/crypto/acme/autocert"
)

var (
	seul     bool         // lance par le jeu, sans personne pour l'arreter
	ecouteur net.Listener // place prise avant meme d'ouvrir la base
)

// seulAttente : sans jeu ni serveur relie pendant ce temps, le service lance par le jeu s'en va.
const seulAttente = 2 * time.Minute

// journalFichier : sans fenetre, ce qui se passe s'ecrit dans donnees/central.log.
func journalFichier(dossier string) {
	if os.MkdirAll(dossier, 0o700) != nil {
		return
	}
	n := filepath.Join(dossier, "central.log")
	if i, err := os.Stat(n); err == nil && i.Size() > 5<<20 {
		os.Rename(n, n+".avant")
	}
	if f, err := os.OpenFile(n, os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0o600); err == nil {
		log.SetOutput(f)
	}
}

func main() {
	log.SetFlags(log.Ldate | log.Ltime)
	fichier := flag.String("config", "central.json", "fichier de réglages")
	flag.Parse()
	if flag.Arg(0) == "certificat" {
		if err := fabriqueCertificat(flag.Arg(1)); err != nil {
			log.Fatal(err)
		}
		return
	}
	if flag.Arg(0) == "sante" {
		if err := enSante(*fichier); err != nil {
			log.Fatal(err)
		}
		return
	}
	ctx := context.Background()
	ordre := flag.Args()
	if len(ordre) > 0 && ordre[0] == "local" { // « central local cle ... » marche aussi
		ordre = ordre[1:]
		if len(ordre) > 0 && ordre[0] == "-seul" {
			ordre, seul = ordre[1:], true
			journalFichier("donnees")
		}
		if len(ordre) == 0 { // deux jeux lances ensemble : le second trouve la place prise, et laisse la base au premier
			os.Setenv("CENTRAL_BASE", "locale") // la vraie adresse vient plus bas, quand la base tourne
			cfg, err := litConfig(*fichier)
			if err != nil {
				log.Fatal(err)
			}
			if ecouteur, err = net.Listen("tcp", cfg.Ecoute); err != nil {
				log.Printf("Le service tourne déjà : %v", err)
				return
			}
		}
		outils, err := cherchePostgres("")
		if err != nil {
			log.Fatal(err)
		}
		l, err := ouvreLocale(ctx, outils, "donnees", 5439)
		if err != nil {
			log.Fatal(err)
		}
		defer l.Ferme()
		os.Setenv("CENTRAL_BASE", l.Url)
	}
	if err := travaille(ctx, *fichier, ordre); err != nil {
		log.Print(err)
	}
}

func travaille(ctx context.Context, fichier string, ordre []string) error {
	arg := func(i int) string {
		if i < len(ordre) {
			return ordre[i]
		}
		return ""
	}
	cfg, err := litConfig(fichier)
	if err != nil {
		return err
	}
	b, err := ouvreBase(ctx, cfg.Base)
	if err != nil {
		return err
	}
	defer b.Close()
	switch arg(0) {
	case "":
		return sert(ctx, cfg, b)
	case "cle":
		k := hex.EncodeToString(hasard(24))
		if _, err := b.Exec(ctx, "insert into cles_serveurs (cle, nom) values ($1, $2)", empreinte(k), strings.Join(ordre[1:], " ")); err != nil {
			return err
		}
		fmt.Println("À écrire dans le serveur.json du serveur, ligne « cle_central ». Elle ne sera plus jamais montrée :")
		fmt.Println(k)
	case "saison":
		n := b.saison(ctx) + 1
		if err := b.regle(ctx, "saison", strconv.Itoa(n)); err != nil {
			return err
		}
		fmt.Printf("Saison %d. Redémarrez le service.\n", n)
	case "suspend":
		co := nouveauxComptes(b)
		co.epicube, _ = cleEpicube(cfg.Epicube)
		j, err := strconv.Atoi(arg(2))
		if err != nil {
			return errors.New("combien de jours ? exemple : central suspend pseudo 7")
		}
		t, err := b.Exec(ctx, "update comptes set banni_jusqua = case when $2 > 0 then now() + make_interval(days => $2) end where pseudo_cle = $1", co.cle(arg(1)), j)
		if err != nil {
			return err
		}
		if t.RowsAffected() == 0 {
			return errors.New("personne ne porte ce pseudo")
		}
		b.Exec(ctx, "delete from sessions s using comptes c where c.id = s.compte and c.pseudo_cle = $1", co.cle(arg(1)))
		fmt.Println("Fait. La personne sera refusée à sa prochaine connexion.")
	default:
		return errors.New("ordre inconnu : local, cle, saison, suspend, certificat, sante")
	}
	return nil
}

// enSante interroge le service qui tourne ici, sans ouvrir la base.
func enSante(fichier string) error {
	cfg, err := litConfig(fichier)
	if err != nil {
		return err
	}
	_, port, err := net.SplitHostPort(cfg.Ecoute)
	if err != nil {
		return err
	}
	r, err := (&http.Client{Timeout: 4 * time.Second}).Get("http://127.0.0.1:" + port + "/sante")
	if err != nil {
		return err
	}
	r.Body.Close()
	if r.StatusCode != http.StatusOK {
		return errors.New(r.Status)
	}
	return nil
}

func sert(ctx context.Context, cfg Config, b *Base) error {
	hote, _, err := net.SplitHostPort(cfg.Ecoute)
	if err != nil {
		return fmt.Errorf("« ecoute » : %w", err)
	}
	ip := net.ParseIP(hote)
	ici := hote == "localhost" || ip != nil && ip.IsLoopback()
	chiffre := cfg.Domaine != "" || cfg.Certificat != ""
	if !ici && !chiffre && !cfg.SansChiffrement {
		return errors.New("sans certificat, les mots de passe passeraient en clair sur internet : remplissez « domaine » ou « certificat » (voir docs/CENTRAL.md)")
	}
	if ici && strings.HasPrefix(cfg.Relais, ":") { // un service qui n'ecoute que cette machine n'a pas a deranger son pare-feu
		cfg.Relais = "127.0.0.1" + cfg.Relais
	}
	r, err := ouvreRelais(cfg.Relais)
	if err != nil {
		return fmt.Errorf("relais : %w", err)
	}
	defer r.Ferme()
	go r.journal()
	c := nouveauCentral(cfg, b, r)
	go c.entretien()
	go c.tourne()
	s := &http.Server{Addr: cfg.Ecoute, Handler: c.routes(), ReadHeaderTimeout: 10 * time.Second, IdleTimeout: 60 * time.Second, MaxHeaderBytes: 16 << 10}
	l := ecouteur
	if l == nil {
		if l, err = net.Listen("tcp", cfg.Ecoute); err != nil {
			return err
		}
	}
	switch {
	case cfg.Domaine != "":
		if err := os.MkdirAll(cfg.Donnees, 0o700); err != nil {
			return err
		}
		m := &autocert.Manager{Prompt: autocert.AcceptTOS, HostPolicy: autocert.HostWhitelist(cfg.Domaine), Cache: autocert.DirCache(filepath.Join(cfg.Donnees, "certificats"))}
		s.TLSConfig = m.TLSConfig()
		go func() { // Let's Encrypt verifie le domaine par le port 80
			if err := http.ListenAndServe(":80", m.HTTPHandler(nil)); err != nil {
				log.Printf("port 80 : %v (le certificat ne pourra pas être renouvelé)", err)
			}
		}()
		l = tls.NewListener(l, s.TLSConfig)
	case cfg.Certificat != "":
		k, err := tls.LoadX509KeyPair(cfg.Certificat, cfg.Cle)
		if err != nil {
			return err
		}
		s.TLSConfig = &tls.Config{Certificates: []tls.Certificate{k}, MinVersion: tls.VersionTLS12}
		l = tls.NewListener(l, s.TLSConfig)
	}
	log.Printf("Service central prêt : %s (chiffré : %v), relais UDP %s, saison %d", cfg.Ecoute, chiffre, cfg.Relais, c.saison)
	fin := make(chan os.Signal, 1)
	signal.Notify(fin, os.Interrupt, syscall.SIGTERM)
	erreur := make(chan error, 1)
	go func() { erreur <- s.Serve(l) }()
	personne := make(chan bool, 1)
	if seul {
		go func() {
			for vu := time.Now(); time.Since(vu) < seulAttente; time.Sleep(time.Second) {
				if c.liens.Load() > 0 {
					vu = time.Now()
				}
			}
			personne <- true
		}()
	}
	select {
	case <-personne:
		log.Print("Plus personne : le service s’arrête")
		err = nil
	case err = <-erreur:
	case <-fin:
		log.Print("Arrêt : les écritures en cours se terminent")
		err = nil
	}
	close(c.stop)
	x, f := context.WithTimeout(ctx, 5*time.Second)
	defer f()
	s.Shutdown(x)
	c.suite.Fin()
	return err
}

// fabriqueCertificat : pour une machine que l'on joint par son adresse et non par un nom. Le jeu doit connaitre « certificat.pem »
// (dossier Content/Certificates) : il n'acceptera alors que cette machine.
func fabriqueCertificat(adresse string) error {
	if adresse == "" {
		return errors.New("pour quelle adresse ? exemple : central certificat 203.0.113.7")
	}
	for _, f := range []string{"certificat.pem", "cle.pem"} {
		if _, err := os.Stat(f); err == nil {
			return fmt.Errorf("%s existe déjà : le remplacer couperait tous les jeux qui le connaissent", f)
		}
	}
	k, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		return err
	}
	n, err := rand.Int(rand.Reader, new(big.Int).Lsh(big.NewInt(1), 120))
	if err != nil {
		return err
	}
	c := &x509.Certificate{SerialNumber: n, Subject: pkix.Name{CommonName: "Moba Arena"}, NotBefore: time.Now().Add(-time.Hour), NotAfter: time.Now().AddDate(10, 0, 0), KeyUsage: x509.KeyUsageDigitalSignature | x509.KeyUsageCertSign, ExtKeyUsage: []x509.ExtKeyUsage{x509.ExtKeyUsageServerAuth}, IsCA: true, BasicConstraintsValid: true}
	if ip := net.ParseIP(adresse); ip != nil {
		c.IPAddresses = []net.IP{ip}
	} else {
		c.DNSNames = []string{adresse}
	}
	o, err := x509.CreateCertificate(rand.Reader, c, c, &k.PublicKey, k)
	if err != nil {
		return err
	}
	kb, err := x509.MarshalECPrivateKey(k)
	if err != nil {
		return err
	}
	if err := os.WriteFile("cle.pem", pem.EncodeToMemory(&pem.Block{Type: "EC PRIVATE KEY", Bytes: kb}), 0o600); err != nil {
		return err
	}
	if err := os.WriteFile("certificat.pem", pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: o}), 0o644); err != nil {
		return err
	}
	fmt.Println("certificat.pem et cle.pem sont prêts. Seul certificat.pem se donne aux joueurs.")
	return nil
}
