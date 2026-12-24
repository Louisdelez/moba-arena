package main

import (
	"crypto/sha256"
	"runtime"
	"sync/atomic"
)

// bloc porte un morceau d'un bout a l'autre du travail. Les blocs sont en nombre fixe et resservent :
// c'est ce qui borne la memoire (nbBlocs x tailleMax, soit 128 Mio), quelle que soit la taille du jeu.
type bloc struct {
	d      []byte
	e      empreinte
	pret   chan struct{} // recoit une valeur quand e est calculee
	usages atomic.Int32  // ceux qui n'ont pas fini de lire d
}

const nbBlocs = 32

// chaine : un seul lecteur donne des blocs, tous les coeurs calculent les empreintes.
type chaine struct {
	libres  chan *bloc
	aHacher chan *bloc
}

func nouvelleChaine() *chaine {
	c := &chaine{libres: make(chan *bloc, nbBlocs), aHacher: make(chan *bloc, nbBlocs)}
	for range nbBlocs {
		c.libres <- &bloc{d: make([]byte, 0, tailleMax), pret: make(chan struct{}, 1)}
	}
	for range runtime.GOMAXPROCS(0) {
		go func() {
			for b := range c.aHacher {
				b.e = sha256.Sum256(b.d)
				b.pret <- struct{}{}
			}
		}()
	}
	return c
}

// prend attend un bloc libre ; il sera rendu apres `usages` appels de rend.
func (c *chaine) prend(usages int32) *bloc {
	b := <-c.libres
	b.usages.Store(usages)
	return b
}

func (c *chaine) rend(b *bloc) {
	if b.usages.Add(-1) == 0 {
		c.libres <- b
	}
}

func (c *chaine) ferme() { close(c.aHacher) }
