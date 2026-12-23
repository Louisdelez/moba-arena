"""Genere les textures (icones, mini-carte, details) et les sons. Python standard, aucune dependance.

Usage : python make_textures_audio.py <dossier_sortie> [partie i n]
"""
import math
import os
import random
import struct
import sys
import wave
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as L

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)


def png(name, w, h, px, alpha):
    ch = 4 if alpha else 3
    raw = b"".join(b"\0" + bytes(px[y * w * ch:(y + 1) * w * ch]) for y in range(h))

    def chunk(t, d):
        c = t + d
        return struct.pack(">I", len(d)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)

    with open(os.path.join(OUT, name + ".png"), "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6 if alpha else 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


# ------------------------------------------------------------------ Icones
def seg(x, y, ax, ay, bx, by, r0, r1=None):
    r1 = r0 if r1 is None else r1
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(x - ax - t * dx, y - ay - t * dy) - (r0 + (r1 - r0) * t)


def circ(x, y, cx, cy, r):
    return math.hypot(x - cx, y - cy) - r


def poly(x, y, pts):
    d, s, n = 1e9, 1.0, len(pts)
    j = n - 1
    for i in range(n):
        ax, ay = pts[i]
        bx, by = pts[j]
        ex, ey, wx, wy = bx - ax, by - ay, x - ax, y - ay
        t = max(0.0, min(1.0, (wx * ex + wy * ey) / (ex * ex + ey * ey)))
        d = min(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
        c1, c2, c3 = y >= ay, y < by, ex * wy > ey * wx
        if (c1 and c2 and c3) or not (c1 or c2 or c3):
            s = -s
        j = i
    return s * math.sqrt(d)


def rot(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def sword(x, y):
    return min(poly(x, y, [(-.09, .35), (.09, .35), (.09, -.62), (0, -.85), (-.09, -.62)]), seg(x, y, -.3, .38, .3, .38, .06), seg(x, y, 0, .4, 0, .75, .055), circ(x, y, 0, .8, .09))


def i_sword(x, y): return sword(*rot(x, y, -45))
def i_slash(x, y): return max(circ(x, y, -.05, .1, .8), -circ(x, y, -.28, .3, .78))
def i_shield(x, y):
    o = poly(x, y, [(-.62, -.6), (0, -.8), (.62, -.6), (.58, .1), (0, .85), (-.58, .1)])
    return max(o, -max(o + .13, -min(seg(x, y, 0, -.5, 0, .5, .06), seg(x, y, -.35, -.1, .35, -.1, .06))))
def i_dash(x, y): return min(poly(x, y, [(a - .1, -.6), (a + .18, -.6), (a + .6, 0), (a + .18, .6), (a - .1, .6), (a + .28, 0)]) for a in (-.68, -.2, .28))
def i_burst(x, y):
    a, r = math.atan2(y, x), math.hypot(x, y)
    return max(r - (.52 + .33 * math.cos(a * 8)), -(r - .17)) * .7
def i_arrow(x, y):
    x, y = rot(x, y, -45)
    return min(seg(x, y, 0, .75, 0, -.4, .05), poly(x, y, [(0, -.88), (.25, -.38), (0, -.48), (-.25, -.38)]), seg(x, y, 0, .5, .2, .72, .045), seg(x, y, 0, .5, -.2, .72, .045), seg(x, y, 0, .32, .2, .54, .045), seg(x, y, 0, .32, -.2, .54, .045))
def i_haste(x, y): return poly(x, y, [(.2, -.88), (-.5, .12), (-.06, .12), (-.22, .88), (.52, -.2), (.06, -.2)])
def i_rain(x, y): return min(min(seg(x, y, a + .12, b - .3, a - .02, b + .18, .035), poly(x, y, [(a - .08, b + .38), (a - .13, b + .1), (a + .1, b + .16)])) for a, b in ((-.5, -.35), (.05, -.5), (.55, -.25), (-.3, .35), (.3, .4)))
def i_comet(x, y): return min(circ(x, y, -.3, .32, .36), seg(x, y, -.2, .1, .5, -.75, .13, .01), seg(x, y, -.05, .28, .8, -.42, .13, .01), seg(x, y, -.15, .2, .75, -.75, .16, .01))
def i_flame(x, y):
    b = min(circ(x, y, 0, .28, .5), poly(x, y, [(-.48, .15), (-.38, -.25), (-.15, -.1), (.02, -.88), (.32, -.3), (.42, -.4), (.49, .2)]))
    return max(b, -min(circ(x, y, 0, .47, .2), poly(x, y, [(-.19, .42), (.03, -.02), (.19, .42)])))
def i_pillar(x, y): return min(seg(x, y, 0, .5, 0, -.85, .2, .05), seg(x, y, -.36, .5, -.3, -.35, .1, .02), seg(x, y, .36, .5, .3, -.45, .1, .02), max(math.hypot(x, (y - .6) * 2.6) - .8, -(math.hypot(x, (y - .6) * 2.6) - .6)) * .6)
def i_ring(x, y):
    r = math.hypot(x, y)
    return min(abs(r - .74) - .07, abs(r - .46) - .055, r - .17)
def i_hook(x, y):
    d = min(seg(x, y, .05, -.8, .05, .3, .075), circ(x, y, .05, -.8, .13))
    return min(d, max(abs(circ(x, y, -.25, .3, .3)) - .08, .28 - y), poly(x, y, [(-.72, .34), (-.55, -.08), (-.38, .34)]))
def i_daggers(x, y):
    d = 1e9
    for a in (-38, 0, 38):
        u, v = rot(x, y - .7, a)
        d = min(d, poly(u, v, [(-.07, -.4), (.07, -.4), (.06, -1.2), (0, -1.45), (-.06, -1.2)]), seg(u, v, -.13, -.38, .13, -.38, .035), seg(u, v, 0, -.36, 0, -.12, .04))
    return d
def i_moon(x, y): return max(circ(x, y, 0, 0, .75), -circ(x, y, .34, -.16, .62))
def i_skull(x, y):
    h = min(circ(x, y, 0, -.18, .56), poly(x, y, [(-.33, .2), (.33, .2), (.28, .72), (-.28, .72)]))
    return max(h, -circ(x, y, -.22, -.1, .16), -circ(x, y, .22, -.1, .16), -poly(x, y, [(0, .1), (.09, .28), (-.09, .28)]), -seg(x, y, -.1, .52, -.1, .8, .03), -seg(x, y, .1, .52, .1, .8, .03))
def i_star(x, y): return poly(x, y, [((.88 if i % 2 == 0 else .3) * math.sin(i * math.pi / 4), -(.88 if i % 2 == 0 else .3) * math.cos(i * math.pi / 4)) for i in range(8)])
def i_heart(x, y): return min(circ(x, y, -.33, -.24, .37), circ(x, y, .33, -.24, .37), poly(x, y, [(-.66, -.06), (0, -.22), (.66, -.06), (0, .8)]))
def i_roots(x, y): return min(seg(x, y, 0, .85, 0, -.2, .12, .07), seg(x, y, 0, .35, -.5, -.1, .08, .05), seg(x, y, -.5, -.1, -.42, -.65, .05, .02), seg(x, y, 0, .1, .5, -.25, .08, .05), seg(x, y, .5, -.25, .6, -.75, .05, .02), seg(x, y, 0, -.2, -.12, -.85, .07, .02), seg(x, y, 0, .7, -.45, .85, .07, .03), seg(x, y, 0, .7, .45, .85, .07, .03))
def i_potion(x, y):
    b = min(circ(x, y, 0, .28, .52), poly(x, y, [(-.16, -.6), (.16, -.6), (.2, 0), (-.2, 0)]), seg(x, y, -.2, -.65, .2, -.65, .08))
    return max(b, -max(b + .1, y - .12, -.35 - y))
def i_book(x, y):
    b = poly(x, y, [(-.62, -.7), (.62, -.7), (.62, .7), (-.62, .7)])
    return max(b, -(abs(x + .38) - .03), -(abs(circ(x, y, .14, 0, .26)) - .05), -circ(x, y, .14, 0, .1))
def i_boot(x, y): return poly(x, y, [(-.42, -.8), (.14, -.8), (.14, .12), (.62, .32), (.74, .68), (-.48, .68), (-.44, .1)])
def i_bow(x, y):
    x, y = rot(x, y, -45)
    return min(max(abs(math.hypot(x, y - .35) - .85) - .07, y + .02), seg(x, y, -.78, 0, .78, 0, .025), seg(x, y, 0, .5, 0, -.7, .04), poly(x, y, [(0, -.95), (.15, -.62), (-.15, -.62)]))
def i_armor(x, y):
    b = poly(x, y, [(-.78, -.6), (-.3, -.75), (0, -.5), (.3, -.75), (.78, -.6), (.66, -.1), (.46, -.15), (.42, .75), (-.42, .75), (-.46, -.15), (-.66, -.1)])
    return max(b, -seg(x, y, 0, -.2, 0, .6, .03), -seg(x, y, -.3, .2, .3, .2, .03))
def i_gem(x, y):
    b = poly(x, y, [(-.42, -.6), (.42, -.6), (.8, -.12), (0, .82), (-.8, -.12)])
    return max(b, -(abs(y + .12) - .035), -seg(x, y, -.3, -.12, 0, .7, .025), -seg(x, y, .3, -.12, 0, .7, .025))


ICONS = {k[2:].capitalize(): v for k, v in list(globals().items()) if k.startswith("i_")}


def make_icon(name, fn, n=128):
    px = bytearray(n * n * 4)
    for j in range(n):
        for i in range(n):
            x, y = (i + .5) / n * 2 - 1, (j + .5) / n * 2 - 1
            d = fn(x, y)
            a = max(0.0, min(1.0, .5 - d * n / 2))
            glow = math.exp(-max(0.0, d) * 9) * .28
            v = int(255 * min(1.0, .80 - y * .20 + max(0.0, min(.18, -d))))
            k = (j * n + i) * 4
            px[k:k + 4] = bytes((v, v, v, int(255 * max(a, glow))))
    png("T_Icon_" + name, n, n, px, True)


# ------------------------------------------------------------------ Bruit periodique
class Noise:
    def __init__(self, seed, per):
        r = random.Random(seed)
        self.p, self.v = per, [r.random() for _ in range(per * per)]

    def at(self, x, y):
        p = self.p
        xi, yi = math.floor(x), math.floor(y)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b, c, d = xi % p, (xi + 1) % p, (yi % p) * p, ((yi + 1) % p) * p
        v = self.v
        return (v[a + c] * (1 - fx) + v[b + c] * fx) * (1 - fy) + (v[a + d] * (1 - fx) + v[b + d] * fx) * fy


def fbm(ns, u, v):
    s, a, t = 0.0, .5, 0.0
    for n in ns:
        s += n.at(u * n.p, v * n.p) * a
        t += a
        a *= .55
    return s / t


def make_detail(n=512):
    g = [Noise(1, 8), Noise(2, 24), Noise(3, 72), Noise(4, 160)]
    d = [Noise(5, 6), Noise(6, 20), Noise(7, 64)]
    k = [Noise(8, 5), Noise(9, 16), Noise(10, 48), Noise(11, 128)]
    r = random.Random(4)
    peb = [(r.random(), r.random(), r.uniform(.006, .02), r.uniform(.55, 1)) for _ in range(170)]
    grid = {}
    for p in peb:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                q = (p[0] + ox, p[1] + oy, p[2], p[3])
                grid.setdefault((int(q[0] * 16), int(q[1] * 16)), []).append(q)
    px = bytearray(n * n * 3)
    for j in range(n):
        v = j / n
        for i in range(n):
            u = i / n
            a = fbm(g, u, v)
            b = fbm(d, u, v) * .75
            cx, cy = int(u * 16), int(v * 16)
            for gx in (cx - 1, cx, cx + 1):
                for gy in (cy - 1, cy, cy + 1):
                    for qx, qy, qr, qb in grid.get((gx, gy), ()):
                        e = math.hypot(u - qx, v - qy) / qr
                        if e < 1:
                            b = max(b, qb * (1 - e * e * .45))
            c = 1 - abs(fbm(k, u, v) * 2 - 1) * 1.9
            o = (j * n + i) * 3
            px[o:o + 3] = bytes((int(255 * max(0, min(1, (a - .25) * 2))), int(255 * max(0, min(1, b))), int(255 * max(0, min(1, c)))))
    png("T_Detail", n, n, px, False)


def make_minimap(w=608, h=384):
    n1, n2 = Noise(20, 30), Noise(21, 90)
    px = bytearray(w * h * 3)
    brush = L.both(L.BRUSHES_SYM) + L.BRUSHES_MID
    half = [None] * (w // 2 + 1)
    for j in range(h):
        y = L.MIN_Y + (j + .5) / h * (L.MAX_Y - L.MIN_Y)
        for i in range(w // 2):
            x = L.MIN_X + (i + .5) / w * (L.MAX_X - L.MIN_X)
            half[i] = (L.sdf(x, y), L.lane_dist(x, y), L.path_dist(x, y))
        for i in range(w):
            x = L.MIN_X + (i + .5) / w * (L.MAX_X - L.MIN_X)
            s, ld, pd = half[i if i < w // 2 else w - 1 - i]
            t = n1.at(i / 20, j / 20) * .6 + n2.at(i / 5, j / 5) * .4
            if s > 0:
                e = min(1.0, s / 70)
                c = [24 + 15 * t, 38 + 22 * t, 32 + 14 * t]
                rim = max(0.0, 1 - s / 55)
                c = [c[0] * e + 74 * rim, c[1] * e + 74 * rim, c[2] * e + 66 * rim]
            else:
                g = (78 + 24 * t, 98 + 28 * t, 54 + 14 * t)
                r = (150 + 30 * t, 122 + 24 * t, 82 + 18 * t)
                m = max(1 - max(0, ld - 210) / 130, (1 - max(0, pd - 70) / 120) * .7, 0)
                base = math.hypot(abs(x) - 5750, y)
                m = max(m, max(0, min(1, (1000 - base) / 250)) * .8)
                m = min(1, m)
                c = [g[q] * (1 - m) + r[q] * m for q in range(3)]
                sh = min(1.0, .62 + -s / 170)
                c = [q * sh for q in c]
                for bx, by, ex, ey, an in brush:
                    a = math.radians(an if bx <= 0 else -an)
                    dx, dy = x - bx, y - by
                    lx, ly = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
                    if (lx / ex) ** 2 + (ly / ey) ** 2 < 1:
                        c = [48, 104, 42]
            o = (j * w + i) * 3
            px[o:o + 3] = bytes(max(0, min(255, int(q))) for q in c)
    png("T_Minimap", w, h, px, False)


# ------------------------------------------------------------------ Sons
SR = 32000


def snd(name, dur, fn, vol=.8):
    r = random.Random(name)
    n = int(SR * dur)
    st = {"lp": 0.0, "r": r}
    d = [fn(i / SR, st) for i in range(n)]
    f = int(SR * .006)
    for i in range(min(f, n)):
        d[n - 1 - i] *= i / f
    m = max(1e-6, max(abs(v) for v in d))
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack("<%dh" % n, *[int(32000 * vol * v / m) for v in d]))


def sweep(t, f0, f1, dur):
    k = math.log(f1 / f0) / dur
    return math.sin(2 * math.pi * f0 * (math.exp(k * t) - 1) / k)


def lp(st, cut):
    a = 1 - math.exp(-2 * math.pi * cut / SR)
    st["lp"] += a * (st["r"].uniform(-1, 1) - st["lp"])
    return st["lp"]


def bell(t, f, d):
    return (math.sin(2 * math.pi * f * t) + .5 * math.sin(2 * math.pi * f * 2.01 * t) * math.exp(-t * 4) + .25 * math.sin(2 * math.pi * f * 3.02 * t) * math.exp(-t * 7)) * math.exp(-t * d) if t >= 0 else 0.0


def horn(t, f, dur):
    if t < 0 or t > dur:
        return 0.0
    e = min(1, t / .07) * min(1, (dur - t) / .18)
    return e * sum(math.sin(2 * math.pi * f * k * t + .3 * math.sin(5 * t)) / k ** 1.3 for k in range(1, 7))


def seq(notes, fn, *a):
    return lambda t, st: sum(fn(t - s, f, *a) for s, f in notes)


SOUNDS = {
    "S_Hit": (.16, lambda t, st: lp(st, 1800) * math.exp(-t * 38) * 2 + sweep(t, 190, 70, .16) * math.exp(-t * 26)),
    "S_Shoot": (.18, lambda t, st: lp(st, 4500) * math.exp(-t * 32) + .5 * sweep(t, 900, 260, .18) * math.exp(-t * 20)),
    "S_Turret": (.5, lambda t, st: sweep(t, 620, 90, .5) * math.exp(-t * 7) + .6 * lp(st, 2500) * math.exp(-t * 14)),
    "S_Slash": (.32, lambda t, st: lp(st, 900 + 6500 * math.exp(-((t - .08) / .05) ** 2)) * math.exp(-((t - .09) / .075) ** 2)),
    "S_Cast": (.45, lambda t, st: .6 * sweep(t, 320, 1100, .45) * math.exp(-t * 6) + .6 * lp(st, 3800) * math.exp(-((t - .1) / .1) ** 2)),
    "S_Impact": (.45, lambda t, st: sweep(t, 230, 45, .45) * math.exp(-t * 9) + 1.4 * lp(st, 1400) * math.exp(-t * 13)),
    "S_Boom": (1.3, lambda t, st: sweep(t, 120, 28, 1.3) * math.exp(-t * 3) * 1.2 + 2.6 * lp(st, 500 + 1500 * math.exp(-t * 7)) * math.exp(-t * 4)),
    "S_Dash": (.35, lambda t, st: lp(st, 500 + 5200 * t / .35) * math.sin(math.pi * min(1, t / .35)) ** 2),
    "S_Buff": (.8, seq([(0, 523), (.07, 659), (.14, 784), (.21, 1047)], bell, 5)),
    "S_Gold": (.35, seq([(0, 1568), (.06, 2093)], bell, 13)),
    "S_LevelUp": (1.3, seq([(0, 392), (.1, 523), (.2, 659), (.3, 784), (.42, 1047)], bell, 3.4)),
    "S_Click": (.07, lambda t, st: math.sin(2 * math.pi * 1300 * t) * math.exp(-t * 75) + .3 * lp(st, 5000) * math.exp(-t * 120)),
    "S_Announce": (1.0, seq([(0, 330), (.12, 495)], bell, 4)),
    "S_Warning": (.5, seq([(0, 880), (.16, 880)], bell, 14)),
    "S_Recall": (1.6, lambda t, st: (math.sin(2 * math.pi * 220 * t) + .6 * math.sin(2 * math.pi * 331 * t) + .4 * math.sin(2 * math.pi * 442 * t)) * math.sin(math.pi * t / 1.6) ** 2 * (.7 + .3 * math.sin(22 * t))),
    "S_Death": (1.3, lambda t, st: sweep(t, 300, 60, 1.3) * math.exp(-t * 2.4) + .5 * lp(st, 700) * math.exp(-t * 3)),
    "S_Horn": (2.0, lambda t, st: horn(t, 110, .8) + horn(t - .75, 165, 1.2) + .5 * horn(t - .75, 220, 1.2)),
    "S_Victory": (3.2, lambda t, st: horn(t, 196, .3) + horn(t - .3, 262, .3) + horn(t - .6, 330, .3) + horn(t - .9, 392, 2.1) + .7 * horn(t - .9, 262, 2.1) + .7 * horn(t - .9, 330, 2.1)),
    "S_Defeat": (3.0, lambda t, st: horn(t, 220, .6) + horn(t - .6, 196, .6) + horn(t - 1.2, 165, 1.7) + .6 * horn(t - 1.2, 110, 1.7)),
}

if __name__ == "__main__":
    part = sys.argv[2] if len(sys.argv) > 2 else "all"
    if part in ("all", "icons"):
        for k, v in ICONS.items():
            make_icon(k, v)
    if part in ("all", "detail"):
        make_detail()
    if part in ("all", "minimap"):
        make_minimap()
    if part in ("all", "audio"):
        for k, (d, f) in SOUNDS.items():
            snd(k, d, f)
    print("ok", part)
