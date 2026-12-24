package main

import (
	"context"
	"encoding/json"
	"fmt"
	"log"
	"net"
	"net/http"
	"net/netip"
	"slices"
	"strings"
	"sync"
	"time"

	"github.com/coder/websocket"
)

// M : un message qui part, en JSON. « t » dit de quoi il parle.
type M map[string]any

// Entrant : tout ce qu'un jeu ou un serveur peut envoyer. « n » revient dans la reponse.
type Entrant struct {
	T string `json:"t"`
	N int64  `json:"n"`

	Version     string `json:"version"`
	Identifiant string `json:"identifiant"`
	Pseudo      string `json:"pseudo"`
	Mdp         string `json:"mdp"`
	Neuf        string `json:"neuf"`
	Code        string `json:"code"`
	Jeton       string `json:"jeton"`
	Preuve      string `json:"preuve"`
	Garde       bool   `json:"garde"`

	ID     int64           `json:"id"`
	Partie int64           `json:"partie"`
	Nom    string          `json:"nom"`
	Texte  string          `json:"texte"`
	Etat   string          `json:"etat"`
	File   string          `json:"file"`
	Carte  string          `json:"carte"`
	Genre  string          `json:"genre"`
	Avant  int64           `json:"avant"`
	Hero   int             `json:"hero"`
	Chroma int             `json:"chroma"`
	Icone  int             `json:"icone"`
	Postes []int           `json:"postes"`
	Sorts  []int           `json:"sorts"`
	Page   string          `json:"page"`
	Oui    bool            `json:"oui"`
	Gagne  bool            `json:"gagne"`
	Prefs  json.RawMessage `json:"prefs"`
	Duree  int             `json:"duree"`
	Stats  *Stats          `json:"stats"`
	Regle  string          `json:"regle"`

	// Serveurs de partie
	Port      int              `json:"port"`
	Places    int              `json:"places"`
	Joueurs   int              `json:"joueurs"`
	Privee    bool             `json:"privee"`
	Mods      string           `json:"mods"`
	Auto      bool             `json:"auto"`
	Hote      bool             `json:"hote"`
	Rtt       int              `json:"rtt"`
	Comptes   []int64          `json:"comptes"`
	Cartes    []string         `json:"cartes"`
	Vainqueur int              `json:"vainqueur"`
	Resultats []ResultatJoueur `json:"resultats"`
	Billet    string           `json:"billet"`
	Sieges    []SiegeDit       `json:"sieges"`
}

// SiegeDit : une place d'une partie ouverte a la main, telle que son serveur la voit.
type SiegeDit struct {
	Siege  int   `json:"siege"`
	Poste  int   `json:"poste"`
	Compte int64 `json:"compte"`
	Hero   int   `json:"hero"`
}

// Liaison : une connexion WebSocket. Un seul ecrivain ; qui lit trop lentement est debranche.
type Liaison struct {
	c      *websocket.Conn
	ip     string
	sort   chan []byte
	ferme  context.CancelFunc
	ctx    context.Context
	une    sync.Once
	raison string
	debit  seau
}

func (l *Liaison) Dit(m M) {
	if l == nil {
		return
	}
	o, err := json.Marshal(m)
	if err != nil {
		log.Printf("message illisible : %v", err)
		return
	}
	select {
	case l.sort <- o:
	default:
		l.Coupe("trop lent")
	}
}

func (l *Liaison) Coupe(raison string) {
	if l == nil {
		return
	}
	l.une.Do(func() { l.raison = raison; l.ferme() })
}

func (l *Liaison) ecrit() {
	bat := time.NewTicker(20 * time.Second)
	defer bat.Stop()
	defer l.c.CloseNow()
	for {
		select {
		case o := <-l.sort:
			ctx, f := context.WithTimeout(context.Background(), 10*time.Second)
			err := l.c.Write(ctx, websocket.MessageText, o)
			f()
			if err != nil {
				l.Coupe("ecriture")
				return
			}
		case <-bat.C:
			ctx, f := context.WithTimeout(l.ctx, 25*time.Second)
			err := l.c.Ping(ctx)
			f()
			if err != nil && l.ctx.Err() == nil {
				l.Coupe("silence")
				return
			}
		case <-l.ctx.Done():
			// Ce qui attend part encore : « connecte ailleurs » doit arriver avant la coupure
			for {
				select {
				case o := <-l.sort:
					ctx, f := context.WithTimeout(context.Background(), 2*time.Second)
					l.c.Write(ctx, websocket.MessageText, o)
					f()
					continue
				default:
				}
				break
			}
			l.c.Close(websocket.StatusNormalClosure, "")
			return
		}
	}
}

// lit rend la main quand la connexion est finie.
func (l *Liaison) lit(traite func(*Entrant)) {
	for {
		// Pas l.ctx ici : l'annuler pendant une lecture fermerait la connexion avant les derniers mots. C'est « ecrit » qui la ferme.
		g, o, err := l.c.Read(context.Background())
		if err != nil || l.ctx.Err() != nil {
			l.Coupe("partie")
			return
		}
		if g != websocket.MessageText {
			continue
		}
		if !l.debit.prend(1, 25, 120, time.Now()) { // 25 messages par seconde, longtemps : personne ne joue comme ca
			l.Coupe("trop de messages")
			return
		}
		e := &Entrant{Vainqueur: -1, Hero: -1, Icone: -1, Chroma: -1}
		if json.Unmarshal(o, e) != nil {
			l.Coupe("message illisible")
			return
		}
		traite(e)
	}
}

// plages : « 10.0.0.1, 172.16.0.0/12 ». Une adresse seule vaut pour elle-meme.
func plages(s string) ([]netip.Prefix, error) {
	var l []netip.Prefix
	for _, x := range strings.Split(s, ",") {
		if x = strings.TrimSpace(x); x == "" {
			continue
		}
		p, err := netip.ParsePrefix(x)
		if a, e := netip.ParseAddr(x); e == nil {
			p, err = netip.PrefixFrom(a, a.BitLen()), nil
		}
		if err != nil {
			return nil, fmt.Errorf("« mandataires » : %q n'est pas une adresse", x)
		}
		l = append(l, p.Masked())
	}
	return l, nil
}

func adresseIP(r *http.Request, sur []netip.Prefix) string {
	h, _, err := net.SplitHostPort(r.RemoteAddr)
	if err != nil {
		h = r.RemoteAddr
	}
	// Derriere un serveur web connu (sur cette machine, ou nomme dans « mandataires »), la vraie adresse est dans l'en-tete ; venue d'ailleurs, cette ligne ne vaut rien
	a, err := netip.ParseAddr(h)
	a = a.Unmap()
	if err == nil && (a.IsLoopback() || slices.ContainsFunc(sur, func(p netip.Prefix) bool { return p.Contains(a) })) {
		if x := r.Header.Get("X-Forwarded-For"); x != "" {
			p := strings.Split(x, ",")
			if b, err := netip.ParseAddr(strings.TrimSpace(p[len(p)-1])); err == nil {
				return b.Unmap().String()
			}
		}
	}
	return h
}

// hoteDe : le nom sous lequel on nous a appeles, sans le port.
func hoteDe(r *http.Request) string {
	if h, _, err := net.SplitHostPort(r.Host); err == nil {
		return h
	}
	return r.Host
}

func (c *Central) ouvreLiaison(w http.ResponseWriter, r *http.Request, limite int64) *Liaison {
	ip := adresseIP(r, c.mandataires)
	if !c.portes.Passe(ip) {
		http.Error(w, "trop de connexions", http.StatusTooManyRequests)
		return nil
	}
	// Une page web d'ailleurs n'a rien a faire ici. Le jeu, lui, se presente avec l'adresse du service, mais sans le port.
	nom := hoteDe(r)
	s, err := websocket.Accept(w, r, &websocket.AcceptOptions{CompressionMode: websocket.CompressionDisabled, OriginPatterns: []string{nom}})
	if err != nil {
		return nil
	}
	s.SetReadLimit(limite)
	ctx, f := context.WithCancel(context.Background())
	l := &Liaison{c: s, ip: ip, sort: make(chan []byte, 512), ctx: ctx, ferme: f}
	go l.ecrit()
	return l
}

// Reponses
func (l *Liaison) oui(n int64, m M) {
	if m == nil {
		m = M{}
	}
	m["t"], m["n"] = "r", n
	l.Dit(m)
}

func (l *Liaison) non(n int64, err error) {
	d, ok := err.(Dit)
	if !ok {
		log.Printf("erreur : %v", err)
		d = erreurInterne
	}
	l.Dit(M{"t": "r", "n": n, "non": string(d)})
}
