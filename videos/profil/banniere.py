"""Bannière de profil TikTok (rectangulaire) : la mairie loufoque avec une banderole « C'EST NOTRE PROJET ! »."""
import sys, os, math, random
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "brigade-du-chill", "blender")
sys.path.insert(0, LIB)
import bpy
import lib as L
from lib import box, cyl, sphere, plane, text, camera

OUT = sys.argv[sys.argv.index("--") + 1]
W, H = int(sys.argv[sys.argv.index("--") + 2]), int(sys.argv[sys.argv.index("--") + 3])
sc = L.reset(sky="#7fd1ff")
L.sun(2.6, rot=(55, 0, 25))
plane("sol", (80, 80), (0, 0, 0), color="#7cc463")
box("parvis", (16, 6, 0.1), (0, 3, 0.05), "#e7b9a8", bevel=0)
# façade
box("mairie", (12, 2, 6.5), (0, 8, 3.25), "#f0d9a8", bevel=0.05)
box("fronton", (12.4, 2.4, 0.8), (0, 7.8, 6.6), "#e2c48a", bevel=0.05)
L.cone("triangle", 3.2, 1.4, (0, 7.0, 7.5), "#e2c48a", verts=3, rot=(math.radians(90), 0, 0))
for i in range(6):
    cyl("col", 0.3, 5, (-5 + i * 2, 6.8, 2.6), "#fbf1dc", verts=14)
box("enseigne", (4.2, 0.1, 0.9), (0, 6.55, 6.6), "#c8102e", bevel=0.03)
text("t_mairie", "MAIRIE", (0, 6.45, 6.6), size=0.7, color="#ffffff")
cyl("horloge", 0.5, 0.1, (0, 6.5, 7.65), "#ffffff", verts=24, rot=(math.radians(90), 0, 0))
# banderole en tissu tendue entre deux colonnes, légèrement ondulée
for k in range(12):
    x = -5.5 + k * 1.0 + 0.5
    sag = 0.1 * math.sin(k / 11 * math.pi)
    box("banderole", (1.02, 0.06, 1.6), (x, 6.2, 4.2 - sag), "#ffffff", bevel=0.01,
        rot=(math.radians(3 * math.sin(k * 1.3)), 0, 0))
for x in (-5.55, 5.55):
    cyl("corde", 0.02, 0.6, (x, 6.25, 5.1), "#8d6e63", verts=6)
text("slogan", "C'EST NOTRE PROJET !", (0, 6.1, 4.15), size=0.95, color="#c8102e")
# drapeaux tricolores sur le toit
for sx in (-4.5, 4.5):
    cyl("mat", 0.04, 1.8, (sx, 7.2, 7.9), "#b0bec5", verts=8)
    for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
        box("drapeau", (0.3, 0.03, 0.6), (sx + 0.15 + k * 0.3, 7.2, 8.45), col, bevel=0)
# palmiers et maisons colorées sur les côtés
for sx in (-7.5, 7.5):
    cyl("tronc", 0.16, 4.2, (sx, 5.5, 2.1), "#8a5a35", verts=8)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        box("palme", (0.3, 1.8, 0.06), (sx + 0.8 * math.cos(a), 5.5 + 0.8 * math.sin(a), 4.1), "#2f9e44",
            bevel=0.02, rot=(math.radians(-25), 0, a + math.pi / 2))
cols = ["#e53935", "#1e88e5", "#43a047", "#fb8c00", "#8e24aa", "#00acc1", "#f06292", "#fdd835"]
r = random.Random(5)
for side in (-1, 1):
    for i in range(6):
        x = side * (9.5 + i * 1.6); h = r.uniform(3, 6.5)
        box("maison", (1.5, 2, h), (x, 8.5 + r.uniform(-0.5, 0.5), h / 2), cols[(i + (side > 0) * 3) % 8], bevel=0.06)
        L.cone("toit", 1.15, 1.0, (x, 8.5, h + 0.5), "#3e2723", verts=4, rot=(0, 0, math.pi / 4))
        for k in range(int(h // 1.3)):
            box("fen", (0.4, 0.05, 0.4), (x, 7.45, 1.0 + k * 1.2), "#fff59d", bevel=0.01)
L.bunting((-14, 4, 2.9), (-6.5, 4, 2.9), n=8, z=2.9)
L.bunting((6.5, 4, 2.9), (14, 4, 2.9), n=8, z=2.9)
camera((0, -14.0, 4.6), (0, 6.5, 4.6), lens=32)
sc.eevee.taa_render_samples = 32
L.setup_render(sc, W, H, 1, OUT)
sc.render.filepath = os.path.join(OUT, f"banniere_{W}x{H}.png")
bpy.ops.render.render(write_still=True)
