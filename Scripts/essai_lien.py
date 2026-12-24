"""Un mauvais lien entre un joueur et un serveur, sur cette machine : retard, gigue et pertes.

  python essai_lien.py --port 7841 --vers 7840 --retard 75 --gigue 20 --perte 10
"""
import argparse, heapq, random, select, socket, time

a = argparse.ArgumentParser(); a.add_argument('--port', type=int, default=7841); a.add_argument('--vers', type=int, default=7840); a.add_argument('--retard', type=float, default=75, help='ms, dans chaque sens')
a.add_argument('--gigue', type=float, default=20); a.add_argument('--perte', type=float, default=10, help='pour cent'); a.add_argument('--duree', type=float, default=300); x = a.parse_args()
E = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); E.bind(('127.0.0.1', x.port)); S = {}; Q = []; n = 0; fin = time.time() + x.duree
while time.time() < fin:
    att = max(0.0, min(0.05, Q[0][0] - time.time())) if Q else 0.05
    for s in select.select([E, *S.values()], [], [], att)[0]:
        try: d, de = s.recvfrom(4096)
        except OSError: continue
        if random.random() * 100 < x.perte: continue
        if s is E:
            if de not in S: S[de] = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); S[de].bind(('127.0.0.1', 0))
            par, ou = S[de], ('127.0.0.1', x.vers)
        else: par, ou = E, next(k for k, v in S.items() if v is s)
        n += 1; heapq.heappush(Q, (time.time() + max(0, x.retard + random.uniform(-x.gigue, x.gigue)) / 1000, n, d, par, ou))
    while Q and Q[0][0] <= time.time():
        _t, _n, d, par, ou = heapq.heappop(Q)
        try: par.sendto(d, ou)
        except OSError: pass