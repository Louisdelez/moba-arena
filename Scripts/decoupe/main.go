//go:build !installeur

// decoupe prepare un gros jeu pour Epicube Hub : des paquets de morceaux de moins de 2 Gio (la limite
// de GitHub), et la liste qui dit comment reconstruire chaque fichier. D'une version a l'autre, seuls
// les morceaux nouveaux sont a publier et a telecharger.
//
//	decoupe -dossier <jeu> -version 0.1.0 -executable MobaArena.exe
//	        -adresse https://github.com/Louisdelez/moba-arena/releases/download/v0.1.0
//	        -nom moba-arena [-avant <ancien morceaux.json>]... [-exclure <chemin>]... -sortie <dossier>
//	decoupe verifie -liste <morceaux.json> -paquets <dossier> [-paquets <dossier>]... [-vers <dossier>]
package main

import (
	"flag"
	"fmt"
	"os"
	"strings"
	"time"
)

// plusieurs : une option que l'on peut repeter.
type plusieurs []string

func (p *plusieurs) String() string     { return strings.Join(*p, ", ") }
func (p *plusieurs) Set(v string) error { *p = append(*p, v); return nil }

func main() {
	var err error
	if len(os.Args) > 1 && os.Args[1] == "verifie" {
		err = ordreVerifie(os.Args[2:])
	} else {
		err = ordreFabrique(os.Args[1:])
	}
	if err != nil {
		fmt.Fprintln(os.Stderr, "ERREUR :", err)
		os.Exit(1)
	}
}

func ordreFabrique(args []string) error {
	var o options
	f := flag.NewFlagSet("decoupe", flag.ExitOnError)
	f.StringVar(&o.Dossier, "dossier", "", "dossier du jeu pret a jouer")
	f.StringVar(&o.Version, "version", "", "numero de version, celui de l'etiquette sans le v")
	f.StringVar(&o.Executable, "executable", "", "executable a lancer, relatif au dossier (avec des /)")
	f.StringVar(&o.Adresse, "adresse", "", "adresse des telechargements de la release")
	f.StringVar(&o.Nom, "nom", "", "nom court du jeu, debut du nom des fichiers")
	f.Var((*plusieurs)(&o.Avant), "avant", "morceaux.json deja publie, dont les paquets resservent (facultatif, repetable)")
	f.StringVar(&o.Sortie, "sortie", "", "dossier ou poser les paquets, la liste et l'archive")
	f.Var((*plusieurs)(&o.Exclus), "exclure", "chemin du jeu a ne pas publier (facultatif, repetable)")
	f.Parse(args)
	if f.NArg() > 0 {
		return fmt.Errorf("argument en trop : %s", f.Arg(0))
	}
	debut := time.Now()
	b, err := fabrique(o)
	if err != nil {
		return err
	}
	l := b.Liste
	fmt.Printf("Version %s : %d fichiers, %s, %d morceaux\n", l.Version, len(l.Fichiers), poids(l.Taille), len(l.Morceaux))
	fmt.Printf("A telecharger depuis zero : %s dans %d paquets\n", poids(sommeMorceaux(l)), len(l.Paquets))
	if len(o.Avant) > 0 {
		fmt.Printf("Nouveau par rapport a ce qui est deja en ligne : %s\n", poids(b.NouveauxPoids))
	}
	fmt.Printf("Temps : %.0f s\n\nA joindre a la release :\n", time.Since(debut).Seconds())
	for _, p := range append([]string{b.Archive}, b.Paquets...) {
		i, err := os.Stat(p)
		if err != nil {
			return err
		}
		fmt.Printf("  %s (%s)\n", p, poids(i.Size()))
	}
	if s := suspects(l); len(s) > 0 {
		fmt.Printf("\nATTENTION : ces dossiers ressemblent aux donnees de ce PC (comptes, sauvegardes), pas au jeu.\n"+
			"Ne publiez pas cette version sans les avoir regardes ; -exclure les laisse de cote :\n  %s\n", strings.Join(s, "\n  "))
	}
	return nil
}

func ordreVerifie(args []string) error {
	var paquets plusieurs
	f := flag.NewFlagSet("decoupe verifie", flag.ExitOnError)
	liste := f.String("liste", "", "le morceaux.json a verifier")
	vers := f.String("vers", "", "dossier vide ou ecrire le jeu reconstruit (facultatif)")
	f.Var(&paquets, "paquets", "dossier des paquets (repetable : une mise a jour cite aussi les anciens)")
	f.Parse(args)
	if *liste == "" || len(paquets) == 0 || f.NArg() > 0 {
		return fmt.Errorf("usage : decoupe verifie -liste <morceaux.json> -paquets <dossier> [-vers <dossier>]")
	}
	debut := time.Now()
	l, err := verifie(*liste, paquets, *vers)
	if err != nil {
		return err
	}
	fmt.Printf("Version %s : %d fichiers reconstruits, %s, toutes les empreintes sont bonnes (%.0f s)\n",
		l.Version, len(l.Fichiers), poids(l.Taille), time.Since(debut).Seconds())
	return nil
}
