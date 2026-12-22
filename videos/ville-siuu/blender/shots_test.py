"""Test du personnage « Ronaldo » (caricature en blocs, sans logo de club ni de marque).

xvfb-run -a blender -b -P shots_test.py -- SHOT OUT_DIR [still_frame]
"""
import sys, os, math
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "brigade-du-chill", "blender")
sys.path.insert(0, LIB)
import bpy
import lib as L
from lib import Char, box, cyl, sphere, plane, text, camera, cam_move

L.FPS = 24; FPS = 24
argv = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = argv[0], argv[1]
STILL = int(argv[2]) if len(argv) > 2 else None
GOLD = "#f2c230"


def ronaldo(loc, rot=0, faces=("rona_grin", "rona_siuu", "rona_wink")):
    c = Char("rona", loc, rot_z=rot, skin="#c98552", shirt="#d0102a", pants="#1f7a3a",
             shoes="#ff7a1a", hair="#1e120c", hair_style="quiff", faces=faces)
    for o in bpy.data.objects:  # gel : cheveux brillants
        if o.name.startswith("rona_top") or o.name.startswith("rona_quiff"):
            m = L.mat("#1e120c", rough=0.22, name="gel", unique=True); o.data.materials.clear(); o.data.materials.append(m)
    x, y, z = loc
    # col vert + numéro 7 (dos et poitrine), aucun logo
    box("rona_collar", (0.5, 0.06, 0.09), (x, y - 0.25, z + 1.63), "#1f7a3a", bevel=0.02, parent=c.hips)
    text("rona_7f", "7", (x + 0.2, y - 0.275, z + 1.38), size=0.26, color="#ffffff", parent=c.hips)
    text("rona_7b", "7", (x, y + 0.275, z + 1.28), size=0.55, color="#ffffff", parent=c.hips,
         rot=(math.radians(90), 0, math.radians(180)))
    return c


def siuu(c, f0):
    """Course, saut avec demi-tour, réception jambes écartées bras vers le bas : SIUUU."""
    R = c.root
    z0 = R.location.z; r0 = R.rotation_euler[2]
    c.set_face("rona_grin", 1)
    c.pose(f0, arms=(-20, 20), legs=(15, -15))
    # impulsion
    c.pose(f0 + 6, arms=(-60, -60), legs=(25, 25), hips_z=-0.15)
    R.location.z = z0; R.keyframe_insert("location", frame=f0 + 6)
    R.rotation_euler[2] = r0; R.keyframe_insert("rotation_euler", frame=f0 + 6)
    # en l'air + demi-tour
    c.set_face("rona_siuu", f0 + 9)
    c.pose(f0 + 14, arms=(0, 0), legs=(-10, -10), arms_side=(20, 20))
    R.location.z = z0 + 1.4; R.keyframe_insert("location", frame=f0 + 14)
    R.rotation_euler[2] = r0 + math.pi; R.keyframe_insert("rotation_euler", frame=f0 + 14)
    # réception : jambes écartées, bras tendus vers le bas et l'arrière
    R.location.z = z0; R.keyframe_insert("location", frame=f0 + 21)
    R.rotation_euler[2] = r0 + 2 * math.pi; R.keyframe_insert("rotation_euler", frame=f0 + 21)
    c.pose(f0 + 21, arms=(25, 25), arms_side=(-35, -35), hips_z=-0.12)
    for leg, a in ((c.legL, 22), (c.legR, -22)):
        leg.rotation_euler = (0, math.radians(a), 0); leg.keyframe_insert("rotation_euler", frame=f0 + 21)
    # tient la pose
    c.pose(f0 + 40, arms=(28, 28), arms_side=(-38, -38), hips_z=-0.12)
    for leg, a in ((c.legL, 22), (c.legR, -22)):
        leg.rotation_euler = (0, math.radians(a), 0); leg.keyframe_insert("rotation_euler", frame=f0 + 40)


def ball(loc):
    sphere("ball", 0.22, loc, "#ffffff", seg=12)
    for i in range(5):
        a = i / 5 * 2 * math.pi
        sphere("patch", 0.07, (loc[0] + 0.19 * math.cos(a), loc[1] + 0.19 * math.sin(a), loc[2] + 0.08), "#222222", seg=6)


def mairie_set():
    L.ground("#7cc463")
    box("parvis", (16, 10, 0.1), (0, 4, 0.05), "#e7b9a8", bevel=0)
    for i in range(8):
        for j in range(5):
            if (i + j) % 2: box("dalle", (2, 2, 0.02), (-7 + i * 2, 0 + j * 2, 0.11), "#d99f8b", bevel=0)
    box("mairie", (12, 2, 6.5), (0, 8, 3.25), "#f0d9a8", bevel=0.05)
    for i in range(6):
        cyl("col", 0.3, 5, (-5 + i * 2, 6.8, 2.6), "#fbf1dc", verts=14)
    box("fronton", (12.4, 2.4, 0.8), (0, 7.8, 6.6), "#e2c48a", bevel=0.05)
    for sx in (-4.5, 4.5):  # palmiers
        cyl("tronc", 0.16, 4.2, (sx * 1.45, 5.5, 2.1), "#8a5a35", verts=8)
        for k in range(6):
            a = k / 6 * 2 * math.pi
            box("palme", (0.3, 1.8, 0.06), (sx * 1.45 + 0.8 * math.cos(a), 5.5 + 0.8 * math.sin(a), 4.1), "#2f9e44",
                bevel=0.02, rot=(math.radians(-25), 0, a + math.pi / 2))
    box("banniere", (7.5, 0.1, 1.1), (0, 6.65, 5.6), "#c8102e", bevel=0.02)
    text("t_mairie", "MAIRIE", (0, 6.55, 5.6), size=0.75, color="#ffffff")
    # statue dorée en pose SIUUU sur un socle
    box("socle", (1.6, 1.6, 1.4), (-1.9, 5.2, 0.7), "#d8cbb5", bevel=0.05)
    st = Char("statue", (-1.9, 5.2, 1.4), rot_z=15, skin=GOLD, shirt=GOLD, pants=GOLD, shoes=GOLD,
              hair=GOLD, hair_style="quiff", faces=("rona_siuu",))
    st.pose(1, arms=(28, 28), arms_side=(-38, -38), hips_z=-0.12)
    for leg, a in ((st.legL, 22), (st.legR, -22)):
        leg.rotation_euler = (0, math.radians(a), 0); leg.keyframe_insert("rotation_euler", frame=1)
    for o in bpy.data.objects:
        if o.name.startswith("statue") and o.type == "MESH" and "face" not in o.name:
            o.data.materials.clear(); o.data.materials.append(L.mat(GOLD, rough=0.25))
            if o.data.materials[0].node_tree:
                o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    # drapeaux / fanions
    L.bunting((-6, 3, 4.2), (6, 3, 4.2), n=16, z=4.2)


def shot_maire(n):
    """Ronaldo maire devant la mairie : sourire, clin d'œil, puis SIUUU."""
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), rot=0)
    ball((0.75, 2.2, 0.33))
    r.idle(1, 30)
    r.set_face("rona_wink", 12); r.set_face("rona_grin", 20)
    siuu(r, 30)
    cam = camera((0, -3.2, 2.6), (0, 2.6, 2.1), lens=32)
    cam_move(cam, 1, 30, (0, -3.2, 2.6), (0, -1.6, 2.3), (0, 2.6, 2.1), (0, 2.6, 2.0))
    cam_move(cam, 31, n, (0, -1.6, 2.3), (0, -4.6, 2.6), (0, 2.6, 2.0), (0, 2.6, 1.9))
    return n


def shot_portrait(n):
    """Gros plan visage pour juger la ressemblance."""
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), rot=0)
    r.idle(1, n)
    camera((0.3, 0.9, 2.3), (0, 2.6, 2.1), lens=40)
    return n


def shot_dos(n):
    """De dos : numéro 7."""
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), rot=0)
    camera((0.8, 6.2, 2.3), (0, 2.6, 1.6), lens=35)
    return n


sc = L.reset(sky="#a9d8ff")
L.sun(2.6)
n = {"maire": 84, "portrait": 10, "dos": 10}[SHOT]
L.setup_render(sc, 720, 1280, frames=n, out=OUT)
sc.render.fps = 24
{"maire": shot_maire, "portrait": shot_portrait, "dos": shot_dos}[SHOT](n)
if STILL:
    sc.frame_set(STILL); sc.render.filepath = os.path.join(OUT, f"{SHOT}_{STILL}.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
