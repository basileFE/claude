#!/usr/bin/env python3
"""Graphiques animés de la vidéo 2 (03.mp4, 03b.mp4, 04.mp4).

Usage : python outils/graphiques.py <image_de_fond> <dossier_visuels>     (dépend de Pillow)
L'animation dure quelques secondes puis reste figée (clip de 30 s).
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

L, H, FPS = 1080, 1920, 30
ROUGE, VERT, GRIS = "#E53935", "#43A047", "#39415A"
P = lambda t: ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", t)
FOND = None


def adouci(t, a, b):
    x = min(1, max(0, (t - a) / (b - a)))
    return 1 - (1 - x) ** 3

def texte(d, x, y, t, taille, coul="white", ancre="mm"):
    d.text((x, y), t, font=P(taille), fill=coul, anchor=ancre, stroke_width=max(3, taille // 16), stroke_fill="black")

def barres(d, t):
    bas, haut = 1190, 780
    k, r = adouci(t, .3, 1.2), adouci(t, 2, 6)
    hb, hr = 18 / 477 * haut * k, haut * r       # hauteurs proportionnelles aux montants
    d.line((130, bas, 950, bas), fill="white", width=5)
    d.rectangle((210, bas - max(hb, 4), 450, bas - 3), fill=ROUGE)
    texte(d, 330, bas - hb - 55, f"{round(18 * k)} M$", 78, ROUGE); texte(d, 330, bas + 48, "Budget", 50)
    if t > 1.6:
        texte(d, 750, bas + 48, "Recettes", 50)
        if r: d.rounded_rectangle((630, bas - max(hr, 24), 870, bas - 3), 18, fill=VERT, corners=(True, True, False, False))
        texte(d, 750, bas - hr - 60, f"{round(477 * r)} M$", 96, VERT)

def semaines(d, t):
    texte(d, 540, 400, "N° 1", 170, VERT)
    n = min(12, int(max(0, t - .3) / .28))
    for i in range(12):
        x, y = 165 + i % 4 * 195, 560 + i // 4 * 185
        d.rounded_rectangle((x, y, x + 165, y + 155), 26, fill=VERT if i < n else GRIS)
        texte(d, x + 82, y + 78, str(i + 1), 70)
    texte(d, 540, 1175, "week-ends de suite", 64)

def fois(d, t):
    r = adouci(t, .3, 2.2)
    texte(d, 540, 800, f"x{1 + round(25 * r)}", int(300 + 90 * r), VERT)
    texte(d, 540, 1080, "18 M$ → 477 M$", 72)

def clip(nom, fn, duree, sortie):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{H}", "-r", str(FPS), "-i", "-",
                           "-vf", f"tpad=stop_mode=clone:stop_duration={30 - duree}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16",
                           "-pix_fmt", "yuv420p", str(sortie / nom)], stdin=subprocess.PIPE)
    for i in range(int(duree * FPS)):
        im = FOND.copy(); fn(ImageDraw.Draw(im), i / FPS); ff.stdin.write(im.tobytes())
    ff.stdin.close()
    if ff.wait(): sys.exit("Échec ffmpeg")

if __name__ == "__main__":
    fond, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    FOND = ImageEnhance.Brightness(Image.open(fond).convert("RGB").resize((L, H)).filter(ImageFilter.GaussianBlur(28))).enhance(.45)
    clip("03.mp4", barres, 6.5, sortie); clip("03b.mp4", semaines, 4.2, sortie); clip("04.mp4", fois, 2.6, sortie)
