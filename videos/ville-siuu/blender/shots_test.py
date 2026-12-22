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


def crest(name, loc, parent, scale=1.0):
    """Écusson ORIGINAL (pas celui d'une fédération) : blason rouge/vert, ballon blanc, étoile dorée."""
    x, y, z = loc; k = scale
    box(name + "_bord", (0.2 * k, 0.02, 0.24 * k), (x, y, z), GOLD, bevel=0.02, parent=parent)
    box(name + "_g", (0.08 * k, 0.03, 0.19 * k), (x - 0.045 * k, y - 0.005, z - 0.005), "#1f7a3a", bevel=0.01, parent=parent)
    box(name + "_r", (0.08 * k, 0.03, 0.19 * k), (x + 0.045 * k, y - 0.005, z - 0.005), "#c0102a", bevel=0.01, parent=parent)
    sphere(name + "_ball", 0.04 * k, (x, y - 0.03, z - 0.01), "#ffffff", parent=parent, seg=8)
    sphere(name + "_star", 0.025 * k, (x, y - 0.02, z + 0.14 * k), GOLD, parent=parent, emit=0.3, seg=6)


def ronaldo(loc, rot=0, faces=("rona_grin", "rona_siuu", "rona_wink"), armband=True):
    c = Char("rona", loc, rot_z=0, skin="#c98552", shirt="#c8102e", pants="#1f7a3a",
             shoes="#ff7a1a", hair="#151010", hair_style="side_swept", faces=faces)
    for o in bpy.data.objects:  # gel : cheveux brillants
        if o.name.startswith(("rona_top", "rona_mesh", "rona_frange")):
            m = L.mat("#151010", rough=0.18, name="gel", unique=True); o.data.materials.clear(); o.data.materials.append(m)
    x, y, z = loc
    H = c.hips
    # bas du maillot vert, col en V vert, numéro doré, écusson original
    box("rona_bas", (0.92, 0.54, 0.26), (x, y, z + 0.98), "#1f7a3a", bevel=0.03, parent=H)
    for s_ in (-1, 1):
        box("rona_v", (0.24, 0.04, 0.06), (x + s_ * 0.1, y - 0.265, z + 1.6), "#1f7a3a", bevel=0.01, parent=H,
            rot=(0, math.radians(-s_ * 35), 0))
    text("rona_7f", "7", (x + 0.22, y - 0.275, z + 1.38), size=0.28, color=GOLD, parent=H)
    # (pas d écusson)
    text("rona_7b", "7", (x, y + 0.275, z + 1.3), size=0.55, color=GOLD, parent=H,
         rot=(math.radians(90), 0, math.radians(180)))
    # bandes vertes en bas des manches
    for piv, sx in ((c.armL, -0.6), (c.armR, 0.6)):
        box("rona_cuff", (0.3, 0.34, 0.08), (x + sx, y, z + 1.06), "#1f7a3a", bevel=0.01, parent=piv)
    if armband:  # brassard de capitaine (bras gauche)
        box("rona_arm_c", (0.31, 0.35, 0.11), (x - 0.6, y, z + 1.38), "#ffd21a", bevel=0.015, parent=c.armL)
        text("rona_C", "C", (x - 0.6, y - 0.18, z + 1.38), size=0.12, color="#151010", parent=c.armL)
    c.root.rotation_euler[2] = math.radians(rot)
    return c


def speed(loc, rot=0, faces=("speed_grin", "speed_hype", "speed_bark", "speed_shock")):
    """Caricature de IShowSpeed : peau brun foncé, cheveux très courts ondulés, fine moustache,
    maillot rouge n°7 de fan (sans logo), short noir, baskets blanches."""
    c = Char("speed", loc, rot_z=0, skin="#5b3a29", shirt="#c8102e", pants="#1b1b1f",
             shoes="#f4f4f4", hair="#121212", hair_style="waves", faces=faces)
    x, y, z = loc; H = c.hips
    text("speed_7b", "7", (x, y + 0.275, z + 1.3), size=0.55, color="#ffffff", parent=H,
         rot=(math.radians(90), 0, math.radians(180)))
    text("speed_7f", "7", (x + 0.22, y - 0.275, z + 1.38), size=0.28, color="#ffffff", parent=H)
    box("speed_col", (0.5, 0.05, 0.08), (x, y - 0.255, z + 1.62), "#ffffff", bevel=0.01, parent=H)
    for i in range(13):  # fine chaîne argentée
        a = math.radians(-60 + i * 10)
        sphere("speed_chain", 0.016, (x + 0.2 * math.sin(a), y - 0.272, z + 1.6 - 0.2 * math.cos(a) + 0.05),
               "#b9c2cc", parent=H, seg=6)
    sphere("speed_pend", 0.035, (x, y - 0.275, z + 1.43), "#b9c2cc", parent=H, seg=8)
    c.root.scale = (0.86, 0.86, 1.08)   # silhouette fine et grande
    c.root.rotation_euler[2] = math.radians(rot)
    return c


def dribble(c, f0, f1, start, end, ball_obj):
    """Marche en poussant le ballon devant ses pieds (le ballon roule)."""
    c.walk(f0, f1, start, end)
    dx, dy = end[0] - start[0], end[1] - start[1]
    dist = math.hypot(dx, dy); ux, uy = dx / dist, dy / dist
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / (f1 - f0)
        push = 0.55 + 0.12 * math.sin(u * dist * 2.2)          # petites touches de balle
        ball_obj.location = (start[0] + dx * u + ux * push + 0.15, start[1] + dy * u + uy * push, 0.33)
        ball_obj.rotation_euler = (dist * u / 0.22 * (-uy), dist * u / 0.22 * ux, 0)
        ball_obj.keyframe_insert("location", frame=f); ball_obj.keyframe_insert("rotation_euler", frame=f)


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
    b = sphere("ball", 0.22, loc, "#ffffff", seg=14)
    for i in range(6):
        a = i / 6 * 2 * math.pi; el = 0.6 if i % 2 else -0.4
        p = sphere("patch", 0.075, (loc[0] + 0.2 * math.cos(a) * math.cos(el), loc[1] + 0.2 * math.sin(a) * math.cos(el),
                                    loc[2] + 0.2 * math.sin(el)), "#1a1a1a", seg=6, parent=b)
    return b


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
              hair=GOLD, hair_style="side_swept", faces=("rona_siuu",))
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
    camera((0.9, -0.4, 2.5), (0, 2.6, 2.15), lens=45)
    return n


def shot_balade(n):
    """Il se promène dans la rue en poussant le ballon, brassard au bras."""
    L.city_street(length=60, seed=5)
    r = ronaldo((0.6, 6, 0.16), rot=180)
    b = ball((0.6, 5.3, 0.33))
    dribble(r, 1, n, (0.6, 6, 0.16), (0.6, -2, 0.16), b)
    r.set_face("rona_grin", 1)
    cam = camera((-2.6, -6.5, 2.2), (0.6, 2, 1.4), lens=35)
    cam_move(cam, 1, n, (-2.6, -6.5, 2.2), (-2.0, -9.0, 2.0), (0.6, 3.5, 1.4), (0.6, -0.5, 1.2))
    return n


def shot_duo(n):
    """Speed et Ronaldo côte à côte devant la mairie."""
    mairie_set()
    r = ronaldo((0.9, 2.6, 0.1), rot=-10)
    sp = speed((-0.9, 2.4, 0.1), rot=10)
    sp.set_face("speed_hype", 1)
    sp.pose(1, arms=(-150, -150), arms_side=(20, 20))
    camera((0, -3.6, 2.2), (0, 2.5, 1.7), lens=32)
    return n


def shot_speed_bark(n):
    mairie_set()
    sp = speed((0, 2.4, 0.1), rot=0)
    sp.set_face("speed_bark", 1)
    sp.pose(1, arms=(-40, -40), arms_side=(-30, -30), head=(-12, 0, 0), hips_rot=(8, 0, 0))
    camera((0.4, -0.2, 2.3), (0, 2.4, 2.0), lens=40)
    return n


def shot_dos(n):
    """De dos : numéro 7."""
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), rot=0)
    camera((0.8, 6.2, 2.3), (0, 2.6, 1.6), lens=35)
    return n


sc = L.reset(sky="#a9d8ff")
L.sun(2.6)
n = {"maire": 84, "portrait": 10, "dos": 10, "balade": 72, "duo": 10, "bark": 10}[SHOT]
L.setup_render(sc, 720, 1280, frames=n, out=OUT)
sc.render.fps = 24
{"maire": shot_maire, "portrait": shot_portrait, "dos": shot_dos, "balade": shot_balade, "duo": shot_duo, "bark": shot_speed_bark}[SHOT](n)
if STILL:
    sc.frame_set(STILL); sc.render.filepath = os.path.join(OUT, f"{SHOT}_{STILL}.png")
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
