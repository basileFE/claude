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
# mascotte : le maire loufoque
c = Char("maire", (0, 0.6, 0), skin="#f3c9a0", shirt="#ff5a36", pants="#2b3a67", shoes="#111111",
         hair="#6d3fd1", hair_style="spiky", faces=("wink_grin_pdp",) if False else ("happy",))
# écharpe tricolore
for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
    box("sash", (0.16, 0.56, 0.95), (-0.12 + k * 0.1, 0.6, 1.33), col, bevel=0.01, parent=c.hips, rot=(0, math.radians(-35), 0))
# haut-de-forme doré penché
cyl("chap", 0.42, 0.7, (0.05, 0.6, 2.85), "#f2c230", verts=20, parent=c.head)
cyl("bord", 0.62, 0.06, (0.05, 0.6, 2.5), "#f2c230", verts=20, parent=c.head)
cyl("ruban", 0.43, 0.12, (0.05, 0.6, 2.6), "#c8102e", verts=20, parent=c.head)
c.head.rotation_euler = (0, math.radians(-10), math.radians(-8))
c.pose(1, arms=(-150, 10), arms_side=(25, -10), head=(0, -10, -8))
# grosse clé de la ville dans la main levée
key = L.empty("cle", (-0.6, 0.6, 2.4), c.armL)
cyl("anneau", 0.22, 0.08, (-0.6, 0.6, 2.85), "#f2c230", verts=16, rot=(math.radians(90), 0, 0), parent=key)
box("tige", (0.08, 0.08, 0.7), (-0.6, 0.6, 2.35), "#f2c230", bevel=0.02, parent=key)
box("dent", (0.2, 0.08, 0.08), (-0.5, 0.6, 2.05), "#f2c230", bevel=0.01, parent=key)
# confettis
for i in range(40):
    box("conf", (0.09, 0.02, 0.14), (r.uniform(-2.6, 2.6), r.uniform(-1, 2), r.uniform(0.5, 4.2)), r.choice(cols),
        bevel=0, rot=(r.uniform(0, 6), r.uniform(0, 6), 0))
camera((0.15, -2.9, 2.15), (0.05, 0.6, 1.95), lens=36)
sc.eevee.taa_render_samples = 32
L.setup_render(sc, 1080, 1080, 1, OUT)
sc.render.filepath = os.path.join(OUT, f"pdp_{VAR}.png")
bpy.ops.render.render(write_still=True)
