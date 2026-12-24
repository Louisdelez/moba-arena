package main

import (
	"context"
	"fmt"
	"math/rand/v2"
	"os"
	"slices"
	"strconv"
	"strings"
	"testing"
	"time"

	"github.com/coder/websocket"
)

// Des figurants pour regarder les ecrans du jeu : un compte bien rempli (essai_a), ses amis, et des joueurs qui cherchent une partie avec lui.
// Ne sert qu'a Scripts\essai_ecrans.ps1, contre le service d'essai de cette machine.
//
//	FIGURANTS=ws://127.0.0.1:7791   FIGURANTS_BASE=...\donnees   MOBA_ESSAI_MDP=...
//	FIGURANTS_ROLE=amis | invite | groupe | bois_draft:5 ...   FIGURANTS_DUREE=60   FIGURANTS_CALME=1.5 (secondes avant de verrouiller)
func TestFigurants(t *testing.T) {
	url := os.Getenv("FIGURANTS")
	if url == "" {
		t.Skip("seulement pour regarder les ecrans")
	}
	if !strings.HasPrefix(url, "ws://127.0.0.1:") {
		t.Fatal("les figurants ne jouent que sur cette machine")
	}
	ctx := context.Background()
	outils, err := cherchePostgres("")
	if err != nil {
		t.Fatal(err)
	}
	l, err := ouvreLocale(ctx, outils, os.Getenv("FIGURANTS_BASE"), 0)
	if err != nil {
		t.Fatal(err)
	}
	b, err := ouvreBase(ctx, l.Url)
	if err != nil {
		t.Fatal(err)
	}
	defer b.Close()
	ids := garnit(t, b)
	fmt.Println("FIGURANTS prets")
	duree, _ := strconv.Atoi(os.Getenv("FIGURANTS_DUREE"))
	if duree <= 0 {
		return
	}
	calme, _ := strconv.ParseFloat(os.Getenv("FIGURANTS_CALME"), 64)
	co := nouveauxComptes(b)
	m := &monde{t: t, url: url}
	entre := func(i int) *robot {
		r := m.relie("/jeu")
		j, err := co.OuvreSession(ctx, ids[i])
		if err != nil {
			t.Fatal(err)
		}
		r.nom, r.id = pseudosEssai[i], ids[i]
		r.doit(M{"t": "reprend", "jeton": j, "version": "essai"})
		r.attend("bienvenue", nil)
		return r
	}
	role, combien := os.Getenv("FIGURANTS_ROLE"), 0
	if a, n, ok := strings.Cut(role, ":"); ok {
		role = a
		combien, _ = strconv.Atoi(n)
	}
	var tous []*robot
	joue := func(r *robot) {
		vu := map[string]bool{}
		r.mu.Lock()
		r.quand = func(x map[string]any) {
			switch x["t"] {
			case "invitation":
				g, _ := x["groupe"].(float64)
				if g == 0 {
					return // chez quelqu'un : un figurant n'a pas de jeu pour y aller
				}
				go func() { time.Sleep(time.Second); r.dit(M{"t": "groupe_repond", "id": int64(g), "oui": true}) }()
			case "trouvee":
				if x["moi"] != true && !vu[fmt.Sprint("appel", x["appel"])] {
					vu[fmt.Sprint("appel", x["appel"])] = true
					go func() {
						time.Sleep(time.Duration(rand.IntN(2500)) * time.Millisecond)
						r.dit(M{"t": "repond_partie", "oui": true})
					}()
				}
			case "choix":
				s := monSiege(x)
				if s == nil {
					return
				}
				cle := fmt.Sprint(x["partie"], x["phase"], x["tour"])
				if vu[cle] {
					return
				}
				vu[cle] = true
				h := (int(x["moi"].(float64))*11 + 5) % 90
				go func() {
					att := time.Duration((0.6 + rand.Float64()) * calme * float64(time.Second))
					switch x["phase"] {
					case "declare":
						r.dit(M{"t": "choix_vise", "hero": h})
					case "ban":
						r.dit(M{"t": "choix_ban", "hero": (h + 45) % 90, "oui": false})
						time.Sleep(att)
						r.dit(M{"t": "choix_ban", "hero": (h + 45) % 90, "oui": true})
					case "choix", "tour":
						if x["phase"] == "tour" && !slices.ContainsFunc(x["tour"].([]any), func(k any) bool { return k == x["moi"] }) {
							return
						}
						r.dit(M{"t": "choix_vise", "hero": h})
						time.Sleep(att)
						for k := range 5 { // deja pris ou banni : le suivant
							if _, non := r.demande(M{"t": "choix_verrou", "hero": (h + k) % 90}); non == "" {
								break
							}
						}
						r.dit(M{"t": "choix_dit", "texte": []string{"Bonjour à toute l’équipe", "Je prends la jungle", "On joue groupé ?", "Bonne chance"}[rand.IntN(4)]})
					}
				}()
			}
		}
		r.mu.Unlock()
	}
	switch role {
	case "", "amis", "invite", "serveur", "groupe":
		for i := range 9 {
			r := entre(i)
			tous = append(tous, r)
			joue(r)
		}
		tous[7].dit(M{"t": "absent", "oui": true})
		tous[3].dit(M{"t": "groupe_ouvre", "file": "val_draft"})
		tous[4].dit(M{"t": "groupe_ouvre", "file": "bois_classee", "hote": true}) // elle heberge : sa partie est dans la liste
		tous[4].dit(M{"t": "cherche"})
		if role != "amis" && role != "" { // des qu'essai_a arrive : une invitation, ou un groupe a rejoindre
			for range duree * 2 {
				time.Sleep(500 * time.Millisecond)
				tous[0].mu.Lock()
				la := slices.ContainsFunc(tous[0].recus, func(x map[string]any) bool {
					a, ok := x["ami"].(map[string]any)
					return ok && x["t"] == "ami" && a["pseudo"] == "essai_a" && a["etat"] != "hors"
				})
				tous[0].mu.Unlock()
				if la {
					if role == "invite" {
						tous[0].dit(M{"t": "groupe_ouvre", "file": "val_classee"})
						tous[0].dit(M{"t": "groupe_invite", "id": idEssai})
					}
					if role == "serveur" { // des parties ouvertes, dont le serveur ne sert qu'a la photo : une privee, une publique
						for i, x := range []M{{"nom": "La veillée de Brume", "carte": "Val", "joueurs": 1, "privee": true}, {"nom": "Les copains du soir", "carte": "BoisTordu", "joueurs": 3, "places": 6}} {
							s := (&monde{t: t, url: url}).relie("/serveur")
							x["t"], x["jeton"], x["etat"] = "ouvre", tous[i*5].doit(M{"t": "heberge"})["jeton"], "salon"
							if x["places"] == nil {
								x["places"] = 10
							}
							s.dit(x)
							s.attend("admis", nil)
						}
						tous[0].dit(M{"t": "serveur_invite", "id": idEssai})
					}
					tous[1].dit(M{"t": "dit", "id": idEssai, "texte": "Tu viens jouer ? Il nous manque quelqu’un"})
					break
				}
			}
		}
	default:
		for i := range combien {
			r := entre(i)
			tous = append(tous, r)
			joue(r)
			r.dit(M{"t": "groupe_ouvre", "file": role})
			r.dit(M{"t": "cherche"})
		}
	}
	time.Sleep(time.Duration(duree) * time.Second)
	for _, r := range tous {
		r.ws.Close(websocket.StatusNormalClosure, "")
	}
}

var idEssai int64
var pseudosEssai = []string{"Brume", "Vaelle", "Korrigan", "Sylve du Nord", "Tarn", "Ombeline", "Rouille", "Nacre", "Aldéric", "Mirabelle", "Cendre", "Hibou Grand-Duc", "Osric", "Lueur", "Maëlstrom", "Pie Voleuse", "Garance", "Fjord", "Quartz", "Belladone", "Ronce", "Écume", "Zéphyr", "Tourbe", "Ivraie", "Silex", "Églantine", "Bruyère", "Corbac", "Onyx"}

// garnit remplit la base d'essai : trente comptes, des amis, des rangs, des maitrises et des parties. Se rejoue sans rien doubler.
func garnit(t *testing.T, b *Base) []int64 {
	t.Helper()
	ctx := context.Background()
	fait := func(q string, a ...any) {
		t.Helper()
		if _, err := b.Exec(ctx, q, a...); err != nil {
			t.Fatal(err)
		}
	}
	alea := rand.New(rand.NewPCG(7, 11))
	mdp := hache(os.Getenv("MOBA_ESSAI_MDP"))
	compte := func(ident, pseudo string) int64 {
		var id int64
		if err := b.QueryRow(ctx, "insert into comptes (identifiant, pseudo, pseudo_cle, mot_de_passe, secours, vu) values ($1, $2, $3, $4, '', now() - $5 * interval '1 hour') on conflict (identifiant) do update set pseudo = excluded.pseudo returning id", ident, pseudo, clePseudo(pseudo), mdp, alea.IntN(200)).Scan(&id); err != nil {
			t.Fatal(err)
		}
		fait("insert into profils (compte) values ($1) on conflict do nothing", id)
		return id
	}
	idEssai = compte("essai_a", "essai_a")
	saison := b.saison(ctx)
	ids := make([]int64, len(pseudosEssai))
	statuts := []string{"Toujours partant", "", "En vacances jusqu’à lundi", "", "Plus que deux victoires", "", "Je joue soutien", "", "", ""}
	range_ := func(id int64, e string, palier, div, lp, place int) {
		v := 12 + alea.IntN(60)
		fait(`insert into classements (compte, echelle, saison, mmr, parties, palier, division, lp, placements, victoires, defaites, sommet) values ($1, $2, $3, 1200, $4, $5, $6, $7, $8, $9, $10, $5)
			on conflict (compte, echelle, saison) do update set palier = excluded.palier, division = excluded.division, lp = excluded.lp, placements = excluded.placements, victoires = excluded.victoires, defaites = excluded.defaites`,
			id, e, saison, v*2, palier, div, lp, place, v, 10+alea.IntN(40))
	}
	for i, p := range pseudosEssai {
		ids[i] = compte(fmt.Sprintf("figurant_%02d", i), p)
		fait("update profils set niveau = $2, icone = $3, statut = $4, xp = 40, honneur = $5, victoires = $6, defaites = $7, bloque_jusqua = null, lente_parties = 0, lente_minutes = 0 where compte = $1", ids[i], 4+alea.IntN(140), 1+alea.IntN(60), statuts[i%10], 2+alea.IntN(4), 40+alea.IntN(200), 40+alea.IntN(200))
		palier := 9 - i*10/len(pseudosEssai)
		div := 1 + alea.IntN(4)
		if palier > 6 {
			div = 1
		}
		range_(ids[i], "5v5", palier, div, alea.IntN(100)+max(0, palier-6)*180, 0)
		if i%2 == 0 {
			d3 := 1 + alea.IntN(4)
			if palier > 7 {
				d3 = 1
			}
			range_(ids[i], "3v3", max(0, palier-1), d3, alea.IntN(100), 0)
		}
	}
	fait("update profils set niveau = 31, xp = 1180, essence = 2360, icone = 14, statut = '', victoires = 128, defaites = 97, honneur = 4, honneur_points = 90, honneur_dettes = 0, votes = 2, bloque_jusqua = null, lente_parties = 0, lente_minutes = 0, abandons = 0, esquives = 0 where compte = $1", idEssai)
	range_(idEssai, "5v5", 4, 2, 64, 0)
	range_(idEssai, "3v3", -1, 4, 0, 3)
	// Amis : trois dossiers, une demande recue, une envoyee
	fait("delete from amis where compte = $1 or ami = $1", idEssai)
	fait("delete from demandes where de = $1 or vers = $1", idEssai)
	fait("insert into dossiers (compte, nom, rang) values ($1, 'Duo', 1), ($1, 'Vieux copains', 2) on conflict do nothing", idEssai)
	for i, a := range ids[:18] {
		d := []string{"Duo", "Duo", "Vieux copains", "", "", "", "", "Vieux copains"}[i%8]
		fait("insert into amis (compte, ami, dossier, note) values ($1, $2, $3, $4), ($2, $1, '', '')", idEssai, a, d, map[int]string{1: "Joue surtout le soir"}[i])
	}
	fait("insert into demandes (de, vers) values ($1, $2), ($3, $1), ($4, $1)", idEssai, ids[20], ids[21], ids[22])
	fait("delete from messages where de = $1 or vers = $1", idEssai)
	for i, x := range []string{"Salut, belle partie hier !", "Merci, la fin était tendue", "On remet ça ce soir ?", "Oui, vers 20 h. J’amène Korrigan"} {
		de, vers := ids[0], idEssai
		if i%2 == 1 {
			de, vers = vers, de
		}
		fait("insert into messages (de, vers, texte, quand, lu) values ($1, $2, $3, now() - $4 * interval '7 minutes', $5)", de, vers, x, 40-i*3, i < 2)
	}
	// Maitrises et parties : pour lui et pour son premier ami
	files := []string{"val_classee", "bois_rapide", "val_draft", "pont", "ile", "cratere_rapide", "bois_classee", "lice"}
	fait("delete from parties where id < 0")
	for q, qui := range []int64{idEssai, ids[0]} {
		for k := range 16 {
			n := max(1, 12-k)
			de := seuilMaitrise(n)
			pts := int64(float64(de) + float64(seuilMaitrise(n+1)-de)*(0.2+0.6*alea.Float64()))
			fait("insert into maitrises (compte, hero, points, niveau, marques, saison, meilleure, jouees, gagnees) values ($1, $2, $3, $4, $5, $6, $7, $8, $9) on conflict (compte, hero) do update set points = excluded.points, niveau = excluded.niveau, marques = excluded.marques, meilleure = excluded.meilleure",
				qui, (k*17+q*5+3)%90, pts, n, alea.IntN(2), saison, []string{"S+", "S", "A+", "A-", "B", "C+"}[min(5, k/2)], 40-k*2, 22-k)
		}
		for k := range 26 {
			f := files[k%len(files)]
			id := -int64(1 + k + q*100)
			carte, lp, place, fin := "Val", 0, 0, 0
			gagne := alea.IntN(9) > 3
			if strings.HasSuffix(f, "classee") {
				lp = 19 + alea.IntN(8)
				if !gagne {
					lp = -lp + 3
				}
			}
			if f == "ile" || f == "lice" {
				place = 1 + alea.IntN(8)
				gagne = place <= 4
			}
			fin = k*k*3 + 1 + k
			fait("insert into parties (id, file, carte, saison, etat, fin, duree) values ($1, $2, $3, $4, 'finie', now() - $5 * interval '1 hour', $6)", id, f, carte, saison, fin, 900+alea.IntN(1500))
			ob := []int{}
			for range 3 + alea.IntN(4) {
				ob = append(ob, 1+alea.IntN(150))
			}
			fait("insert into partie_joueurs (partie, compte, siege, equipe, hero, k, d, a, cs, gold, niveau, objets, place, gagne, abandon, note, lp) values ($1, $2, 0, 0, $3, $4, $5, $6, 120, 9000, $7, $8, $9, $10, $11, $12, $13)",
				id, qui, (k*k*7+3+q)%90, alea.IntN(16), alea.IntN(10), alea.IntN(20), 9+alea.IntN(10), ob, place, gagne && k != 11, k == 11, []string{"S-", "A", "B+", "C", "A-", "S+", "B"}[alea.IntN(7)], lp)
		}
	}
	return ids
}
