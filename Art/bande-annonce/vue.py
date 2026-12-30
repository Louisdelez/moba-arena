# Planche contact de plans filmes : python vue.py sortie.jpg colonnes largeur images_par_plan video [video...]
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r'D:\Programmes\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
FFPROBE = FFMPEG.replace('ffmpeg.exe', 'ffprobe.exe')


def duree(f):
    r = subprocess.run([FFPROBE, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.strip()
    return float(r) if r and r != 'N/A' else 0


def image(f, t, l):
    h = l * 9 // 16
    d = subprocess.run([FFMPEG, '-v', 'error', '-ss', '%.3f' % t, '-i', f, '-frames:v', '1', '-vf', 'scale=%d:%d:flags=area' % (l, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(d, np.uint8).reshape(h, l, 3)) if len(d) == l * h * 3 else Image.new('RGB', (l, h), (90, 0, 60))


sortie, col, l, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
fs = [f for m in sys.argv[5:] for f in sorted(glob.glob(m))]
job = []
for f in fs:
    d = duree(f)
    for i in range(n):
        t = max(0, d * (i + 0.5) / n if n > 1 else d * 0.5)
        job.append((f, t))
with ThreadPoolExecutor(4) as p:
    im = list(p.map(lambda j: image(j[0], j[1], l), job))
h = l * 9 // 16
P = Image.new('RGB', (col * (l + 4), (len(im) + col - 1) // col * (h + 4)), (40, 40, 40))
fo = ImageFont.truetype('arial.ttf', max(12, l // 32))
for i, (x, (f, t)) in enumerate(zip(im, job)):
    d = ImageDraw.Draw(x)
    d.text((6, 4), '%s %.1f' % (os.path.splitext(os.path.basename(f))[0], t), font=fo, fill=(255, 230, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    P.paste(x, (i % col * (l + 4), i // col * (h + 4)))
P.save(sortie, quality=90)
print(P.size, len(im))
