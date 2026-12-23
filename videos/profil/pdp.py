"""Photo de profil TikTok « ville loufoque » : mascotte-maire en blocs devant une mini-ville. Carré 1080, centré pour le rognage rond."""
import sys, os, math, random
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brigade-du-chill", "blender")
sys.path.insert(0, LIB)
import bpy
import lib as L
from lib import Char, box, cyl, sphere, plane, text, camera

OUT = sys.argv[sys.argv.index("--") + 1]
VAR = sys.argv[sys.argv.index("--") + 2]
sc = L.reset(sky={"a": "#ffd23f", "b": "#7fd1ff", "c": "#ff7eb6"}[VAR])
L.sun(2.6, rot=(55, 0, 25))
# sol + mini-ville colorée en arc derrière
plane("sol", (40, 40), (0, 0, 0), color="#7cc463")
r = random.Random(3)
cols = ["#e53935", "#1e88e5", "#43a047", "#fb8c00", "#8e24aa", "#00acc1", "#f06292", "#fdd835"]
for i in range(11):
    a = math.radians(-75 + i * 15)
    x, y = 5.2 * math.sin(a), 4.5 + 2.2 * math.cos(a)
    h = r.uniform(2.2, 4.8)
    box("maison", (1.3, 1.3, h), (x, y, h / 2), cols[i % len(cols)], bevel=0.06, rot=(0, 0, a))
    L.cone("toit", 1.0, 0.9, (x, y, h + 0.45), "#3e2723", verts=4, rot=(0, 0, a + math.pi / 4))
    for k in range(int(h // 1.1)):
        box("fen", (0.35, 0.05, 0.35), (x - 0.66 * math.sin(a) * 0 + 0.0, y - 0.66, 0.8 + k * 1.0), "#fff59d", bevel=0.01, rot=(0, 0, a))
# caricature « président » : costume marine, chemise blanche, cravate, au pupitre, il crie en meeting
c = Char("pres", (0, 0.6, 0), skin="#f1c9a5", shirt="#1b2a4a", pants="#1b2a4a", shoes="#111111",
         hair="#4a3c33", hair_style="short", faces=("pres_yell",))
x, y = 0, 0.6
box("chemise", (0.34, 0.05, 0.7), (x, y - 0.265, 1.33), "#ffffff", bevel=0.01, parent=c.hips)
box("cravate", (0.12, 0.06, 0.6), (x, y - 0.29, 1.3), "#24345e", bevel=0.01, parent=c.hips)
for sg in (-1, 1):
    box("revers", (0.12, 0.05, 0.6), (x + sg * 0.22, y - 0.28, 1.4), "#22345c", bevel=0.01, parent=c.hips, rot=(0, math.radians(sg * 12), 0))
    box("oreille", (0.08, 0.2, 0.26), (x + sg * 0.42, y, 2.08), "#e8b893", bevel=0.03, parent=c.head)
c.pose(1, arms=(-165, -165), arms_side=(35, 35), head=(8, 0, 4))
# pupitre + micro + drapeaux
box("pupitre", (1.4, 0.7, 1.1), (0, -0.1, 0.55), "#1b2a4a", bevel=0.05)
box("plaque", (0.9, 0.03, 0.45), (0, -0.47, 0.75), "#f2c230", bevel=0.02)
text("plaque_t", "LE MAIRE", (0, -0.5, 0.75), size=0.16, color="#1b2a4a")
cyl("pied_micro", 0.02, 0.6, (0, -0.15, 1.35), "#222222", verts=8, rot=(math.radians(25), 0, 0))
sphere("micro", 0.07, (0, -0.28, 1.62), "#222222", seg=10)
for sx in (-1.6, 1.6):
    cyl("hampe", 0.03, 3.2, (sx, 1.4, 1.6), "#b0bec5", verts=8)
    for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
        box("drap", (0.03, 0.45, 0.9), (sx, 1.18 + k * 0.45 - 0.45, 2.7), col, bevel=0)
# bulle
box("bulle", (2.3, 0.08, 1.0), (0, 0.4, 3.55), "#ffffff", bevel=0.25)
L.cone("pointe", 0.18, 0.4, (0.35, 0.4, 2.95), "#ffffff", verts=3, rot=(math.radians(90), 0, 0))
text("bulle_t", "C'EST NOTRE", (0, 0.33, 3.72), size=0.3, color="#1b2a4a")
text("bulle_t2", "VILLE !!!", (0, 0.33, 3.33), size=0.38, color="#c8102e")
# confettis
for i in range(40):
    box("conf", (0.09, 0.02, 0.14), (r.uniform(-2.6, 2.6), r.uniform(-1, 2), r.uniform(0.5, 4.2)), r.choice(cols),
        bevel=0, rot=(r.uniform(0, 6), r.uniform(0, 6), 0))
camera((0, -3.3, 2.4), (0, 0.6, 2.55), lens=36)
sc.eevee.taa_render_samples = 32
L.setup_render(sc, 1080, 1080, 1, OUT)
sc.render.filepath = os.path.join(OUT, f"pdp_{VAR}.png")
bpy.ops.render.render(write_still=True)
