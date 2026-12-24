"""Essai de robustesse du serveur, sur cette machine seulement : un faux joueur entre dans la partie,
puis envoie des messages tires au hasard, tronques ou abimes. Le serveur doit rester debout et continuer a repondre.

  python essai_paquets.py --port 7790 --duree 40 [--graine 1] [--terres]
"""
import argparse, os, random, socket, struct, sys, time

SIGNE, VERSION = 0x4152424D, 5
BONJOUR, TEMOIN, ENTRE, ADMIS, REFUS, DONNEES, ADIEUX, QUIVIVE, VOICI = range(1, 10)
PLACE, REGLE, LANCE, DIRE, VISE, VERROU, TENUE, RELANCE, BANC, CHARGE, ENJEU, ORDRE, CHASSE, REMPLACE, VEUTMOD, MODSOK, ARRETE = range(1, 18)
NB_ORDRES = 22

def var(x):
    x &= 0xFFFFFFFF; o = bytearray()
    while x >= 128: o.append((x | 128) & 255); x >>= 7
    o.append(x); return bytes(o)
def nb(x):
    x = max(-2**31, min(2**31 - 1, x)); return var(((x << 1) ^ (x >> 31)) & 0xFFFFFFFF)
def txt(s): b = s if isinstance(s, bytes) else s.encode('utf-8'); return var(len(b)) + b
def tab(b): return var(len(b)) + b

class Joueur:
    def __init__(self, port, nombres):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); self.s.settimeout(0.5); self.ou = ('127.0.0.1', port); self.nombres = nombres
        self.cle = None; self.id = 1; self.attente = {}; self.recu = 0; self.attendu = 1; self.motif = None; self.no = struct.pack('<Q', random.getrandbits(63) | 1); self.secret = os.urandom(20); self.lu = 0; self.avance = set()
    vus = {}
    def note(self, x): self.vus[x] = self.vus.get(x, 0) + 1
    def lit(self, fin, genres):
        """La prochaine reponse a notre demande, ou rien. Les autres paquets sont jetes."""
        while time.time() < fin:
            try: d, _a = self.s.recvfrom(4096)
            except TimeoutError: self.note('rien'); return None
            except OSError as e: self.note(type(e).__name__); time.sleep(0.3); return None      # le port n'est pas encore ouvert
            self.note('type %d, %d octets, %s' % (d[4] if len(d) > 4 else -1, len(d), 'a nous' if d[5:13] == self.no else 'ancien'))
            if len(d) >= 13 and d[4] in genres and d[5:13] == self.no: return d
        return None
    def entre(self, secondes=3):
        fin = time.time() + secondes
        while time.time() < fin:
            p = struct.pack('<IBH', SIGNE, BONJOUR, VERSION) + self.no; self.s.sendto(p + b'\0' * (64 - len(p)), self.ou); d = self.lit(time.time() + 1, (TEMOIN, REFUS))
            if not d: continue
            if d[4] == REFUS: self.motif = d[13:]; return False
            t = d[13:33]; e = b'\0' + nb(0) + b'\1' + self.secret + struct.pack('<Q', 0) + txt('Abime') + nb(0) + nb(1) + nb(self.nombres[0])
            self.s.sendto(struct.pack('<IB', SIGNE, ENTRE) + self.no + t + tab(e), self.ou); d = self.lit(time.time() + 1, (ADMIS, REFUS))
            if d and d[4] == REFUS: self.motif = d[13:]; return False
            if d: self.cle = struct.unpack_from('<Q', d, 13)[0]; self.s.setblocking(False); return True
        return False
    def ecoute(self):
        while True:
            try: d, _a = self.s.recvfrom(4096)
            except (BlockingIOError, ConnectionResetError): return
            except OSError: return
            if len(d) < 5: continue
            if d[4] == ADIEUX: self.motif = d[13:]; self.cle = None; return
            if d[4] != DONNEES or len(d) < 32: continue
            self.recu += 1; t, _e, _g, fiable, _im = struct.unpack_from('<IIHII', d, 13); self.lu = t
            for k in [k for k in self.attente if k < fiable]: del self.attente[k]
            # les messages surs du serveur : on les accuse pour qu'il ne les garde pas
            p = 32
            for _ in range(d[31]):
                if p + 5 > len(d): break
                i = struct.unpack_from('<I', d, p)[0]; p += 5; q = z = 0
                while p < len(d):
                    b = d[p]; p += 1; q |= (b & 127) << z; z += 7
                    if b < 128: break
                p += q; self.avance.add(i)
            while self.attendu in self.avance: self.avance.discard(self.attendu); self.attendu += 1
    def dis(self, m, sur=True):
        for i in range(0, max(1, len(m)), 900):
            self.attente[self.id] = (m[i:i + 900], i + 900 < len(m)); self.id += 1
    def pousse(self, brut=None):
        if not self.cle: return
        tete = struct.pack('<IBQIIHII', SIGNE, DONNEES, self.cle, int(time.time() * 1000) & 0x7FFFFFFF, self.lu, 0, self.attendu, 0)
        if brut is not None: self.s.sendto(tete + brut, self.ou); return
        l = sorted(self.attente.items())[:40]; i = 0
        while True:
            o = b''; n = 0
            while i < len(l) and len(o) + len(l[i][1][0]) + 8 < 1150 and n < 200: k, (m, suite) = l[i]; o += struct.pack('<IB', k, suite) + tab(m); n += 1; i += 1
            self.s.sendto(tete + bytes([n]) + o + b'\0', self.ou)
            if i >= len(l): return

def entier(r):
    return r.choice([r.randint(-3, 12), r.randint(-200, 400), r.randint(-2**31, 2**31 - 1), -1, 0, 1, 255, 2**31 - 1, -2**31])
def lieu(r, terres):
    if terres: return struct.pack('<iih', r.choice([r.randint(-9000, 9000), r.randint(-2**31, 2**31 - 1)]), r.choice([r.randint(-9000, 9000), r.randint(-2**31, 2**31 - 1)]), r.randint(-32767, 32767))
    return struct.pack('<hhh', *(r.randint(-32767, 32767) for _ in range(3)))
def ordre(r, terres):
    k = r.choice([r.randrange(NB_ORDRES), 20 if terres else r.randrange(NB_ORDRES), r.randrange(256)]); f = r.randrange(8); a = entier(r)
    if k == 20 and r.random() < 0.9: a = r.randrange(60) | (r.choice([r.randint(-4, 400), r.randint(-2**23, 2**23 - 1)]) << 8)
    if k == 21 and r.random() < 0.8: a = r.randint(-2, 12)
    o = bytes([ORDRE, k]) + nb(a) + bytes([f])
    if f & 1: o += lieu(r, terres)
    if f & 2: o += var(r.choice([r.randint(0, 400), r.getrandbits(32)]))
    if f & 4: o += nb(entier(r))
    return o
def message(r, terres):
    c = r.random()
    if c < 0.62: m = ordre(r, terres)
    elif c < 0.72: m = bytes([DIRE]) + txt(r.choice([b'bonjour', bytes(r.randrange(256) for _ in range(r.randrange(200))), 'é’'.encode() * 40])) + bytes([r.randrange(3)])
    elif c < 0.80: m = bytes([TENUE]) + nb(entier(r)) + nb(entier(r)) + nb(entier(r)) + nb(entier(r)) + txt(bytes(r.randrange(32, 127) for _ in range(r.randrange(90)))) + bytes(r.randrange(256) for _ in range(20))
    elif c < 0.88: m = bytes([r.choice([PLACE, VISE, BANC, CHASSE, CHARGE, REGLE, LANCE, VERROU, RELANCE, ENJEU, REMPLACE])]) + b''.join(nb(entier(r)) for _ in range(r.randrange(7)))
    elif c < 0.93: m = bytes([r.choice([VEUTMOD, MODSOK, ARRETE])]) + b''.join(nb(entier(r)) for _ in range(r.randrange(4)))
    else: m = bytes(r.randrange(256) for _ in range(r.randrange(1, 400)))
    if r.random() < 0.18 and len(m) > 2: m = m[:r.randrange(1, len(m))]
    if r.random() < 0.10: b = bytearray(m); b[r.randrange(len(b))] = r.randrange(256); m = bytes(b)
    return m

def main():
    a = argparse.ArgumentParser(); a.add_argument('--port', type=int, default=7790); a.add_argument('--duree', type=float, default=40); a.add_argument('--graine', type=int, default=1)
    a.add_argument('--terres', action='store_true'); a.add_argument('--nombres', default='90,0,0'); a.add_argument('--place', type=int, default=1); a.add_argument('--attente', type=float, default=100); x = a.parse_args()
    r = random.Random(x.graine); random.seed(x.graine + int(time.time())); j = Joueur(x.port, [int(v) for v in x.nombres.split(',')]); t0 = time.time()
    while not j.entre():
        if j.motif is not None: print('refus :', j.motif.decode('utf-8', 'replace')); return 1
        if time.time() - t0 > x.attente: print('pas de serveur', j.vus); return 1
    print(f'entre en {time.time() - t0:.0f} s'); sys.stdout.flush()
    n = j.nombres; j.dis(bytes([MODSOK]) + nb(n[0]) + nb(n[1]) + nb(n[2])); j.dis(bytes([PLACE]) + nb(x.place))
    # de quoi entrer en jeu, redit toutes les secondes
    base = lambda: [j.dis(m) for m in (bytes([VISE]) + nb(r.randrange(90)), bytes([VERROU]), bytes([CHARGE]) + nb(100) + b'\1', bytes([ENJEU]))]
    fin = None; envoyes = perdus = 0; tb = 0; t1 = time.time(); dernier = time.time(); dr = 0
    while True:
        now = time.time(); j.ecoute()
        if j.recu != dr: dr = j.recu; dernier = now
        if not j.cle:
            perdus += 1; perdus > 8 and sys.exit('renvoye trop souvent'); print('renvoye :', (j.motif or b'').decode('utf-8', 'replace')); j2 = Joueur(x.port, n); j2.secret = j.secret
            if not j2.entre(20): print('impossible de revenir :', j2.motif); return 1
            j = j2; dernier = now; dr = 0; j.dis(bytes([MODSOK]) + nb(n[0]) + nb(n[1]) + nb(n[2])); j.dis(bytes([PLACE]) + nb(x.place))
        if now - tb > 1.0: tb = now; base()
        if fin is None and now - t1 > 6: fin = now + x.duree
        if fin is not None:
            if now > fin: break
            if len(j.attente) < 30:
                for _ in range(8): j.dis(message(r, x.terres)); envoyes += 1
            if r.random() < 0.3: j.pousse(bytes(r.randrange(256) for _ in range(r.randrange(300))))                              # paquet de donnees abime
            if r.random() < 0.1: j.s.sendto(struct.pack('<IB', SIGNE, r.randrange(12)) + bytes(r.randrange(256) for _ in range(r.randrange(200))), j.ou)
        j.pousse(); time.sleep(0.02)
        if now - dernier > 25: print('le serveur ne repond plus depuis 25 s'); return 2
    print(f'{envoyes} messages envoyes, {j.recu} paquets recus, renvoye {perdus} fois : le serveur repond toujours'); return 0
if __name__ == '__main__': sys.exit(main())
