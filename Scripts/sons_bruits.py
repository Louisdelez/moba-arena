"""Fabrique les bruitages et les ambiances de sons_liste.py, sur cette machine. Reprend ou il s'etait arrete.

    D:\\Programmes\\audio-outils\\venv-bruitages\\Scripts\\python.exe -u Scripts\\sons_bruits.py            tout ce qui manque
    ... sons_bruits.py C6_ U_                                       seulement les noms qui commencent ainsi
    ... sons_bruits.py --refait C6_3                                recommence (avec d'autres graines)
    ... sons_bruits.py --mieux 0.18                                 deux series de plus pour les sons notes en dessous ; le meilleur de tout reste
    ... sons_bruits.py --finit                                      refait seulement la decoupe et le niveau, sans la carte

Les prises brutes restent dans BRUT (hors du projet) ; les sons finis vont dans Saved\\Sons, d'ou le jeu les importe.
Un son a variantes sort d'une seule prise : le meme bruit plusieurs fois, separe par du silence, puis decoupe.
"""
import json
import os
import sys
import time

import numpy as np
import soundfile as sf
from scipy.signal import butter, lfilter, sosfiltfilt

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from sons_liste import AMBIANCES, tout

HZ = 48000
BRUT = r"D:\Programmes\audio-outils\brut"
FINI = os.path.join(os.path.dirname(ICI), "Saved", "Sons")
NOTES = os.path.join(BRUT, "notes.json")
# Au plus tard ou le plus fort doit s'entendre, en secondes : un coup qui monte trop lentement arriverait apres son image.
PIC = {"I": 0.10, "T": 0.10, "F": 0.14, "L": 0.28, "B": 0.35, "U": 0.30}
FOIS = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven"}


# --- mesures ---------------------------------------------------------------------------------------------------------
def pese(a):
    """Filtre K (UIT BS.1770) a 48 kHz : on mesure ce que l'oreille entend, pas ce que le haut-parleur recoit."""
    a = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], a)
    return lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], a)


def force(a, fen=0.1):
    """Le plus fort dixieme de seconde, en dB ponderes."""
    p = pese(a) ** 2
    n = max(1, int(fen * HZ))
    if len(p) <= n:
        return 10 * np.log10(p.mean() * len(p) / n + 1e-12)
    c = np.cumsum(np.concatenate([[0.0], p]))
    return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-12)


def enveloppe(a, pas=0.005):
    n = int(pas * HZ)
    m = len(a) // n
    return 20 * np.log10(np.sqrt((a[:m * n].reshape(m, n) ** 2).mean(1)) + 1e-7)


# --- decoupe ---------------------------------------------------------------------------------------------------------
def morceaux(a, duree):
    """Debuts et fins des coups separes par du silence."""
    e = enveloppe(a)
    haut = e.max()
    on = e > max(haut - 36, -62)
    r, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            vide = 0
            while j < len(on) and vide < 24:      # 120 ms de silence : le coup est fini
                vide = 0 if on[j] else vide + 1
                j += 1
            r.append((i, j - vide))
            i = j
        i += 1
    r = [(x * 240, y * 240) for x, y in r if (y - x) >= 5 and e[x:y].max() > haut - 16]
    if len(r) == 1 and (r[0][1] - r[0][0]) / HZ > duree * 2.2:      # tout se touche : on coupe aux attaques les plus nettes
        m = np.convolve(np.maximum(np.diff(e, prepend=e[0]), 0), np.ones(4), "same")
        p = []
        for k in np.argsort(-m):
            if all(abs(k - q) * 0.005 > duree * 0.9 for q in p):
                p.append(k)
            if len(p) >= 6:
                break
        r = [(max(0, k - 3) * 240, min(len(a), int(k * 240 + duree * HZ))) for k in sorted(p)]
    return r


def habille(a, duree, but=-15.0, pic=None):
    """Attaque collee au debut, queue qui s'eteint, niveau commun. pic : le plus fort arrive au plus tard a ce moment, en secondes."""
    a = sosfiltfilt(butter(2, 38, "high", fs=HZ, output="sos"), np.asarray(a, dtype=np.float64))
    bas = sosfiltfilt(butter(2, 110, "low", fs=HZ, output="sos"), a)
    if (bas ** 2).sum() > 0.6 * (a ** 2).sum():      # presque que du grave : de petites enceintes n'en rendraient rien
        a = a - 0.65 * bas
    e = enveloppe(a)
    d = int(np.argmax(e > max(e.max() - 30, -60))) * 240
    monte = False
    if pic is not None:      # un sort qui enfle trop longtemps arriverait apres son image : on saute le debut
        fort = int(np.argmax(e > e.max() - 3)) * 240
        monte = fort - d > pic * HZ
        d = max(d, fort - int(pic * HZ))
    a = a[max(0, d - 96):][:int(duree * HZ)]
    if monte:
        m = int(min(0.12, pic * 0.6) * HZ)
        a[:m] *= np.linspace(0, 1, m) ** 1.5
    e = enveloppe(a)
    f = np.nonzero(e > e.max() - 48)[0]
    if len(f):
        a = a[:min(len(a), (int(f[-1]) + 6) * 240)]
    a = a.copy()
    n = min(96, len(a))
    a[:n] *= np.linspace(0, 1, n)
    q = int(min(len(a) * 0.45, 0.9 * HZ))
    a[-q:] *= np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5
    g = 10 ** ((but - force(a)) / 20)
    c = np.abs(a).max() * g
    a = a * g
    if c > 0.89:      # les pointes s'arrondissent, le corps garde son niveau
        a = np.where(np.abs(a) < 0.6, a, np.sign(a) * (0.6 + 0.29 * np.tanh((np.abs(a) - 0.6) / 0.29)))
    return a.astype(np.float32)


def boucle(a, fondu=3.0, but=-24.0):
    """Une ambiance qui tourne sans couture : la fin se fond dans le debut."""
    a = sosfiltfilt(butter(2, 45, "high", fs=HZ, output="sos"), np.asarray(a, dtype=np.float64))
    e = enveloppe(a, 0.1)
    bon = np.nonzero(e > np.median(e) - 14)[0]
    a = a[int(bon[0] * 0.1 * HZ):int((bon[-1] + 1) * 0.1 * HZ)]
    n = int(fondu * HZ)
    t = np.linspace(0, np.pi / 2, n)
    b = a[n:].copy()
    b[-n:] = b[-n:] * np.cos(t) + a[:n] * np.sin(t)
    k = pese(b) ** 2
    b *= 10 ** ((but - 10 * np.log10(k.mean() + 1e-12)) / 20)
    return np.tanh(b / 0.9) * 0.9


# --- fabrication -----------------------------------------------------------------------------------------------------
def prises(nom, duree, n, texte, essai=0):
    """[(phrase, secondes, graine)] a demander au modele."""
    g = sum(ord(c) * (i + 7) for i, c in enumerate(nom)) % 100000 + 1000 * essai
    if n == 1:
        return [(texte, duree, g + 1), (texte, duree, g + 2)]
    k = min(7, n + 2)
    s = min(28.0, round((duree + 1.0) * k, 1))
    return [("%s, %s separate times one after the other, separated by silence" % (texte, FOIS[k]), s, g + 1)]


def finit(nom, duree, n, texte, oreille, notes, but=-15.0):
    """Des prises brutes aux fichiers du jeu. Rend la note du moins bon des sons gardes."""
    C = []
    fam = nom.split("_")[0]
    pic = (0.4 if duree < 3 else 0.9) if nom[0] == "C" else 0.25 if fam == "K" and nom.endswith("_a") else PIC.get(fam) if duree < 2.3 else None
    for f in sorted(x for x in os.listdir(BRUT) if x.startswith(nom + "~") and x.endswith(".flac")):
        a, _ = sf.read(os.path.join(BRUT, f), dtype="float32")
        if np.abs(a).max() < 0.004:
            continue
        if n == 1:
            C.append(habille(a, duree, but, pic))
        else:
            C += [habille(a[max(0, x - 240):y + 4800], duree, but, pic) for x, y in morceaux(a, duree)]
    C = [c for c in C if len(c) > 0.03 * HZ]
    if len(C) < n:
        return -1.0
    if oreille:
        s = np.array(oreille.note(C, [texte] * len(C)))
        if n == 1:      # presque vide : a refaire, meme bien note
            s = s - 0.15 * np.array([len(c) < 0.22 * duree * HZ for c in C])
        o = np.argsort(-s)[:n]
        notes[nom] = [round(float(s[i]), 3) for i in o]
    else:
        o = range(n)
    for i, k in enumerate(o):
        sf.write(os.path.join(FINI, "%s_v%d.wav" % (nom, i + 1) if n > 1 else nom + ".wav"), C[k], HZ, subtype="PCM_16")
    return min(notes.get(nom, [1.0]))


def main():
    arg = sys.argv[1:]
    mieux = float(arg.pop(arg.index("--mieux") + 1)) if "--mieux" in arg else 0.0
    arg = [x for x in arg if not x.startswith("--")]
    refait, seul = "--refait" in sys.argv, "--finit" in sys.argv
    os.makedirs(BRUT, exist_ok=True)
    os.makedirs(FINI, exist_ok=True)
    notes = json.load(open(NOTES)) if os.path.exists(NOTES) else {}
    L = {k: v for k, v in tout().items() if not arg or any(k.startswith(a) for a in arg)}
    A = {k: v for k, v in AMBIANCES.items() if not arg or any(k.startswith(a) for a in arg)}
    fini = set(x[:-4].split("_v")[0] for x in os.listdir(FINI) if x.endswith(".wav"))      # une prise sans son fini : arrete en route, on recommence
    fait = set(x.split("~")[0] for x in os.listdir(BRUT) if x.endswith(".flac")) & fini
    if refait:
        for x in os.listdir(BRUT):
            if x.split("~")[0] in L or x.split("~")[0] in A:
                os.remove(os.path.join(BRUT, x))
        fait -= set(L) | set(A)
    from sons_oreille import Oreille
    if seul:
        o = Oreille("cpu")
        for k, (d, n, t) in L.items():
            if k in fait:
                finit(k, d, n, t, o, notes)
        json.dump(notes, open(NOTES, "w"), indent=0)
        return
    from sons_moteur import Moteur
    T, rang = {}, {}
    for k, (d, n, t) in L.items():
        if k not in fait:
            T[k] = [prises(k, d, n, t, e + (7 if refait else 0)) for e in range(2)]
        elif min(notes.get(k, [1.0])) < mieux:
            deja = [int(x.split("~")[1][0]) for x in os.listdir(BRUT) if x.startswith(k + "~") and x.endswith(".flac")]
            rang[k] = max(deja, default=0) + 1      # les anciennes prises restent en lice
            T[k] = [prises(k, d, n, t, 11 + rang[k] + e) for e in range(2) if rang[k] + e < 10]
    AT = {k: [(t + ", continuous seamless background, no music, no voice", 30.0, 11 + 100 * refait), (t + ", continuous seamless background, no music, no voice", 30.0, 12 + 100 * refait)] for k, t in A.items() if k not in fait}
    phrases = [Moteur.phrase(p, s) for v in T.values() for e in v for p, s, _ in e] + [Moteur.phrase(p, s) for v in AT.values() for p, s, _ in v]
    print("%d bruitages et %d ambiances a faire" % (len(T), len(AT)), flush=True)
    if not phrases:
        return
    m = Moteur(phrases, os.path.join(BRUT, "textes"))
    o = Oreille("cuda")
    t0, faits = time.time(), 0
    for k in AT:
        c = []
        for i, (p, s, g) in enumerate(AT[k]):
            a = m.fait([(Moteur.phrase(p, s), g)], s, pas=20)[0]
            sf.write(os.path.join(BRUT, "%s~%d.flac" % (k, i)), a, HZ)
            c.append(a)
        s = o.note(c, [A[k]] * len(c))
        notes[k] = [round(float(x), 3) for x in s]
        sf.write(os.path.join(FINI, k + ".wav"), boucle(c[int(np.argmax(s))]), HZ, subtype="PCM_16")
        print("%s %s" % (k, notes[k]), flush=True)
    for k in T:
        d, n, t = L[k]
        for e in range(2):
            for i, (p, s, g) in enumerate(T[k][e]):
                a = m.fait([(Moteur.phrase(p, s), g)], s + 0.3 if n == 1 else s, pas=14)[0]
                sf.write(os.path.join(BRUT, "%s~%d%d.flac" % (k, e + rang.get(k, 0), i)), a, HZ)
                if n == 1 and i == 0 and np.abs(a).max() > 0.004 and o.note([habille(a, d)], [t])[0] > 0.30:      # reussi du premier coup
                    break
            b = finit(k, d, n, t, o, notes)
            if b > max(0.08, mieux):      # assez ressemblant ; sinon une seconde serie, avec d'autres graines
                break
        faits += 1
        if faits % 10 == 0:
            json.dump(notes, open(NOTES, "w"), indent=0)
            r = (time.time() - t0) / faits * (len(T) - faits)
            print("%d / %d, reste %.0f min, dernier %s %s" % (faits, len(T), r / 60, k, notes.get(k)), flush=True)
    json.dump(notes, open(NOTES, "w"), indent=0)
    print("FINI : %d sons en %.0f min" % (faits, (time.time() - t0) / 60), flush=True)


if __name__ == "__main__":
    main()
