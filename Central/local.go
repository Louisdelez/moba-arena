package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log"
	"net"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"time"

	"github.com/jackc/pgx/v5"
)

// Tout sur une seule machine : « central local » fabrique sa base PostgreSQL au premier lancement, la demarre, puis fait tourner le service.
// La base n'ecoute que sur cette machine, avec un mot de passe tire au hasard qui ne quitte pas le dossier « donnees ».
type BaseLocale struct {
	Outils  string // dossier « bin » de PostgreSQL
	Dossier string
	Port    int
	Mdp     string
	Url     string
}

func outil(nom string) string {
	if runtime.GOOS == "windows" {
		return nom + ".exe"
	}
	return nom
}

func cherchePostgres(donne string) (string, error) {
	ici, _ := os.Executable()
	l := []string{donne, os.Getenv("MOBA_PG"), filepath.Join(filepath.Dir(ici), "pgsql"), "pgsql", `D:\Programmes\PostgreSQL`, `D:\Programmes\PostgreSQL\pgsql`}
	if p, err := exec.LookPath(outil("pg_ctl")); err == nil {
		l = append(l, filepath.Dir(filepath.Dir(p)))
	}
	for _, d := range l {
		if d == "" {
			continue
		}
		if _, err := os.Stat(filepath.Join(d, "bin", outil("pg_ctl"))); err == nil {
			return filepath.Abs(filepath.Join(d, "bin"))
		}
	}
	return "", errors.New("PostgreSQL est introuvable : mettez son dossier « pgsql » à côté du service")
}

func portLibre(prefere int) int {
	for _, p := range []int{prefere, 0} {
		if l, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", p)); err == nil {
			defer l.Close()
			return l.Addr().(*net.TCPAddr).Port
		}
	}
	return prefere
}

// ouvreLocale prepare la base si besoin et la demarre.
func ouvreLocale(ctx context.Context, outils, dossier string, port int) (*BaseLocale, error) {
	dossier, err := filepath.Abs(dossier)
	if err != nil {
		return nil, err
	}
	b := &BaseLocale{Outils: outils, Dossier: dossier}
	pg, garde := filepath.Join(dossier, "pg"), filepath.Join(dossier, "base.json")
	if o, err := os.ReadFile(garde); err == nil {
		if err := json.Unmarshal(o, b); err != nil {
			return nil, fmt.Errorf("%s est illisible : %w", garde, err)
		}
		b.Outils, b.Dossier = outils, dossier
	} else {
		if _, err := os.Stat(pg); err == nil {
			return nil, fmt.Errorf("%s existe mais son mot de passe (base.json) a disparu", pg)
		}
		if err := os.MkdirAll(dossier, 0o700); err != nil {
			return nil, err
		}
		b.Mdp, b.Port = jeton(), portLibre(port)
		f := filepath.Join(dossier, "mdp.tmp")
		if err := os.WriteFile(f, []byte(b.Mdp), 0o600); err != nil {
			return nil, err
		}
		log.Print("Première fois : je prépare la base de données")
		err := b.lance(ctx, "initdb", "-D", pg, "-U", "moba", "-A", "scram-sha-256", "--pwfile="+f, "-E", "UTF8", "--locale=C")
		os.Remove(f)
		if err != nil {
			os.RemoveAll(pg) // a moitie faite : elle generait la fois suivante
			return nil, err
		}
		if err := b.garde(garde); err != nil {
			return nil, err
		}
	}
	if b.lance(ctx, "pg_ctl", "status", "-D", pg) != nil {
		if p := portLibre(b.Port); p != b.Port { // un autre programme a pris notre port depuis la derniere fois
			b.Port = p
			if err := b.garde(garde); err != nil {
				return nil, err
			}
		}
		opt := fmt.Sprintf("-p %d -c listen_addresses=127.0.0.1 -c unix_socket_directories= -c max_connections=40", b.Port)
		if err := b.lance(ctx, "pg_ctl", "start", "-D", pg, "-w", "-t", "60", "-l", filepath.Join(dossier, "pg.log"), "-o", opt); err != nil {
			return nil, fmt.Errorf("la base ne démarre pas (voir %s) : %w", filepath.Join(dossier, "pg.log"), err)
		}
	}
	b.Url = fmt.Sprintf("postgres://moba:%s@127.0.0.1:%d/moba", b.Mdp, b.Port)
	c, err := pgx.Connect(ctx, strings.TrimSuffix(b.Url, "/moba")+"/postgres")
	if err != nil {
		return nil, err
	}
	defer c.Close(ctx)
	var la bool
	if err := c.QueryRow(ctx, "select exists(select 1 from pg_database where datname = 'moba')").Scan(&la); err != nil {
		return nil, err
	}
	if !la {
		if _, err := c.Exec(ctx, "create database moba"); err != nil {
			return nil, err
		}
	}
	return b, nil
}

// garde ecrit le port et le mot de passe a cote de la base, d'un seul coup : a moitie ecrits, elle ne s'ouvrirait plus.
func (b *BaseLocale) garde(fichier string) error {
	o, err := json.Marshal(b)
	if err != nil {
		return err
	}
	if err := os.WriteFile(fichier+".tmp", o, 0o600); err != nil {
		return err
	}
	return os.Rename(fichier+".tmp", fichier)
}

func (b *BaseLocale) lance(ctx context.Context, nom string, args ...string) error {
	ctx, f := context.WithTimeout(ctx, 2*time.Minute)
	defer f()
	c := exec.CommandContext(ctx, filepath.Join(b.Outils, outil(nom)), args...)
	c.WaitDelay = time.Second // le serveur de base garde nos sorties ouvertes : on ne l'attend pas
	if nom == "pg_ctl" {
		return c.Run()
	}
	o, err := c.CombinedOutput()
	if err != nil {
		return fmt.Errorf("%s : %w\n%s", nom, err, o)
	}
	return nil
}

func (b *BaseLocale) Ferme() {
	b.lance(context.Background(), "pg_ctl", "stop", "-D", filepath.Join(b.Dossier, "pg"), "-m", "fast", "-w")
}
