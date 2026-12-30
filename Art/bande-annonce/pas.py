# Images d'un plan a intervalle serre : python pas.py sortie.jpg colonnes largeur video debut fin nombre
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FFMPEG = r'D:\Programmes\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
sortie, col, l, f, a, b, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], float(sys.argv[5]), float(sys.argv[6]), int(sys.argv[7])
h = l * 9 // 16
ips = n / (b - a)
d = subprocess.run([FFMPEG, '-v', 'error', '-ss', '%.3f' % a, '-t', '%.3f' % (b - a), '-i', f, '-vf', 'fps=%f,scale=%d:%d:flags=area' % (ips, l, h), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
v = np.frombuffer(d, np.uint8)
v = v[:len(v) // (l * h * 3) * (l * h * 3)].reshape(-1, h, l, 3)
P = Image.new('RGB', (col * (l + 4), (len(v) + col - 1) // col * (h + 4)), (40, 40, 40))
fo = ImageFont.truetype('arial.ttf', max(12, l // 26))
for i, x in enumerate(v):
    x = Image.fromarray(x)
    ImageDraw.Draw(x).text((6, 4), '%.2f' % (a + i / ips), font=fo, fill=(255, 230, 120), stroke_width=2, stroke_fill=(0, 0, 0))
    P.paste(x, (i % col * (l + 4), i // col * (h + 4)))
P.save(sortie, quality=90)
print(P.size, len(v))
