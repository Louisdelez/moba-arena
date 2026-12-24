"""Une foule de faux joueurs, sur cette machine seulement : ils entrent, choisissent, puis bougent et lancent des sorts comme de vrais.
Dit ce que chacun recoit. Le journal du serveur dit s'il tient son rythme.

  python essai_foule.py --port 7797 --joueurs 50 --duree 60
"""
import argparse, random, select, struct, sys, time
from essai_paquets import CHARGE, DONNEES, ADIEUX, ENJEU, MODSOK, ORDRE, VERROU, VISE, Joueur, nb

class Sage(Joueur):
    """Comme le vrai jeu : il accuse chaque image recue en entier, sinon le serveur lui renverrait toujours tout."""
    def __init__(self, *a): super().__init__(*a); self.im = 0; self.frags = {}; self.octets = 0; self.images = 0; self.trou = 0; self.quand = 0; self.tailles = []
    def pousse(self, brut=None):
        # la tete du parent, avec la derniere image entiere
        tete = struct.pack('<IBQIIHII', 0x4152424D, DONNEES, self.cle, int(time.time() * 1000) & 0x7FFFFFFF, self.lu, 0, self.attendu, self.im); o = b''; n = 0
        for k, (m, suite) in sorted(self.attente.items())[:20]:
            if len(o) + len(m) > 1100: break
            o += struct.pack('<IB', k, suite) + bytes([len(m) & 127 | 128, len(m) >> 7] if len(m) > 127 else [len(m)]) + m; n += 1
        self.s.sendto(tete + bytes([n]) + o + b'\0', self.ou)
    def ecoute(self):
        while True:
            try: d = self.s.recv(4096)
            except (BlockingIOError, ConnectionResetError): return
            if len(d) < 32 or d[4] != DONNEES:
                if len(d) > 4 and d[4] == ADIEUX: self.motif = d[13:]; self.cle = None; return
                continue
            self.recu += 1; self.octets += len(d); self.lu, _e, _g, fiable, _i = struct.unpack_from('<IIHII', d, 13); p = 32
            for k in [k for k in self.attente if k < fiable]: del self.attente[k]
            for _ in range(d[31]):
                i = struct.unpack_from('<I', d, p)[0]; p += 5; q = z = 0
                while True:
                    b = d[p]; p += 1; q |= (b & 127) << z; z += 7
                    if b < 128: break
                p += q
                if i >= self.attendu: self.avance.add(i)
            while self.attendu in self.avance: self.avance.discard(self.attendu); self.attendu += 1
            if p < len(d) and d[p]:
                seq, _b, _t, i, n = struct.unpack_from('<IIIBB', d, p + 1)
                if seq <= self.im: continue
                f = self.frags.setdefault(seq, [set(), 0]); f[0].add(i); f[1] += len(d) - p
                if len(f[0]) == n:
                    now = time.time(); self.im = seq; self.images += 1; self.tailles.append(f[1])
                    if self.quand: self.trou = max(self.trou, now - self.quand)
                    self.quand = now; self.frags = {k: v for k, v in self.frags.items() if k > seq}

def main():
    a = argparse.ArgumentParser(); a.add_argument('--port', type=int, default=7797); a.add_argument('--joueurs', type=int, default=50); a.add_argument('--duree', type=float, default=60)
    a.add_argument('--nombres', default='90,0,0'); a.add_argument('--attente', type=float, default=100); x = a.parse_args(); n = [int(v) for v in x.nombres.split(',')]; L = []; t0 = time.time(); r = random.Random(3)
    while len(L) < x.joueurs:
        j = Sage(x.port, n)
        if j.entre(): L.append(j); j.dis(bytes([MODSOK]) + nb(n[0]) + nb(n[1]) + nb(n[2])); j.pousse()
        elif j.motif is not None: print('refus :', j.motif.decode('utf-8', 'replace')); return 1
        elif time.time() - t0 > x.attente: print('entres :', len(L), 'le reste sans reponse'); return 1
        for k in L: k.ecoute(); k.pousse()
    print(f'{len(L)} joueurs entres en {time.time() - t0:.0f} s'); sys.stdout.flush()
    base = 0; debut = None; fin = time.time() + 120; tour = 0
    while time.time() < fin:
        select.select([j.s for j in L], [], [], 0.02); now = time.time(); tour += 1
        for j in L: j.ecoute()
        perdus = [j for j in L if not j.cle]
        if perdus: print('renvoye :', (perdus[0].motif or b'').decode('utf-8', 'replace')); return 1
        if debut is None:
            if now - base > 1:
                base = now
                for i, j in enumerate(L):
                    for m in (bytes([VISE]) + nb(i), bytes([VERROU]), bytes([CHARGE]) + nb(100) + b'\1', bytes([ENJEU])): j.dis(m)
            if all(j.images > 5 for j in L):
                debut = now; fin = now + x.duree; print(f'tous en jeu apres {now - t0:.0f} s'); sys.stdout.flush()
                for j in L: j.octets = j.images = j.trou = 0; j.tailles = []
        else:
            for j in L:      # un clic toutes les trois quarts de seconde, un sort toutes les trois secondes
                c = r.random()
                if c < 0.027: j.dis(bytes([ORDRE, 0]) + nb(0) + b'\1' + struct.pack('<hhh', r.randint(-9000, 9000), r.randint(-9000, 9000), 0))
                elif c < 0.034: j.dis(bytes([ORDRE, 6]) + nb(r.randrange(4)) + b'\1' + struct.pack('<hhh', r.randint(-9000, 9000), r.randint(-9000, 9000), 0))
        if tour % 2 == 0:
            for j in L: j.pousse()
    if debut is None: print('jamais tous en jeu', sum(j.images > 5 for j in L)); return 1
    s = time.time() - debut; m = sorted(j.images / s for j in L); o = sorted(j.octets / s / 1024 for j in L); t = sorted(j.trou for j in L); g = sorted(v for j in L for v in j.tailles)
    print(f'pendant {s:.0f} s : {m[0]:.0f} a {m[-1]:.0f} images/s recues, {sum(o) / len(o):.1f} Ko/s par joueur (au plus {o[-1]:.1f}), plus long silence {t[-1] * 1000:.0f} ms, une image pese {g[len(g) // 2]} octets (99 % : {g[int(len(g) * .99)]})'); return 0
sys.exit(main())