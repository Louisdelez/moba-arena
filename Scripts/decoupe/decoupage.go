package main

import "io"

// Le decoupage selon le contenu (FastCDC) : une coupe tombe la ou les derniers octets lus ont une
// certaine forme, pas a une distance fixe. Quelques octets ajoutes au debut d'un gros fichier ne
// deplacent donc que la premiere coupe ; tous les morceaux suivants restent les memes.
//
// Ces valeurs font partie du format, comme la table : les changer fait tout retelecharger une fois.
const (
	tailleMin     = 256 << 10
	tailleMoyenne = 1 << 20
	tailleMax     = 4 << 20

	// Une coupe demande des bits de tete a zero : 22 avant la taille moyenne, 18 apres. Les tailles
	// se resserrent ainsi autour de la moyenne.
	seuilAvant = uint64(1) << (64 - 22)
	seuilApres = uint64(1) << (64 - 18)
)

// coupe rend la taille du premier morceau de d. Il faut lui donner au moins tailleMax octets,
// ou tout ce qui reste du fichier.
func coupe(d []byte) int {
	if len(d) <= tailleMin {
		return len(d)
	}
	if len(d) > tailleMax {
		d = d[:tailleMax]
	}
	milieu := min(len(d), tailleMoyenne)
	var e uint64
	for i, o := range d[tailleMin:milieu] {
		e = e<<1 + table[o]
		if e < seuilAvant {
			return tailleMin + i + 1
		}
	}
	for i, o := range d[milieu:] {
		e = e<<1 + table[o]
		if e < seuilApres {
			return milieu + i + 1
		}
	}
	return len(d)
}

// decoupe lit r jusqu'au bout et donne chaque morceau, dans l'ordre. La tranche donnee n'est
// valable que le temps de l'appel. Le tampon (plusieurs fois tailleMax) sert a tous les fichiers.
func decoupe(r io.Reader, tampon []byte, donne func([]byte) error) error {
	debut, fin, fini := 0, 0, false
	for {
		if !fini && fin-debut < tailleMax {
			fin = copy(tampon, tampon[debut:fin])
			debut = 0
			n, err := io.ReadFull(r, tampon[fin:])
			fin += n
			if err == io.EOF || err == io.ErrUnexpectedEOF {
				fini = true
			} else if err != nil {
				return err
			}
		}
		if debut == fin {
			return nil
		}
		n := coupe(tampon[debut:fin])
		if err := donne(tampon[debut : debut+n]); err != nil {
			return err
		}
		debut += n
	}
}
