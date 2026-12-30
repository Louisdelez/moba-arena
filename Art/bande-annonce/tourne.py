# Filme les plans du decoupage dans la copie de tournage du jeu, sans fenetre : une video par plan dans D:\Film\plans
#   python tourne.py <decoupage.txt> [noms+de+plans | prefixe*] [--essai] [--sortie dossier]
import argparse
import os
import shutil
import subprocess
import sys
import time

UE = r'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
PROJET = r'D:\Film\MobaArena\MobaArena.uproject'
FFMPEG = r'D:\Programmes\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe'
REGLAGES = r'D:\Film\MobaArena\Saved\GameUserSettings.ini'
PAUSE = r'E:\Moba Arena\Saved\Art\pause_gpu.txt'
CARTE = '/Game/Moba/Maps/BoisTordu'

a = argparse.ArgumentParser()
a.add_argument('decoupage')
a.add_argument('plans', nargs='?', default='')
a.add_argument('--essai', action='store_true', help='petite image, rapide')
a.add_argument('--sortie', default=r'D:\Film\plans')
a.add_argument('--equipe', default='0+1+5+3+2+4')
a.add_argument('--delai', type=int, default=0, help='arret force au bout de n secondes')
a.add_argument('--mesure', action='store_true', help='releve des mouvements dans un .csv')
a.add_argument('--reel', action='store_true', help='joue les plans en temps reel, sans filmer, pour comparer')
o = a.parse_args()
os.makedirs(o.sortie, exist_ok=True)
os.makedirs(r'D:\Film\journaux', exist_ok=True)
nom = 'film_%s' % time.strftime('%H%M%S')
journal = r'D:\Film\journaux\%s.txt' % nom
ini = r'D:\Film\journaux\%s.ini' % nom
shutil.copy(REGLAGES, ini)
l, h = (1280, 720) if o.essai else (2560, 1440)
c = [UE, PROJET, CARTE, '-game', '-windowed', '-ResX=%d' % l, '-ResY=%d' % h, '-ForceRes', '-RenderOffScreen', '-unattended', '-nosplash', '-nosound', '-MobaHero=0', '-MobaEquipe=' + o.equipe,
     '-MobaQualite=4', '-MobaOut=' + o.sortie, '-abslog=' + journal, '-GameUserSettingsINI=' + ini, '-MobaFilm=' + os.path.abspath(o.decoupage), '-MobaFilmSortie=' + o.sortie.replace('\\', '/'), '-MobaFilmFfmpeg=' + FFMPEG]
if o.plans:
    c.append('-MobaFilmPlans=' + o.plans)
c += ['-MobaFilmMesure'] * (o.mesure or o.reel) + ['-MobaFilmReel'] * o.reel
open(PAUSE, 'w').close()
t = time.time()
try:
    p = subprocess.Popen(c)
    while p.poll() is None:
        time.sleep(1)
        if o.delai and time.time() - t > o.delai:
            p.kill()
            print('ARRET FORCE')
finally:
    if os.path.exists(PAUSE):
        os.remove(PAUSE)
print('%.0f s, code %s, %s' % (time.time() - t, p.returncode, journal))
for li in open(journal, encoding='utf-8-sig', errors='replace'):
    if 'FILM' in li or 'Fatal' in li or 'Assertion' in li:
        print(li.strip()[30:230])
