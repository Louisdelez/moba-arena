"""Lit le profil du banc d'essai (MobaBanc.cpp) : un tableau, un cas par colonne, moyenne sur chaque mesure.

Usage : banc.py <dossier> [--tout] [--passes N] [cas ...]      Le premier cas sert de reference.
"""
import csv, glob, os, re, statistics as st, sys
csv.field_size_limit(10**9)
A = [a for a in sys.argv[1:] if not a.startswith('--')]
tout = '--tout' in sys.argv
passes = int(sys.argv[sys.argv.index('--passes') + 1]) if '--passes' in sys.argv else 22
if '--passes' in sys.argv: A.remove(str(passes))
f = max(glob.glob(os.path.join(A[0], '**', 'banc*.csv'), recursive=True), key=os.path.getmtime)
R = [r for r in csv.reader(open(f, encoding='utf-8', errors='replace')) if r]
h = [r for r in R if r[0] == 'EVENTS'][-1]
D = [r for r in R if r[0] != 'EVENTS' and not r[0].startswith('[HasHeader')]
C, ordre, ici = {}, [], None
for r in D:
    for m in re.finditer(r'BANC_([AZ]) ([^;,]+)', r[0]):
        n = m[2].split('##')[0].strip()
        if m[1] == 'A':
            ici = n
            if n not in C: C[n] = []; ordre.append(n)
        else: ici = None
    if ici: C[ici].append(r)
veut = A[1:] or ordre
ordre = [n for n in ordre if n in veut or any(re.fullmatch(v, n) for v in veut)]


def nombre(r, i):
    try: return float(r[i]) if i < len(r) and r[i] else 0.0
    except ValueError: return 0.0


T = {}
for n in ordre:
    L = C[n][3:]          # les durees de la carte graphique arrivent avec quelques images de retard
    T[n] = {c: st.mean(nombre(r, i) for r in L) for i, c in enumerate(h) if c not in ('EVENTS',)} if L else {}
    F = sorted(nombre(r, h.index('FrameTime')) for r in L)
    T[n]['ECART'] = st.pstdev(F) if len(F) > 1 else 0; T[n]['N'] = len(L); T[n]['P99'] = F[int(len(F) * .99)] if F else 0
    T[n]['RENDU'] = sum(v for c, v in T[n].items() if c.startswith('Exclusive/RenderThread/') and 'EventWait' not in c)
    T[n]['JEU'] = sum(v for c, v in T[n].items() if c.startswith('Exclusive/GameThread/') and 'EventWait' not in c)
large = max([len(n) for n in ordre] + [9]) + 2


def ligne(nom, v, p=2): print(f'{nom:<40}' + ''.join(f'{x:>{large}.{p}f}' for x in v))


print(f'{"":<40}' + ''.join(f'{n:>{large}}' for n in ordre))
ligne('images par seconde', [1000 / max(T[n].get('FrameTime', 1), .001) for n in ordre], 1)
ligne('duree de l image', [T[n].get('FrameTime', 0) for n in ordre])
ligne('1 % les plus lentes', [T[n]['P99'] for n in ordre])
ligne('ecart d une image a l autre', [T[n]['ECART'] for n in ordre])
ligne('CARTE GRAPHIQUE', [T[n].get('GPUTime', 0) for n in ordre])
ligne('fil du jeu, travail', [T[n]['JEU'] for n in ordre])
ligne('fil de rendu, travail', [T[n]['RENDU'] for n in ordre])
ligne('fil d envoi', [T[n].get('RHIThreadTime', 0) for n in ordre])
ligne('appels de dessin', [T[n].get('RHI/DrawCalls', 0) for n in ordre], 0)
if any(T[n].get('MobaDelai', 0) for n in ordre): ligne('delai, du calcul a l image finie (ms)', [T[n].get('MobaDelai', 0) for n in ordre])
ligne('memoire video Mo', [T[n].get('GPUMem/LocalUsedMB', 0) for n in ordre], 0)
ligne('images mesurees', [T[n]['N'] for n in ordre], 0)
cles = [c for c in h if c.startswith('GPU/')] + ([c for c in h if c.startswith(('Exclusive/GameThread/', 'Exclusive/RenderThread/', 'Exclusive/RHI')) and 'EventWait' not in c] if tout else [])
for g in ('GPU/', 'Exclusive/GameThread/', 'Exclusive/RenderThread/'):
    L = sorted((c for c in cles if c.startswith(g)), key=lambda c: -max(T[n].get(c, 0) for n in ordre))[:passes]
    if L: print('--- ' + g)
    for c in L: ligne('  ' + c[len(g):][:36], [T[n].get(c, 0) for n in ordre])
