# Monte la bande-annonce : lit montage.py (la liste des plans, des peintures et des titres), calcule chaque image sur la carte graphique et ecrit la video.
#   D:\Programmes\video-outils\.venv\Scripts\python.exe monte.py <sortie.mp4> [--essai] [--de s] [--a s] [--plans dossier]
import argparse
import importlib.util
import math
import os
import queue
import subprocess
import sys
import threading
import time

import cv2
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
PROJET = r'E:\Moba Arena'
FFMPEG = r'D:\Programmes\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
POLICE = PROJET + r'\site\polices\BoisTordu.ttf'
a = argparse.ArgumentParser()
a.add_argument('sortie')
a.add_argument('--essai', action='store_true')
a.add_argument('--de', type=float, default=0)
a.add_argument('--a', type=float, default=0)
a.add_argument('--plans', default=r'D:\Film\plans')
a.add_argument('--montage', default=os.path.join(ICI, 'montage.py'))
o = a.parse_args()
spec = importlib.util.spec_from_file_location('montage', o.montage)
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)
L, H, IPS = (1280, 720, 30) if o.essai else (2560, 1440, 60)
E = L / 2560
D = torch.device('cuda')
torch.set_grad_enabled(False)


def t3(im):
    """Image RGB(A) numpy ou PIL -> tenseur 1 x C x H x L, de 0 a 1."""
    x = np.asarray(im)
    return torch.from_numpy(x.copy()).to(D).permute(2, 0, 1)[None].float() / 255


def doux(x, a=0., b=1.):
    u = min(1., max(0., (x - a) / (b - a))) if b != a else float(x >= a)
    return u * u * (3 - 2 * u)


GX = torch.linspace(-1, 1, L, device=D)[None, :].expand(H, L)
GY = torch.linspace(-1, 1, H, device=D)[:, None].expand(H, L)


def place(im, ech, dx=0., dy=0., vx=None, vy=None, rot=0.):
    """im couvre l'ecran a l'echelle 1 ; ech l'agrandit autour du centre, dx dy la deplacent (part de l'ecran) ; vx vy : petite deformation."""
    x, y = GX, GY
    if rot:
        c, s = math.cos(rot), math.sin(rot)
        x, y = GX * c - GY * s * H / L, GX * s * L / H + GY * c
    x = (x - 2 * dx) / ech
    y = (y - 2 * dy) / ech
    if vx is not None:
        x = x + vx
        y = y + vy
    return F.grid_sample(im, torch.stack([x, y], -1)[None], mode='bilinear', padding_mode='border' if im.shape[1] == 3 else 'zeros', align_corners=True)


_k = {}


def flou(x, s):
    s = max(0.3, s)
    r = int(s * 3) | 1
    cle = (round(s, 2), r)
    if cle not in _k:
        t = torch.arange(-r, r + 1, device=D).float()
        k = torch.exp(-t * t / (2 * s * s))
        _k[cle] = k / k.sum()
    k = _k[cle]
    c = x.shape[1]
    x = F.conv2d(F.pad(x, (r, r, 0, 0), mode='replicate'), k.view(1, 1, 1, -1).expand(c, 1, 1, -1), groups=c)
    return F.conv2d(F.pad(x, (0, 0, r, r), mode='replicate'), k.view(1, 1, -1, 1).expand(c, 1, -1, 1), groups=c)


def lueur(x, seuil=0.75, force=0.35):
    p = F.interpolate(x, scale_factor=0.25, mode='area')
    b = (p - seuil).clamp(min=0)
    b = flou(b, 5 * E * 2) + flou(b, 16 * E * 2) * 0.8
    return x + F.interpolate(b, size=(H, L), mode='bilinear', align_corners=False) * force


# ------------------------------------------------------------------ Les plans filmes
class Film:
    """Lit une video image par image, en avance, dans un fil a part."""

    def __init__(self, nom, debut, vitesse=1.):
        self.f = os.path.join(o.plans, nom + '.mkv')
        if not os.path.exists(self.f):
            raise SystemExit('plan absent : ' + self.f)
        self.pas = vitesse * 60 / IPS
        self.debut = debut
        self.q = queue.Queue(12)
        self.n = -1
        self.im = None
        self.p = None

    def ouvre(self):
        self.p = subprocess.Popen([FFMPEG, '-v', 'error', '-hwaccel', 'cuda', '-ss', '%.4f' % self.debut, '-i', self.f, '-vf', 'scale=%d:%d:flags=area:in_color_matrix=bt709:in_range=tv' % (L, H), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=L * H * 3)
        self.fin = False

        def lit():
            t = L * H * 3
            while not self.fin:
                b = self.p.stdout.read(t)
                if len(b) < t:
                    self.q.put(None)
                    return
                self.q.put(b)
        threading.Thread(target=lit, daemon=True).start()

    def image(self, i):
        """Image numero i du montage dans ce plan ; apres la fin, la derniere reste."""
        if self.p is None:
            self.ouvre()
        v = int(round(i * self.pas))
        b = None
        while self.n < v and not (self.n >= 0 and self.im is None):
            b2 = self.q.get()
            if b2 is None:
                self.n = 10 ** 9
                break
            b = b2
            self.n += 1
        if b is not None:
            self.im = torch.frombuffer(bytearray(b), dtype=torch.uint8).to(D).view(1, H, L, 3).permute(0, 3, 1, 2).float() / 255
        return self.im if self.im is not None else torch.zeros(1, 3, H, L, device=D)

    def ferme(self):
        self.fin = True
        if self.p:
            self.p.kill()
            while not self.q.empty():
                self.q.get()


# ------------------------------------------------------------------ Les peintures en relief
def grandit(f, l, h):
    """Peinture agrandie : la version passee au modele d'agrandissement si elle existe."""
    g = os.path.join(r'D:\Film\grand', os.path.basename(f))
    return Image.open(g if os.path.exists(g) else f).resize((l, h), Image.LANCZOS)


class Peinture:
    """Fond et personnage separes, qui glissent l'un devant l'autre ; tissus qui ondulent, braises, lumiere qui respire."""

    def __init__(self, fond, sujet, couleur=(255, 180, 90), sens=1, graine=0, force=1., cadre=(1.06, 0, 0), zone=None, entier=False):
        self.entier = entier          # le fond est deja complet derriere les personnages
        self.a = (fond, sujet, couleur, sens, graine, force, cadre, zone)
        self.pret = False

    def ouvre(self):
        fond, sujet, couleur, self.sens, graine, self.force, self.cadre, zone = self.a
        self.pret = True
        b = np.asarray(grandit(fond, L, H).convert('RGB'))
        s = grandit(sujet, L, H).convert('RGBA')
        m = np.asarray(s)[..., 3].astype(np.float32) / 255
        # le trou laisse par le personnage est rempli par les couleurs voisines, du plus flou au plus net
        trou = cv2.dilate((m > (2 if self.entier else 0.02)).astype(np.uint8), np.ones((int(26 * E) | 1,) * 2, np.uint8)).astype(np.float32)
        w = 1 - trou
        r = np.zeros_like(b, np.float32)
        p = np.zeros_like(w)
        for sg in (12, 30, 80, 200):
            q = max(1, int(sg * E / 6))
            lw = cv2.resize(w, (L // q, H // q), interpolation=cv2.INTER_AREA)
            lb = cv2.resize(b * w[..., None], (L // q, H // q), interpolation=cv2.INTER_AREA)
            gw, gb = cv2.GaussianBlur(lw, (0, 0), 6), cv2.GaussianBlur(lb, (0, 0), 6)
            gw, gb = cv2.resize(gw, (L, H)), cv2.resize(gb, (L, H))
            k = np.clip(gw * 4, 0, 1) * (1 - p)
            r += gb / np.maximum(gw, 1e-3)[..., None] * k[..., None]
            p += k
        r += b.mean((0, 1)) * (1 - p)[..., None]
        ma = cv2.GaussianBlur(trou, (0, 0), 4 * E)[..., None]
        self.b = t3((b * (1 - ma) + r * ma).astype(np.uint8))
        if not self.entier:
            self.b = flou(self.b, 1.6 * E * 2)
        x = t3(s)
        self.s = torch.cat([x[:, :3] * x[:, 3:], x[:, 3:]], 1)
        # les bords bougent, le coeur du personnage reste
        dist = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / (120 * E)
        so = np.clip(1 - dist, 0, 1)
        yy = np.linspace(0, 1, H)[:, None]
        if zone:
            xx = np.linspace(0, 1, L)[None, :]
            so = so * np.clip((np.hypot((xx - zone[0]) * L / H, yy - zone[1]) - zone[2]) / 0.25, 0, 1)
        self.so = torch.from_numpy(cv2.GaussianBlur(so.astype(np.float32), (0, 0), 22 * E)).to(D)
        g = np.random.default_rng(graine)
        self.pa = g.random((90, 6)).astype(np.float32)
        self.co = torch.tensor(couleur, device=D).float().view(1, 3, 1, 1) / 255

    def image(self, i, dur):
        if not self.pret:
            self.ouvre()
        t = i / IPS
        u = t / max(dur, 1e-3)
        v = 1 - (1 - u) ** 2 * 0.55 - 0.45 * (1 - u)          # part vite, finit lentement
        s, f, (e0, cx, cy) = self.sens, self.force, self.cadre
        w = 0.0032 * f
        vx = self.so * w * (torch.sin(GX * 7 + GY * 5 - t * 2.6) + 0.6 * torch.sin(GX * 13 - GY * 9 - t * 3.7))
        vy = self.so * w * 1.3 * torch.sin(GX * 8 - GY * 6 + t * 2.2)
        b = place(self.b, e0 + 0.10 - 0.04 * v, cx + s * (0.012 - 0.024 * v), cy)
        im = b * 0.94
        im = im + self.braises(t, 0.55, 0)
        p = place(self.s, e0 + 0.015 + 0.055 * v, cx + s * (-0.014 + 0.030 * v), cy + 0.006 * (1 - v), vx, vy)
        im = im * (1 - p[:, 3:]) + p[:, :3]
        im = im + self.braises(t, 1.0, 45)
        return lueur(im, 0.62 + 0.05 * math.sin(t * 5.1) * math.sin(t * 3.3), 0.55)

    def braises(self, t, taille, k0):
        c = np.zeros((H // 2, L // 2), np.float32)
        for x, y, v, ph, z, k in self.pa[k0:k0 + 45]:
            px = (x + 0.05 * math.sin(t * (0.6 + v) + ph * 6) + 0.05 * t * (v - 0.3)) % 1.1
            py = 1.1 - ((y + t * (0.05 + 0.16 * v)) % 1.2)
            r = (1.1 + 3.4 * z * z) * taille * E * 1.3
            f = (0.35 + 0.65 * abs(math.sin(t * (1.5 + 3 * k) + ph * 9))) * (0.5 + 0.5 * z)
            q = (int(px * L / 2 * 16), int(py * H / 2 * 16))
            cv2.circle(c, q, max(1, int(r * 16)), float(f), -1, cv2.LINE_AA, 4)
        c = torch.from_numpy(c).to(D)[None, None]
        c = c + flou(c, 5 * E) * 2.2
        return F.interpolate(c, size=(H, L), mode='bilinear', align_corners=False) * self.co * 0.85


class Decor:
    """Une peinture seule, assombrie, qui avance lentement sous des braises : le fond du logo."""

    def __init__(self, fond, couleur=(255, 180, 90), graine=0, force=0.4, cadre=(1.05, 0, 0)):
        self.a = (fond, couleur, graine, force, cadre)
        self.pret = False

    def image(self, i, dur):
        fond, couleur, graine, force, (e0, cx, cy) = self.a
        if not self.pret:
            self.b = flou(t3(grandit(fond, L, H).convert('RGB')), 3.0 * E * 2)
            self.pa = np.random.default_rng(graine).random((90, 6)).astype(np.float32)
            self.co = torch.tensor(couleur, device=D).float().view(1, 3, 1, 1) / 255
            self.s = self.so = None
            self.pret = True
        t = i / IPS
        im = place(self.b, e0 + 0.10 * t / max(dur, 1e-3), cx, cy) * force
        return im + Peinture.braises(self, t, 0.8, 0) * 0.7


class Noir:
    def image(self, i, dur=0):
        return torch.zeros(1, 3, H, L, device=D)


# ------------------------------------------------------------------ Les titres
OR = ((255, 244, 206), (240, 196, 110), (176, 116, 44))


def texte(lignes, tailles, esp=0.0, centre=True):
    """Lettres d'or avec contour sombre et halo ; renvoie (lettres, halo) a la taille de l'ecran, deja multiplies."""
    S = 2
    im = Image.new('L', (L * S // 1, int(H * 0.5) * S), 0)
    d = ImageDraw.Draw(im)
    y = 0
    pos = []
    for txt, ta in zip(lignes, tailles):
        fo = ImageFont.truetype(POLICE, int(ta * E * S))
        e = esp * ta * E * S
        l = sum(d.textlength(c, font=fo) + e for c in txt) - e
        asc, desc = fo.getmetrics()
        pos.append((txt, fo, e, l, y, asc + desc))
        y += int((asc + desc) * 1.02)
    larg = max(p[3] for p in pos)
    for txt, fo, e, l, yy, _ in pos:
        x = (im.width - l) / 2 if centre else (im.width - larg) / 2
        for c in txt:
            d.text((x, yy), c, font=fo, fill=255)
            x += d.textlength(c, font=fo) + e
    im = im.crop((0, 0, im.width, y + int(30 * S * E)))
    m = np.asarray(im.resize((im.width // S, im.height // S), Image.LANCZOS)).astype(np.float32) / 255
    h, l = m.shape
    g = np.zeros((h, l, 3), np.float32)
    k0 = 0
    for txt, fo, e, l_, yy, hh in pos:
        a0, b0 = int(yy / S), int((yy + hh) / S)
        v = np.linspace(0, 1, max(1, b0 - a0))[:, None, None]
        c0, c1, c2 = (np.array(c, np.float32) for c in OR)
        g[a0:b0] = np.where(v < 0.55, c0 + (c1 - c0) * (v / 0.55), c1 + (c2 - c1) * ((v - 0.55) / 0.45))[:h - a0]
    # biseau : la lumiere vient du haut
    fl = cv2.GaussianBlur(m, (0, 0), 1.6 * E * 2)
    bis = (np.roll(fl, 2, 0) - np.roll(fl, -2, 0)) * -1.5
    g = np.clip(g * (1 + bis[..., None]), 0, 255)
    P = lambda x: cv2.copyMakeBorder(x, 0, max(0, H - h), 0, 0, cv2.BORDER_CONSTANT)[:H]
    ombre = np.clip(cv2.GaussianBlur(m, (0, 0), 9 * E) * 1.6 + cv2.GaussianBlur(m, (0, 0), 3 * E), 0, 1)
    rgba = np.dstack([g / 255 * m[..., None], m])
    return torch.from_numpy(P(rgba)).to(D).permute(2, 0, 1)[None].float(), torch.from_numpy(P(ombre)).to(D)[None, None].float(), h / H


class Titre:
    """texte, instants (s), place : 'centre', ou x y (part de l'ecran, centre du bloc)."""

    def __init__(self, t0, t1, lignes, tailles, x=0.5, y=0.5, esp=0.02, entre=0.7, sort=0.6, ech=0.04, centre=True, voile=0.):
        self.voile = voile            # assombrit toute l'image sous les phrases
        self.t0, self.t1, self.l, self.ta, self.x, self.y, self.esp, self.entre, self.sort, self.ech, self.centre = t0, t1, lignes, tailles, x, y, esp, entre, sort, ech, centre
        self.p = None

    def pose(self, im, t):
        if self.p is None:
            self.p = texte(self.l, self.ta, self.esp, self.centre)
        m, om, h = self.p
        u = (t - self.t0) / (self.t1 - self.t0)
        a = doux(t, self.t0, self.t0 + self.entre) * (1 - doux(t, self.t1 - self.sort, self.t1))
        e = 1 + self.ech * u
        dx, dy = self.x - 0.5, self.y - h / 2
        # la grille est centree sur l'ecran : on grandit autour du centre du bloc
        dy = dy * 1.0 + (h / 2 - 0.5) * (e - 1) * -1
        q = place(m, e, dx, dy)
        w = place(om.expand(1, 4, -1, -1), e, dx, dy)[:, :1]
        # le reflet traverse les lettres une fois, a l'entree
        c = -1.3 + 2.8 * doux(t, self.t0, self.t0 + self.entre * 2.2)
        ref = torch.exp(-((GX + GY * 0.35 - c - 2 * dx) / 0.13) ** 2)
        im = im * (1 - self.voile * a) * (1 - 0.62 * a * w)
        return im * (1 - q[:, 3:] * a) + q[:, :3] * a * (1 + 1.1 * ref)


class Logo:
    def __init__(self, t0, t1, f, larg=0.5, x=0.5, y=0.42, entre=0.35):
        self.t0, self.t1, self.f, self.larg, self.x, self.y, self.entre, self.p = t0, t1, f, larg, x, y, entre, None

    def pose(self, im, t):
        if self.p is None:
            i = Image.open(self.f).convert('RGBA')
            i = i.crop(i.getbbox())
            l = int(self.larg * L)
            i = i.resize((l, int(i.height * l / i.width)), Image.LANCZOS)
            c = Image.new('RGBA', (L, H))
            c.paste(i, ((L - i.width) // 2, (H - i.height) // 2))
            x = t3(c)
            self.p = torch.cat([x[:, :3] * x[:, 3:], x[:, 3:]], 1)
            self.h = flou(x[:, 3:], 26 * E)
        d = t - self.t0
        a = doux(d, 0, self.entre)
        e = 1.0 + 0.55 * (1 - min(1, d / self.entre)) ** 3 + 0.004 * d
        q = place(self.p, e, self.x - 0.5, self.y - 0.5)
        h = place(self.h.expand(1, 4, -1, -1), e, self.x - 0.5, self.y - 0.5)[:, :1]
        c = -1.2 + 2.6 * doux(d, self.entre * 0.8, self.entre + 1.6)
        ref = torch.exp(-((GX + GY * 0.35 - c) / 0.10) ** 2) * 0.9
        hal = h * torch.tensor([1.0, 0.72, 0.34], device=D).view(1, 3, 1, 1) * (0.10 + 0.5 * math.exp(-max(0, d - self.entre) * 2.2)) * a
        im = im * (1 - 0.7 * a * h) + hal
        return im * (1 - q[:, 3:] * a) + q[:, :3] * a * (1 + ref)


# ------------------------------------------------------------------ Le montage
class Coupe:
    pass


coupes = []
t = 0.
for c in M.COUPES:
    k = Coupe()
    genre, src, dur, op = c
    k.t0, k.dur, k.op, k.src = t, dur, op, src
    k.s = Noir() if genre == 'noir' else Decor(*M.DECORS[src]) if genre == 'decor' else Film(src, op.get('de', 0), op.get('vitesse', 1)) if genre == 'plan' else Peinture(*M.PEINTURES[src])
    k.g = genre
    coupes.append(k)
    t += dur
TOTAL = t
titres = [Titre(**x) for x in M.TITRES] + [Logo(**x) for x in M.LOGOS]
FIN = o.a or TOTAL
print('%d coupes, %.3f s' % (len(coupes), TOTAL), flush=True)
r0 = torch.Generator(device=D)
VIG = (1 - 0.30 * ((GX ** 2 * 0.9 + GY ** 2 * 0.8) ** 1.3).clamp(0, 1.4))[None, None]
TB = torch.tensor([0.985, 1.0, 1.035], device=D).view(1, 3, 1, 1)
HB = torch.tensor([1.025, 1.0, 0.965], device=D).view(1, 3, 1, 1)


def vue(k, i):
    if k.g == 'plan':
        im = k.s.image(i)
        z0, z1 = k.op.get('zoom', (1, 1))
        cho = k.op.get('choc', 0) * math.exp(-i / IPS * 7)
        e = z0 + (z1 - z0) * min(1, i / IPS / k.dur) + 0.10 * cho
        if e != 1 or 'dec' in k.op:
            im = place(im, e, *k.op.get('dec', (0, 0)))
        if 'expo' in k.op:
            im = im * k.op['expo']
        return im
    return k.s.image(i, k.dur)


def image(n):
    t = n / IPS
    j = next(j for j in range(len(coupes) - 1, -1, -1) if t >= coupes[j].t0 - 1e-6)
    k = coupes[j]
    i = int(round((t - k.t0) * IPS))
    im = vue(k, i)
    f = k.op.get('fondu', 0)
    if f and t < k.t0 + f and j:
        q = coupes[j - 1]
        im = im * doux(t, k.t0, k.t0 + f) + vue(q, int(round((t - q.t0) * IPS))) * (1 - doux(t, k.t0, k.t0 + f))
    for x in coupes[:max(0, j - 1)] + ([coupes[j - 1]] if j and t >= k.t0 + f else []):
        if x.g == 'plan' and x.s.p:
            x.s.ferme()
            x.s.p = None
            x.s.im = None
        elif x.g in ('peinture', 'decor') and x.s.pret:
            x.s.b = x.s.s = x.s.so = None
            x.s.pret = False
    e = k.op.get('eclair', 0)
    if e:
        v = e * math.exp(-(t - k.t0) * 9)
        im = im + v * torch.tensor([1.0, 0.86, 0.62], device=D).view(1, 3, 1, 1)
    # etalonnage : ombres froides, lumieres chaudes, un peu de contraste
    y = im.mean(1, keepdim=True).clamp(0, 1)
    im = im * (TB * (1 - y) + HB * y)
    im = im.clamp(min=0)
    im = im * VIG
    no = M.NOIR(t)
    if no < 1:
        im = im * no
    b = M.BANDES(t)
    if b > 0:
        h = int(round(b * (H - L / 2.39) / 2))
        if h:
            im[:, :, :h] = 0
            im[:, :, H - h:] = 0
    for x in titres:
        if x.t0 <= t < x.t1:
            im = x.pose(im, t)
    g = torch.randn(1, 1, H, L, device=D, generator=r0) * (1.6 / 255)
    im = (im + g * (0.4 + 0.6 * no)).clamp(0, 1)
    return (im[0].permute(1, 2, 0) * 255 + 0.5).to(torch.uint8)


n0, n1 = int(round(o.de * IPS)), int(round(FIN * IPS))
qual = ['-c:v', 'h264_nvenc', '-preset', 'p4', '-cq', '26'] if o.essai else ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-profile:v', 'high', '-level', '5.2', '-x264-params', 'keyint=120:bframes=3:aq-mode=3', '-maxrate', '90M', '-bufsize', '120M']
son = ['-ss', '%.4f' % o.de, '-t', '%.4f' % (FIN - o.de), '-i', M.MUSIQUE] if M.MUSIQUE else []
p = subprocess.Popen([FFMPEG, '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (L, H), '-r', str(IPS), '-i', '-'] + son + ['-map', '0:v'] + (['-map', '1:a', '-c:a', 'aac', '-b:a', '320k'] if son else []) +
                     ['-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'] + qual + ['-movflags', '+faststart', o.sortie], stdin=subprocess.PIPE)
q = queue.Queue(16)


def ecrit():
    while True:
        b = q.get()
        if b is None:
            break
        p.stdin.write(b)


th = threading.Thread(target=ecrit)
th.start()
t0 = time.time()
r0.manual_seed(7)
try:
    for n in range(n0, n1):
        q.put(image(n).cpu().numpy().tobytes())
        if n % (IPS * 10) == 0:
            print('%.0f s  (%.0f images/s)' % (n / IPS, (n - n0 + 1) / (time.time() - t0)), flush=True)
except BaseException:
    import traceback
    traceback.print_exc()
    sys.stdout.flush()
    p.kill()
    os._exit(1)
q.put(None)
th.join()
p.stdin.close()
p.wait()
for k in coupes:
    if k.g == 'plan' and k.s.p:
        k.s.ferme()
print('fini en %.0f s : %s' % (time.time() - t0, o.sortie))
os._exit(0)
