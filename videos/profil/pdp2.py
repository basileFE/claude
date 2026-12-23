"""Photo de profil TikTok « ville loufoque » : mascotte-maire en blocs devant une mini-ville. Carré 1080, centré pour le rognage rond."""
import sys, os, math, random
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brigade-du-chill", "blender")
sys.path.insert(0, LIB)
import bpy
import lib as L
from lib import Char, box, cyl, sphere, plane, text, camera

OUT = sys.argv[sys.argv.index("--") + 1]
VAR = sys.argv[sys.argv.index("--") + 2]
sc = L.reset(sky="#7fd1ff")
L.sun(2.6, rot=(55, 0, 25))
if VAR != "pdp": plane("sol", (40, 40), (0, 0, 0), color= "#2b3a67" if VAR in ("scene", "bleu") else "#e7b9a8")
if VAR == "pdp":
    sc.render.film_transparent = True  # fond blanc ajouté au montage
elif VAR == "bleu":
    # fond bleu uni, bannière MAIRIE + slogan
    box("fond", (12, 0.2, 9), (0, 3.0, 4), "#2f6bff", bevel=0)
    box("banniere", (3.4, 0.1, 0.8), (0, 2.85, 4.25), "#e0202e", bevel=0.03)
    text("t_mairie", "MAIRIE", (0, 2.78, 4.25), size=0.56, color="#ffffff")
    text("slog", "C'EST NOTRE PROJET !", (0, 2.85, 3.55), size=0.34, color="#ffffff")
elif VAR == "scene":
    # fond de scène de meeting : grand panneau bleu, texte blanc et rouge, projecteurs
    box("fond", (9, 0.2, 6), (0, 3.0, 3), "#1e3a8a", bevel=0)
    text("slog1", "C'EST NOTRE", (0, 2.85, 4.12), size=0.5, color="#ffffff")
    text("slog2", "PROJET !", (0, 2.85, 3.55), size=0.62, color="#ff3b3b")
    for sx in (-3.5, 3.5):
        L.point_light((sx, 1.0, 4.5), 900, "#fff2c0", 0.8)
    for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
        box("bande", (3.0, 0.05, 0.25), (-1.5 + k * 1.5, 2.88, 1.5), col, bevel=0)
else:
    # façade de mairie
    box("mairie", (9, 0.6, 6), (0, 3.2, 3), "#f0d9a8", bevel=0.03)
    for i in range(5):
        cyl("col", 0.22, 4.2, (-3.2 + i * 1.6, 2.7, 2.1), "#fbf1dc", verts=14)
    box("banniere", (3.6, 0.1, 0.9), (0, 2.2, 3.85), "#c8102e", bevel=0.02)
    text("t_mairie", "MAIRIE", (0, 2.13, 3.85), size=0.6, color="#ffffff")
    for sx in (-2.6, 2.6):
        for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
            box("drapeau", (0.3, 0.03, 0.9), (sx - 0.3 + k * 0.3, 2.6, 4.6), col, bevel=0)
r = random.Random(3)
cols = ["#e53935", "#1e88e5", "#43a047", "#fb8c00", "#8e24aa", "#00acc1", "#f06292", "#fdd835"]
# caricature « président » : costume marine, chemise blanche, cravate, au pupitre, il crie en meeting
c = Char("pres", (0, 0.6, 0), skin="#f1c9a5", shirt="#1b2a4a", pants="#1b2a4a", shoes="#111111",
         hair="#4a3c33", hair_style="short", faces=("pres_yell",))
x, y = 0, 0.6
box("chemise", (0.34, 0.05, 0.7), (x, y - 0.265, 1.33), "#ffffff", bevel=0.01, parent=c.hips)
box("cravate", (0.12, 0.06, 0.6), (x, y - 0.29, 1.3), "#24345e", bevel=0.01, parent=c.hips)
for sg in (-1, 1):
    box("revers", (0.12, 0.05, 0.6), (x + sg * 0.22, y - 0.28, 1.4), "#22345c", bevel=0.01, parent=c.hips, rot=(0, math.radians(sg * 12), 0))
    box("oreille", (0.08, 0.2, 0.26), (x + sg * 0.42, y, 2.08), "#e8b893", bevel=0.03, parent=c.head)
c.pose(1, arms=(-150, -150), arms_side=(30, 30), head=(6, 0, 4))
# pupitre + micro + drapeaux
if VAR != "pdp": box("pupitre", (1.4, 0.7, 1.1), (0, -0.1, 0.55), "#1b2a4a", bevel=0.05)
if VAR != "pdp": box("plaque", (0.9, 0.03, 0.45), (0, -0.47, 0.75), "#f2c230", bevel=0.02)
if VAR != "pdp": text("plaque_t", "LE MAIRE", (0, -0.5, 0.75), size=0.16, color="#1b2a4a")
if VAR != "pdp": cyl("pied_micro", 0.02, 0.6, (0, -0.15, 1.35), "#222222", verts=8, rot=(math.radians(25), 0, 0))
if VAR != "pdp": sphere("micro", 0.07, (0, -0.28, 1.62), "#222222", seg=10)
for sx in (() if VAR in ("bleu", "pdp") else (-1.6, 1.6)):
    cyl("hampe", 0.03, 3.2, (sx, 1.4, 1.6), "#b0bec5", verts=8)
    for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
        box("drap", (0.03, 0.45, 0.9), (sx, 1.18 + k * 0.45 - 0.45, 2.7), col, bevel=0)
# bulle


# confettis
for i in range(0 if VAR == "pdp" else 40):
    box("conf", (0.09, 0.02, 0.14), (r.uniform(-2.6, 2.6), r.uniform(-1, 2), r.uniform(0.5, 3.0 if VAR == "bleu" else 4.2)), r.choice(cols),
        bevel=0, rot=(r.uniform(0, 6), r.uniform(0, 6), 0))
camera((0, -2.1, 2.45), (0, 0.6, 2.45), lens=34) if VAR not in ("bleu", "pdp") else camera((0, -2.2, 2.0), (0, 0.6, 2.0), lens=34)
sc.eevee.taa_render_samples = 32
L.setup_render(sc, 1080, 1080, 1, OUT)
sc.render.filepath = os.path.join(OUT, f"pdp_{VAR}.png")
sc.render.image_settings.color_mode = "RGBA"
bpy.ops.render.render(write_still=True)
