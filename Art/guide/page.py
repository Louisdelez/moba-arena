# -*- coding: utf-8 -*-
"""Monte le guide : contenu.py + images -> E:/Moba Arena/Guide personnages.html (un seul fichier, sans internet)."""
import base64, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import contenu as C

RAC = r"E:\Moba Arena"
IMG = os.path.join(RAC, "Art", "guide", "images")
SOURCES = []


def src(t):
    def un(m):
        u = m.group(1)
        vu = u.startswith("~")
        u = u.lstrip("~")
        if u not in SOURCES:
            SOURCES.append(u)
        return f'<a class="src" href="{u}" target="_blank" rel="noreferrer" title="Source : {re.sub("https?://(www.)?", "", u)[:60]}">{SOURCES.index(u) + 1}{"°" if vu else ""}</a>'
    return re.sub(r"\s*\[\[(.+?)\]\]", un, t)


def img(n, alt):
    with open(os.path.join(IMG, n + ".jpg"), "rb") as f:
        return f'<img src="data:image/jpeg;base64,{base64.b64encode(f.read()).decode()}" alt="{alt}">'


H = []
w = H.append
w('<header class="tete"><p class="sur">Moba Arena</p><h1>Comment les studios créent un personnage</h1>'
  "<p class='chapo'>De l'idée au personnage qui se bat dans le jeu : corps, visage, peau, yeux, cheveux, habits, armures, armes, créatures, animation, effets. Qui fait quoi, avec quel logiciel, et ce qu'on en garde pour ton jeu.</p></header>")

w('<section id="essentiel"><h2>L\'essentiel</h2><div class="faits">')
for a, b in C.ESSENTIEL:
    w(f"<div><b>{a}</b><p>{src(b)}</p></div>")
w("</div></section>")

w('<section id="kaldor"><h2>Un vrai exemple : Kaldor</h2><p>Voici ces étapes appliquées à ton premier champion.</p><div class="etapes">')
for n, a, b in C.ETAPES:
    w(f"<figure>{img(n, a)}<figcaption><b>{a}</b>{b}</figcaption></figure>")
w(f'</div><figure class="large">{img("fini", "Kaldor de dos, de face et en garde")}<figcaption><b>5. Terminé, photographié dans Unreal</b>Le même modèle que dans le jeu, de dos, de face et en garde.</figcaption></figure>'
  f'<figure class="large">{img("jeu", "Kaldor dans une partie")}<figcaption><b>6. Dans le jeu</b>Jugé avec la vraie lumière de la carte, pas sur un fond gris.</figcaption></figure>'
  f'<figure class="large">{img("splash", "Illustration de Kaldor")}<figcaption><b>7. Son illustration</b>Peinte par-dessus la photo du modèle, pour l\'écran de choix.</figcaption></figure></section>')

w('<section id="chaine"><h2>La chaîne complète, dans l\'ordre</h2><ol class="chaine">')
for a, qui, quoi, avec, s in C.CHAINE:
    w(f'<li><div><h3>{a}</h3><p>{src(quoi + " " + s)}</p></div><dl><dt>Qui</dt><dd>{qui}</dd><dt>Avec</dt><dd>{avec}</dd></dl></li>')
w("</ol></section>")

for id_, t, ph, et, avec, piege, nous in C.PARTIES:
    w(f'<section id="{id_}" class="partie"><h2>{t}</h2><p class="phrase">{ph}</p><div class="corps"><div><h3>Comment font les studios</h3><ul class="pas">')
    for e in et:
        w(f"<li>{src(e)}</li>")
    w(f'</ul></div><aside><h4>Avec quoi</h4><p>{avec}</p><h4>Le piège</h4><p>{piege}</p><h4 class="nous">Dans ton jeu</h4><p>{nous}</p></aside></div></section>')

w('<section id="chiffres"><h2>Les chiffres, jeu par jeu</h2><p>Un triangle est la plus petite facette d\'un modèle 3D. Plus il y en a, plus c\'est fin, et plus c\'est lourd.</p><div class="tab"><table><thead><tr><th>Jeu</th><th>Taille du modèle</th><th>Temps</th></tr></thead><tbody>')
for a, b, c, s in C.CHIFFRES:
    w(f"<tr><td>{a}</td><td>{src(b + ' ' + s)}</td><td>{c}</td></tr>")
w("</tbody></table></div><p>Kaldor est bien plus lourd qu'un champion de League of Legends. Ça permet de vrais plis et de vraies touffes de fourrure, et ton jeu n'a que six champions à afficher. Un modèle léger aide le jeu à tourner sur des ordinateurs modestes : si un jour tu publies le tien, il faudra des versions allégées.</p></section>")

w('<section id="outils"><h2>Les logiciels gratuits et libres</h2><p>Aucun achat n\'est nécessaire. « Libre » veut dire gratuit, avec un code ouvert à tous. « Encore jeune » veut dire que le logiciel a quelques mois : il peut avoir des défauts.</p>')
for cat, l in C.LIBRES:
    w(f'<h3>{cat}</h3><div class="tab"><table class="out"><thead><tr><th>Logiciel</th><th>Sert à</th><th>Remplace</th><th>Licence</th></tr></thead><tbody>')
    for n, u, r, p, url in l:
        w(f'<tr><td><a href="{url}" target="_blank" rel="noreferrer">{n}</a></td><td>{u}</td><td>{r}</td><td><span class=g>{p}</span></td></tr>')
    w("</tbody></table></div>")
w(f'<p>Les grands studios utilisent surtout des logiciels payants : {C.PAYANTS}. On n\'en a pas besoin ici.</p>')
w('<p>Les outils en « Craft » viennent tous de la suite <a href="https://getartcraft.com" target="_blank" rel="noreferrer">ArtCraft</a>. Attention : beaucoup de faux sites portent son nom. Les vraies pages sont getartcraft.com et github.com/storytold.</p></section>')

w('''<section id="choix"><h2>Ce qu'on utilise pour ton jeu</h2><div class="corps"><div><ul class="pas">
<li><b>Blender</b> pour les corps, les habits, les armes et la fourrure.</li>
<li><b>Mes propres outils</b>, écrits pour ce projet : ils taillent les visages, posent les tissus, peignent la lumière et les traits.</li>
<li><b>TextureCraft</b> pour la dernière couche : coups de pinceau, métal usé sur les bords, crasse dans les creux.</li>
<li><b>Unreal Engine</b> pour le squelette, les animations, les effets et la lumière.</li></ul>
<p>Tout est gratuit.</p></div>
<aside><h4>Pas de 3D par IA</h4><p>Tu veux des créations faites de A à Z. En plus, les licences posent problème : une est interdite dans l'Union européenne, une autre demande une carte graphique plus grosse que la tienne.</p></aside></div></section>''')

w('<section id="champions"><h2>Les six champions, tous différents</h2><p>Seul Kaldor est fait. Les cinq autres sont des idées, à changer si elles ne te plaisent pas.</p><div class="six">')
for n, corps, ou, qui, c in C.CHAMPIONS:
    w(f'<article style="--c:{c}"><h3>{n}</h3><p class="qui">{corps}</p><p class="ou">{ou}</p><p>{qui}</p></article>')
w("</div></section>")

w('''<section id="limites"><h2>Ce que personne ne publie</h2><ul class="pas">
<li>Le nombre de triangles des agents de Valorant et leurs logiciels exacts.</li>
<li>Le temps précis par étape. Les studios donnent des grandes phases, pas des semaines par tâche.</li>
<li>Le nombre d'os par personnage.</li>
<li>Beaucoup de chiffres datent de 2014 à 2020. Les jeux actuels peuvent être plus lourds.</li></ul></section>''')
w('<section id="sources"><h2>Sources</h2><p>Le signe ° veut dire : lu seulement dans un résultat de recherche, sans ouvrir la page. Les encadrés « Le piège » et « Dans ton jeu » sont mon avis.</p><ol class="lsrc">')
for u in SOURCES:
    w(f'<li><a href="{u}" target="_blank" rel="noreferrer">{re.sub("https?://(www.)?", "", u)}</a></li>')
w("</ol></section>")

NAV = [("essentiel", "L'essentiel"), ("kaldor", "Exemple : Kaldor"), ("chaine", "La chaîne complète")] + [(p[0], p[1]) for p in C.PARTIES] + \
      [("chiffres", "Les chiffres"), ("outils", "Logiciels gratuits"), ("choix", "Pour ton jeu"), ("champions", "Les six champions"), ("limites", "Ce qu'on ne sait pas"), ("sources", "Sources")]
CSS = '''
:root{--fond:#14171f;--carte:#1c212c;--trait:#2f3645;--txt:#d9dce4;--doux:#9ca4b5;--or:#d8a953;--petrole:#4fb3a6;--braise:#ec7f3e}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:24px}
body{margin:0;background:var(--fond);color:var(--txt);font:17px/1.6 "Segoe UI",system-ui,sans-serif;display:grid;grid-template-columns:250px minmax(0,1fr)}
nav{position:sticky;top:0;height:100vh;overflow:auto;padding:32px 12px 32px 24px;border-right:1px solid var(--trait);font-size:14.5px}
nav a{display:block;color:var(--doux);text-decoration:none;padding:5px 10px;border-radius:5px}nav a:hover,nav a:focus-visible{color:#fff;background:var(--carte)}
main{max-width:1040px;padding:56px 48px 120px;width:100%}
h1,h2,h3{font-family:"Palatino Linotype",Palatino,Georgia,serif;line-height:1.18;text-wrap:balance;color:#f3efe6}
h1{font-size:46px;margin:6px 0 16px}h2{font-size:31px;margin:0 0 8px}h3{font-size:19.5px;margin:0 0 6px}
.sur{color:var(--or);margin:0;font-weight:600}.chapo{font-size:20px;max-width:64ch;color:var(--txt)}
.somm{display:none}section{padding-top:64px}section>p{max-width:68ch}.phrase{color:var(--or);margin:0 0 18px;font-size:18px}
.faits{display:grid;grid-template-columns:1fr 1fr;gap:4px 40px}.faits b{font:600 23px "Palatino Linotype",Palatino,serif;color:var(--or)}.faits p{margin:2px 0 18px}
.etapes{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}figure{margin:0}img{width:100%;display:block;border-radius:6px;background:#2b2f38}
.etapes img{aspect-ratio:4/5;object-fit:cover}figcaption{font-size:14.5px;color:var(--doux);padding-top:8px;line-height:1.45}figcaption b{display:block;color:var(--txt)}.large{margin-top:24px}
.chaine{list-style:none;counter-reset:n;padding:0;margin:20px 0 0}.chaine li{counter-increment:n;display:grid;grid-template-columns:44px minmax(0,1fr) 270px;gap:0 18px;padding:16px 0;border-top:1px solid var(--trait)}
.chaine li::before{content:counter(n);font:600 24px "Palatino Linotype",serif;color:var(--or)}.chaine p{margin:0}
dl{display:grid;grid-template-columns:44px 1fr;gap:2px 10px;margin:0;font-size:14.5px;align-content:start}dt{color:var(--doux)}dd{margin:0}
.corps{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:36px}.pas{margin:6px 0;padding-left:20px}.pas li{margin-bottom:11px}.pas li::marker{color:var(--or)}
aside{background:var(--carte);border-radius:8px;padding:18px 20px;font-size:15.5px;align-self:start}aside h4{margin:0;color:var(--doux);font-size:14.5px;font-weight:600}aside p{margin:2px 0 14px}aside p:last-child{margin:2px 0 0}aside .nous{color:var(--petrole)}
.src{font-size:11.5px;vertical-align:super;line-height:0;color:var(--petrole);text-decoration:none;padding:0 2px;margin-left:2px}.src:hover{text-decoration:underline}
.tab{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:15.5px;margin:6px 0 22px}td,th{text-align:left;padding:9px 16px 9px 0;border-top:1px solid var(--trait);vertical-align:top}th{color:var(--doux);font-weight:600;border:0}
.out td:first-child{width:20%}.out td:nth-child(3){width:24%;color:var(--doux)}.out td:last-child{width:22%}td a{color:#f3efe6}.g{color:var(--petrole);font-weight:600}#outils h3{margin-top:24px}
.six{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:18px}.six article{background:linear-gradient(180deg,color-mix(in srgb,var(--c) 24%,var(--carte)),var(--carte) 62%);border-radius:8px;padding:18px 20px}.six h3{font-size:25px}.six p{margin:0 0 6px;font-size:15.5px}.qui{color:#fff;font-weight:600}.ou{color:var(--doux)}
.lsrc{font-size:13.5px;columns:2;column-gap:36px;padding-left:28px}.lsrc li{break-inside:avoid;margin-bottom:5px}.lsrc a{color:var(--doux);overflow-wrap:anywhere}
a:focus-visible{outline:2px solid var(--or);outline-offset:2px}
@media(max-width:1000px){body{display:block}nav{display:none}.somm{display:block;background:var(--carte);border-radius:8px;padding:12px 16px}.somm summary{cursor:pointer;color:var(--or);font-weight:600}.somm a{display:block;color:var(--txt);text-decoration:none;padding:5px 0}section{padding-top:48px}main{padding:28px 20px 80px}.corps,.faits,.chaine li{grid-template-columns:1fr}.chaine li{gap:6px}.etapes,.six{grid-template-columns:1fr 1fr}h1{font-size:34px}.lsrc{columns:1}}
@media(max-width:560px){.six{grid-template-columns:1fr}h2{font-size:26px}body{font-size:16px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}'''
html = ('<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Comment les studios créent un personnage</title><style>'
        + CSS + "</style></head><body><nav aria-label='Sommaire'>" + "".join(f'<a href="#{a}">{b}</a>' for a, b in NAV) + "</nav><main>" + "\n".join(H).replace("</header>", "</header><details class='somm'><summary>Sommaire</summary>" + "".join(f'<a href="#{a}">{b}</a>' for a, b in NAV) + "</details>", 1) + "</main></body></html>")
with open(os.path.join(RAC, "Guide personnages.html"), "w", encoding="utf-8", newline="\n") as f:
    f.write(html)
assert "[[" not in html
print(len(html) // 1024, "ko", len(SOURCES), "sources", len(C.PARTIES), "parties", sum(len(l) for _, l in C.LIBRES), "outils")
