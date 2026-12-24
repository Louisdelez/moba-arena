package main

import (
	"encoding/binary"
	"encoding/hex"
	"errors"
	"log"
	"net"
	"net/netip"
	"sync"
	"sync/atomic"
	"time"
)

// Le relais : la personne qui heberge et celles qui la rejoignent parlent toutes a cette machine, en sortant de chez elles. Personne n'ouvre
// de port sur sa box, et personne ne voit l'adresse internet des autres.
//
//	hebergeur  -> relais : « Inscrit » + jeton, toutes les 5 secondes ; puis « Donnees » + canal + paquet du jeu
//	joueur     -> relais : « Joint » + jeton ; puis les paquets du jeu tels quels
//	relais     -> joueur : les paquets du jeu tels quels ; pour lui, le relais EST le serveur
//
// Les jetons viennent du service central. Une adresse inconnue n'obtient jamais plus d'octets qu'elle n'en envoie.
const (
	signeRelais = 0x5252424D // « MBRR »
	signeJeu    = 0x4152424D // « MBRA »
	rInscrit    = 1
	rInscritOK  = 2
	rJoint      = 3
	rJointOK    = 4
	rInconnu    = 5
	rDonnees    = 6
	entete      = 9 // signe, genre, canal

	silenceCanal = 60 * time.Second
)

type cleJeton [16]byte

type Salle struct {
	ID       int64
	jeton    cleJeton
	adr      netip.AddrPort
	vu       time.Time
	canaux   map[uint32]*Canal
	prochain uint32
	Octets   atomic.Int64
}

type Canal struct {
	id     uint32
	salle  *Salle
	jeton  cleJeton
	adr    netip.AddrPort
	vu     time.Time
	cree   time.Time
	aller  seau
	retour seau
}

// seau : un debit moyen, avec une reserve pour les pointes.
type seau struct {
	reste float64
	quand time.Time
}

func (s *seau) prend(n int, parSeconde, reserve float64, now time.Time) bool {
	if s.quand.IsZero() {
		s.reste = reserve
	} else {
		s.reste = min(reserve, s.reste+now.Sub(s.quand).Seconds()*parSeconde)
	}
	s.quand = now
	if s.reste < float64(n) {
		return false
	}
	s.reste -= float64(n)
	return true
}

type Relais struct {
	c        *net.UDPConn
	mu       sync.Mutex
	salles   map[cleJeton]*Salle
	entrees  map[cleJeton]*Canal
	parAdr   map[netip.AddrPort]*Canal
	serveurs map[netip.AddrPort]*Salle
	inconnus seau
	Octets   atomic.Int64
	Paquets  atomic.Int64
}

func ouvreRelais(ecoute string) (*Relais, error) {
	a, err := net.ResolveUDPAddr("udp", ecoute)
	if err != nil {
		return nil, err
	}
	c, err := net.ListenUDP("udp", a)
	if err != nil {
		return nil, err
	}
	c.SetReadBuffer(8 << 20)
	c.SetWriteBuffer(8 << 20)
	r := &Relais{c: c, salles: map[cleJeton]*Salle{}, entrees: map[cleJeton]*Canal{}, parAdr: map[netip.AddrPort]*Canal{}, serveurs: map[netip.AddrPort]*Salle{}}
	go r.lit()
	return r, nil
}

func (r *Relais) Port() int { return r.c.LocalAddr().(*net.UDPAddr).Port }
func (r *Relais) Ferme()    { r.c.Close() }

func neufJeton() cleJeton        { var k cleJeton; copy(k[:], hasard(16)); return k }
func (k cleJeton) Texte() string { return hex.EncodeToString(k[:]) }

// OuvreSalle prepare la place d'un serveur ; il s'y inscrira avec le jeton rendu.
func (r *Relais) OuvreSalle(id int64) *Salle {
	s := &Salle{ID: id, jeton: neufJeton(), canaux: map[uint32]*Canal{}, prochain: 1}
	r.mu.Lock()
	r.salles[s.jeton] = s
	r.mu.Unlock()
	return s
}

func (r *Relais) FermeSalle(s *Salle) {
	if s == nil {
		return
	}
	r.mu.Lock()
	defer r.mu.Unlock()
	delete(r.salles, s.jeton)
	if r.serveurs[s.adr] == s {
		delete(r.serveurs, s.adr)
	}
	for _, c := range s.canaux {
		r.oublie(c)
	}
}

func (r *Relais) oublie(c *Canal) {
	delete(c.salle.canaux, c.id)
	delete(r.entrees, c.jeton)
	if r.parAdr[c.adr] == c {
		delete(r.parAdr, c.adr)
	}
}

// Invite donne a une personne le droit d'entrer dans une salle.
func (r *Relais) Invite(s *Salle) *Canal {
	now := time.Now()
	r.mu.Lock()
	defer r.mu.Unlock()
	c := &Canal{id: s.prochain, salle: s, jeton: neufJeton(), vu: now, cree: now}
	s.prochain++
	s.canaux[c.id] = c
	r.entrees[c.jeton] = c
	return c
}

func (r *Relais) Retire(c *Canal) { r.mu.Lock(); r.oublie(c); r.mu.Unlock() }

func (r *Relais) Menage() {
	now := time.Now()
	r.mu.Lock()
	defer r.mu.Unlock()
	for _, c := range r.entrees {
		if now.Sub(c.vu) > silenceCanal {
			r.oublie(c)
		}
	}
}

func (r *Relais) lit() {
	var o [2048]byte
	for {
		n, de, err := r.c.ReadFromUDPAddrPort(o[entete:])
		if errors.Is(err, net.ErrClosed) {
			return
		}
		if err != nil {
			continue // sous Windows, « port injoignable » d'un joueur parti remonte ici
		}
		r.Octets.Add(int64(n))
		r.Paquets.Add(1)
		r.traite(o[:entete+n], netip.AddrPortFrom(de.Addr().Unmap(), de.Port()), time.Now())
	}
}

// traite : o porte « entete » octets libres devant le paquet, pour ne rien recopier.
func (r *Relais) traite(o []byte, de netip.AddrPort, now time.Time) {
	p := o[entete:]
	if len(p) < 5 {
		return
	}
	signe := binary.LittleEndian.Uint32(p)
	r.mu.Lock()
	if signe == signeJeu { // un joueur deja entre
		c := r.parAdr[de]
		if c == nil || !c.salle.adr.IsValid() || !c.aller.prend(len(p), 256<<10, 1<<20, now) {
			r.mu.Unlock()
			return
		}
		c.vu = now
		vers := c.salle.adr
		id := c.id
		c.salle.Octets.Add(int64(len(p)))
		r.mu.Unlock()
		binary.LittleEndian.PutUint32(o, signeRelais)
		o[4] = rDonnees
		binary.LittleEndian.PutUint32(o[5:], id)
		r.c.WriteToUDPAddrPort(o, vers)
		return
	}
	defer r.mu.Unlock()
	if signe != signeRelais {
		return
	}
	switch p[4] {
	case rDonnees: // le serveur parle a un joueur
		s := r.serveurs[de]
		if s == nil || len(p) <= entete {
			return
		}
		s.vu = now
		c := s.canaux[binary.LittleEndian.Uint32(p[5:])]
		if c == nil || !c.adr.IsValid() || !c.retour.prend(len(p), 4<<20, 8<<20, now) {
			return
		}
		s.Octets.Add(int64(len(p)))
		r.c.WriteToUDPAddrPort(p[entete:], c.adr)
	case rInscrit, rJoint: // signe, genre, jeton, echo ; complete a 64 octets
		if len(p) < 64 {
			return
		}
		if r.serveurs[de] == nil && r.parAdr[de] == nil && !r.inconnus.prend(1, 500, 1000, now) {
			return
		}
		var k cleJeton
		copy(k[:], p[5:21])
		rep := make([]byte, 0, 32)
		rep = binary.LittleEndian.AppendUint32(rep, signeRelais)
		ok := byte(rInconnu)
		if p[4] == rInscrit {
			if s := r.salles[k]; s != nil {
				if s.adr != de {
					if r.serveurs[s.adr] == s {
						delete(r.serveurs, s.adr)
					}
					s.adr = de
					r.serveurs[de] = s
				}
				s.vu = now
				ok = rInscritOK
			}
		} else if c := r.entrees[k]; c != nil {
			if c.adr != de { // premiere venue, ou box qui a change de port en route
				if r.parAdr[c.adr] == c {
					delete(r.parAdr, c.adr)
				}
				c.adr = de
				r.parAdr[de] = c
			}
			c.vu = now
			ok = rJointOK
		}
		rep = append(rep, ok)
		rep = append(rep, p[21:29]...) // l'echo : de quoi mesurer l'aller-retour
		r.c.WriteToUDPAddrPort(rep, de)
	}
}

func (r *Relais) journal() {
	av := int64(0)
	for range time.Tick(time.Minute) {
		o := r.Octets.Load()
		r.mu.Lock()
		s, j := len(r.serveurs), len(r.parAdr)
		r.mu.Unlock()
		if o != av {
			log.Printf("relais : %d serveurs, %d joueurs, %d Ko/s", s, j, (o-av)/60/1024)
		}
		av = o
	}
}
