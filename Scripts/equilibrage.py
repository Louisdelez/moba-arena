"""Equilibrage : tire des equipes variees, puis lit les parties simulees.
equipes N graine -> une ligne par match | bilan prefixe -> tableau par champion"""
import glob, os, random, re, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ICI, "Saved", "Tests")
t = open(os.path.join(ICI, "Source", "MobaArena", "MobaChampionsTable.inl"), encoding="utf-8").read()
ROLE = {0: "C", 1: "T", 2: "M", 3: "K", 4: "A", 5: "S"}
t2 = open(os.path.join(ICI, "Scripts", "champions.py"), encoding="utf-8").read()
from champions_60 import SUITE
NOM = {0: "Kaldor", 1: "Sylve", 2: "Ignara", 3: "Gorn", 4: "Vesper", 5: "Elwen"}
CLASSE = {"mage": "M", "tireur": "T", "assassin": "A", "combattant": "C", "tank": "K", "soutien": "S"}
for i, n, c in re.findall(r'dict\(id=(\d+), nom="([^"]+)".*?classe="(\w+)"', t2, re.S):
    NOM[int(i)] = n; ROLE[int(i)] = CLASSE[c]
for d in SUITE:
    NOM[d["id"]] = d["nom"]; ROLE[d["id"]] = CLASSE[d["classe"]]
if sys.argv[1] == "equipes":
    n, g = int(sys.argv[2]), random.Random(int(sys.argv[3]))
    pool = []
    out = []
    while len(out) < n:
        if len(pool) < 6:
            q = list(range(90)); g.shuffle(q); pool += [x for x in q if x not in pool] if len(pool) else q
        m = pool[:6]; pool = pool[6:]
        best = None
        for _ in range(200):                      # deux equipes aussi melangees que possible
            g.shuffle(m)
            k = sum(len(set(ROLE[x] for x in m[a:a + 3])) for a in (0, 3)) - 2 * sum(sum(ROLE[x] in "S" for x in m[a:a + 3]) > 1 for a in (0, 3))
            if best is None or k > best[0]: best = (k, m[:])
        out.append("+".join(map(str, best[1])))
    print("\n".join(out))
else:
    S = {}; dur = []; vic = [0, 0]; nf = 0
    for d in sorted(glob.glob(os.path.join(T, sys.argv[2] + "*"))):
        try: L = open(os.path.join(d, "game.log"), encoding="utf-8", errors="ignore").read()
        except OSError: continue
        st = re.findall(r"LogMoba: Display: (t=\d+ boss.*)", L); f = re.search(r"FIN : equipe (\w+) gagne a (\d+)", L)
        if not st: print("vide", d); continue
        if not f: nf += 1
        else: dur.append(int(f[2])); vic[f[1] == "rouge"] += 1
        for e, n, lv, k, dd, a, cs in re.findall(r"([BR]):(\S+) N(\d+) (\d+)/(\d+)/(\d+) cs(\d+)", st[-1]):
            r = S.setdefault(n, [0, 0, 0, 0, 0, 0, 0]); r[0] += 1
            r[1] += bool(f) and ((f[1] == "rouge") == (e == "R")); r[2] += int(k); r[3] += int(dd); r[4] += int(a); r[5] += int(cs); r[6] += int(lv)
    print("matchs finis %d, sans fin %d, duree %s, bleu %d rouge %d" % (len(dur), nf, "%d-%d moy %d" % (min(dur), max(dur), sum(dur) / len(dur)) if dur else "", *vic))
    inv = {v: k for k, v in NOM.items()}
    for n, r in sorted(S.items(), key=lambda z: -(z[1][2] + .5 * z[1][4] - z[1][3]) / z[1][0]):
        print("%-9s %s  %d/%d gagnes  K %.1f  D %.1f  A %.1f  cs %.0f  niv %.1f" % (n, ROLE[inv[n]], r[1], r[0], r[2] / r[0], r[3] / r[0], r[4] / r[0], r[5] / r[0], r[6] / r[0]))
