"""Plans de « chill chill, just vibing. »

xvfb-run -a blender -b -P shots.py -- SHOT OUT_DIR [still_frame]
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import lib as L
from lib import Char, box, cyl, sphere, cone, plane, text, camera, cam_move, FPS

FACES = L.FACES
argv = sys.argv[sys.argv.index("--") + 1:]
SHOT, OUT = argv[0], argv[1]
STILL = int(argv[2]) if len(argv) > 2 else None
W, H = 720, 1280

SHIRTS = ["#e53935", "#fdd835", "#43a047", "#1e88e5", "#fb8c00", "#8e24aa", "#00acc1", "#ffffff", "#f06292"]
HAIRS = ["#3b2416", "#5a3a22", "#1d1d1d", "#c9a14a", "#8a4b2a"]


def brigade(name, loc, tex, hair="#1d1d1d", style="short", skin="#e8b98f", rot=0):
    return Char(name, loc, rot_z=rot, skin=skin, shirt="#e8453c",
                shirt_tex=os.path.join(FACES, tex + ".png"),
                pants="#e9d8a6", shoes="#ffffff", hair=hair, hair_style=style,
                faces=("cool", "cool_happy"))


def passerby(name, loc, seed, faces=("smile", "relaxed"), rot=0):
    r = random.Random(seed)
    return Char(name, loc, rot_z=rot, skin=r.choice(L.SKINS), shirt=r.choice(SHIRTS),
                pants=r.choice(["#3a3f55", "#2f5d8a", "#5b4636", "#222222"]),
                hair=r.choice(HAIRS), hair_style=r.choice(["short", "curly", "bun", "spiky"]), faces=faces)


def smoothie(loc, parent=None):
    c = cyl("cup", 0.12, 0.34, loc, "#ff8fb1", verts=12, parent=parent)
    cyl("straw", 0.02, 0.35, (loc[0] + 0.04, loc[1], loc[2] + 0.28), "#ffffff", verts=6, parent=parent,
        rot=(0, math.radians(12), 0))
    return c


def ukulele(loc, parent=None, rot=(0, 0, 0)):
    b = sphere("uku", 0.22, loc, "#c98a4b", parent=parent, scale=(1, 0.35, 1.25))
    box("neck", (0.08, 0.05, 0.6), (loc[0], loc[1], loc[2] + 0.5), "#7a4b2a", bevel=0.01, parent=parent)
    return b


def transat(loc, rot_z=0):
    x, y, z = loc
    e = L.empty("transat", loc)
    for i, c in enumerate(["#ff7043", "#ffffff"] * 3):
        box("tr_strip", (0.13, 1.5, 0.04), (x - 0.33 + i * 0.13, y, z + 0.5), c, bevel=0, parent=e)
    box("tr_back", (0.8, 0.05, 1.0), (x, y + 0.85, z + 0.95), "#ff7043", bevel=0, parent=e,
        rot=(math.radians(-30), 0, 0))
    for sx in (-0.42, 0.42):
        box("tr_leg", (0.05, 0.05, 1.1), (x + sx, y, z + 0.4), "#8d6e63", bevel=0, parent=e,
            rot=(math.radians(55), 0, 0))
    e.rotation_euler[2] = math.radians(rot_z)
    return e


# ======================================================================= plans
def s1_aerien():
    """0–4.2 s : aérien de la rue, tout le monde se balade, chill."""
    n = int(4.3 * FPS)
    sc = L.reset()
    L.sun()
    L.city_street(length=90, y0=-15, seed=5)
    L.mountains(y=95, spread=120, n=11)
    random.seed(7)
    for i in range(22):
        x = random.choice([-4.9, -4.3, 4.3, 4.9, -1.8, 1.8])
        y = random.uniform(-2, 40)
        c = passerby(f"p{i}", (x, y, 0.16 if abs(x) > 3 else 0), i, rot=random.choice([0, 180]))
        dy = 2.5 if c.root.rotation_euler[2] == 0 else -2.5
        c.walk(1, n, (x, y, c.root.location.z), (x, y - dy, c.root.location.z))
    cam = camera((0, -16, 14), (0, 14, 0), lens=26)
    cam_move(cam, 1, n, (0, -16, 14), (0, -9, 10.5), (0, 14, 0), (0, 18, 0))
    return sc, n


def s2_boulanger():
    """4.2–6.95 s : le boulanger, four en feu ? Chill."""
    n = int(2.8 * FPS)
    sc = L.reset("#bfe3ff")
    L.sun(rot=(55, 0, 20))
    plane("floor", (30, 30), (0, 0, 0), color="#d9c7a3")
    box("wall", (14, 0.3, 8), (0, 3, 4), "#f2c14e", bevel=0)
    text("sign", "BOULANGERIE", (0, 2.8, 5.2), size=0.75, color="#7a3e12")
    box("oven", (3.0, 1.6, 2.4), (1.8, 2.0, 1.2), "#8d6e63", bevel=0.08)
    box("ovenmouth", (1.6, 0.1, 1.0), (1.8, 1.16, 1.3), "#2b1a12", bevel=0.05)
    flames = []
    random.seed(3)
    for i in range(7):
        f = cone("flame", 0.28, 0.9, (1.2 + i * 0.2, 1.1, 2.0), random.choice(["#ff5a1f", "#ffb321", "#ff8a1f"]),
                 verts=5, emit=6)
        flames.append(f)
    L.point_light((1.8, 0.5, 2.2), 600, "#ff7a1a", 1.0)
    for i in range(4):
        sphere("smoke", 0.5 + i * 0.15, (1.6 + i * 0.3, 1.2, 3.2 + i * 0.7), "#777777")
    for f0 in range(1, n + 1, 2):
        for k, f in enumerate(flames):
            f.scale = (1, 1, 1 + 0.35 * math.sin(f0 * 0.9 + k * 1.7))
            f.keyframe_insert("scale", frame=f0)
    baker = Char("baker", (-0.9, 0, 0), rot_z=10, skin="#f3d2b3", shirt="#ffffff", pants="#ffffff",
                 hair="#ffffff", hair_style="chef", faces=("mustache_smile",))
    baker.chill(1, n)
    box("baguette", (0.14, 0.14, 1.1), (-1.55, -0.35, 1.2), "#d9a05b", parent=baker.armL,
        rot=(math.radians(20), 0, 0))
    cam = camera((-0.4, -6.5, 2.4), (0.2, 0, 1.9), lens=35)
    cam_move(cam, 1, n, (-0.4, -6.5, 2.4), (-0.6, -5.2, 2.3), (0.2, 0, 1.9), (-0.2, 0, 1.9))
    return sc, n


def s3_pilote():
    """6.95–9.8 s : le pilote, moteur en panne ? Chill."""
    n = int(2.9 * FPS)
    sc = L.reset("#7fc4ff")
    L.sun(rot=(40, 0, -30))
    box("floor", (8, 8, 0.2), (0, 0, -0.1), "#3d4250", bevel=0)
    box("dash", (5, 1.0, 1.1), (0, 1.6, 1.25), "#2a2e38", bevel=0.08)
    for i in range(6):
        box("gauge", (0.35, 0.05, 0.35), (-1.6 + i * 0.64, 1.08, 1.45), "#101216", bevel=0.05)
    alarm = box("alarm", (0.5, 0.06, 0.3), (0, 1.07, 1.62), "#ff1f1f", bevel=0.04)
    alarm.data.materials[0] = L.mat("#ff1f1f", emit=8)
    text("txt", "MOTEUR", (0, 1.03, 1.9), size=0.18, color="#ff3b3b", emit=3)
    # pare-brise
    for x in (-2.5, 0, 2.5):
        box("frame", (0.15, 0.15, 2.6), (x, 2.2, 2.9), "#2a2e38", bevel=0.02)
    box("frametop", (5.2, 0.2, 0.2), (0, 2.2, 4.2), "#2a2e38", bevel=0.02)
    random.seed(1)
    for i in range(8):
        sphere("cloud", random.uniform(0.8, 1.6), (random.uniform(-8, 8), random.uniform(14, 22),
               random.uniform(1, 6)), "#ffffff", seg=12)
    for i in range(5):
        sphere("smk", 0.5 + 0.2 * i, (3.5 + i * 0.6, 8, 2.5 + i * 0.5), "#555555", seg=10)
    pilot = Char("pilot", (0, 0, 0.0), skin="#c68b5e", shirt="#ffffff", pants="#1f2d4d", hair="#1f2d4d",
                 hair_style="cap", faces=("relaxed",), tie="#1f2d4d")
    box("seat", (1.3, 1.0, 1.6), (0, 0.65, 0.9), "#5a4636", bevel=0.1)
    pilot.chill(1, n)
    pilot.armR.rotation_euler = (math.radians(-70), 0, 0)
    smoothie((0.62, -0.45, 1.05), parent=pilot.armR)
    for f in range(1, n + 1, 6):
        alarm.data.materials[0] = L.mat("#ff1f1f", emit=8)
    cam = camera((0.0, -4.8, 2.3), (0, 0.5, 2.0), lens=30)
    cam_move(cam, 1, n, (0.4, -4.8, 2.3), (0.0, -3.9, 2.2), (0, 0.5, 2.0), (0, 0.5, 2.05))
    return sc, n


def s4_eleve():
    """9.8–12.45 s : l'élève, le jour du bac ? Chill."""
    n = int(2.75 * FPS)
    sc = L.reset("#e9e1cf")
    L.sun(rot=(50, 0, 30), strength=2.5)
    plane("floor", (30, 30), (0, 0, 0), color="#b98b5e")
    box("wall", (16, 0.3, 8), (0, 6, 4), "#e9e1cf", bevel=0)
    box("board", (6, 0.1, 2.4), (0, 5.8, 3.3), "#2e5e4e", bevel=0.03)
    text("bac", "BAC 2026", (0, 5.72, 3.6), size=0.6, color="#ffffff")
    text("bac2", "ÉPREUVE : 4 h", (0, 5.72, 2.8), size=0.3, color="#ffffff")
    for x, y, seed in ((-2.6, 2.5, 11), (2.6, 2.5, 12), (-2.6, 5.0, 13), (2.6, 5.0, 14)):
        pass
    for x in (-2.6, 2.6):
        box("desk2", (1.6, 1.0, 0.1), (x, 2.4, 1.2), "#c8a26b", bevel=0.02)
        c = passerby(f"st{x}", (x, 3.1, 0), int(x * 10) + 50, faces=("stress",))
        c.stress(1, n, 0.6)
    st = Char("eleve", (0, 0.3, 0), skin="#f6dcc4", shirt="#1e88e5", pants="#2f5d8a", hair="#c9a14a",
              hair_style="spiky", faces=("student_cool",))
    st.chill(1, n)
    box("desk", (1.8, 1.1, 0.1), (0, -0.55, 1.2), "#c8a26b", bevel=0.02)
    for sx in (-0.8, 0.8):
        box("dleg", (0.08, 0.08, 1.2), (sx, -0.55, 0.6), "#555555", bevel=0)
    plane("paper", (0.6, 0.8), (0, -0.6, 1.26), color="#ffffff")
    cam = camera((0, -4.6, 2.6), (0, 0.5, 1.8), lens=32)
    cam_move(cam, 1, n, (0, -4.6, 2.6), (0, -3.7, 2.45), (0, 0.5, 1.8), (0, 0.5, 1.9))
    return sc, n


def s5_mamie():
    """12.45–14.26 s : même mamie, au loto."""
    n = int(1.9 * FPS)
    sc = L.reset("#f3e2c7")
    L.sun(rot=(55, 0, 20), strength=2.6)
    plane("floor", (30, 30), (0, 0, 0), color="#a2794f")
    box("wall", (16, 0.3, 8), (0, 4, 4), "#f7d9a8", bevel=0)
    text("loto", "SUPER LOTO", (0, 3.8, 4.2), size=0.7, color="#d8433b")
    box("table", (3.4, 1.4, 0.1), (0, -0.6, 1.15), "#e53935", bevel=0.02)
    plane("card", (0.9, 0.6), (0, -0.7, 1.21), color="#ffffff")
    for i in range(5):
        for j in range(3):
            sphere("jeton", 0.05, (-0.32 + i * 0.16, -0.85 + j * 0.15, 1.24), "#1e88e5", seg=8)
    m = Char("mamie", (0, 0.3, 0), skin="#f3d2b3", shirt="#8e5bd1", pants="#6a3fa8", hair="#e8e8e8",
             hair_style="grey_bun", faces=("mamie",))
    m.chill(1, n)
    for i in range(6):
        sphere("ball", 0.22, (-2.5 + i * 0.25, 2.5, 3 + (i % 2) * 0.4), random.choice(SHIRTS), seg=12)
    cam = camera((0.3, -4.3, 2.4), (0, 0.4, 1.9), lens=34)
    cam_move(cam, 1, n, (0.3, -4.3, 2.4), (0.1, -3.6, 2.3), (0, 0.4, 1.9), (0, 0.4, 1.95))
    return sc, n


def dog(loc, color="#c8a06e", rot=0):
    x, y, z = loc
    e = L.empty("dog", loc)
    box("dbody", (0.6, 1.0, 0.5), (x, y, z + 0.6), color, parent=e)
    for dx in (-0.2, 0.2):
        for dy in (-0.35, 0.35):
            box("dleg", (0.16, 0.16, 0.4), (x + dx, y + dy, z + 0.2), color, parent=e)
    box("dhead", (0.5, 0.5, 0.45), (x, y - 0.6, z + 1.0), color, parent=e)
    box("dsnout", (0.26, 0.2, 0.16), (x, y - 0.92, z + 0.86), "#e8d2b0", parent=e)
    box("dnose", (0.1, 0.06, 0.07), (x, y - 1.02, z + 0.92), "#1d1d1d", bevel=0.01, parent=e)
    for dx in (-0.22, 0.22):
        box("dear", (0.12, 0.1, 0.3), (x + dx, y - 0.55, z + 1.3), "#7a4b2a", parent=e)
    plane("deyes", (0.48, 0.48), (x, y - 0.86, z + 1.12), rot=(math.radians(90), 0, 0),
          material=L.face_mat("smile"), parent=e)
    box("dtail", (0.08, 0.4, 0.08), (x, y + 0.6, z + 0.85), color, parent=e, rot=(math.radians(-40), 0, 0))
    e.rotation_euler[2] = math.radians(rot)
    return e


def s6_chien():
    """14.26–16.05 s : même le chien, chez le véto."""
    n = int(1.85 * FPS)
    sc = L.reset("#dff3f0")
    L.sun(rot=(50, 0, 25), strength=2.6)
    plane("floor", (30, 30), (0, 0, 0), color="#cfe6e2")
    box("wall", (16, 0.3, 8), (0, 3.5, 4), "#bfe5df", bevel=0)
    text("vet", "VÉTÉRINAIRE", (0, 3.3, 3.7), size=0.5, color="#2a7f72")
    box("table", (2.4, 1.4, 0.12), (0, 0, 1.1), "#e0e0e0", bevel=0.03)
    box("tleg", (0.3, 0.3, 1.1), (0, 0, 0.55), "#9e9e9e", bevel=0.02)
    d = dog((0, 0, 1.16), rot=0)
    for f in range(1, n + 1, 2):
        d.rotation_euler[1] = math.radians(4 * math.sin(f / FPS * 3))
        d.keyframe_insert("rotation_euler", frame=f)
    vet = Char("vet", (1.6, 0.9, 0), rot_z=-20, skin="#8d5a3b", shirt="#ffffff", pants="#4db6ac",
               hair="#1d1d1d", hair_style="curly", faces=("shock",))
    vet.idle(1, n)
    cam = camera((0.6, -4.2, 2.4), (0.3, 0, 1.6), lens=34)
    cam_move(cam, 1, n, (0.6, -4.2, 2.4), (0.4, -3.4, 2.2), (0.3, 0, 1.6), (0.2, 0, 1.6))
    return sc, n


def street_set(seed=8):
    L.sun()
    L.city_street(length=60, y0=-8, seed=seed)
    L.mountains(y=60, spread=120, n=11)


def s7_cafe():
    """16.05–18.1 s : un passant renverse son café -> stress."""
    n = int(2.1 * FPS)
    sc = L.reset()
    street_set()
    p = Char("passant", (-4.4, 2, 0.16), skin="#f3d2b3", shirt="#90a4ae", pants="#37474f", hair="#5a3a22",
             hair_style="short", faces=("smile", "shock", "stress"), tie="#d8433b")
    p.set_face("smile", 1)
    p.set_face("shock", 16)
    p.set_face("stress", 34)
    p.idle(1, 14)
    p.stress(16, n, 1.4)
    cup = cyl("coffee", 0.11, 0.26, (-3.75, 1.55, 1.2), "#ffffff", verts=12)
    for f, z, rx in ((1, 1.2, 0), (12, 1.2, 0), (20, 0.6, 90), (26, 0.25, 160)):
        cup.location.z = z
        cup.rotation_euler[0] = math.radians(rx)
        cup.keyframe_insert("location", frame=f)
        cup.keyframe_insert("rotation_euler", frame=f)
    splash = cyl("splash", 0.5, 0.01, (-3.75, 1.4, 0.18), "#5d3a1a", verts=16)
    splash.scale = (0.01, 0.01, 1)
    splash.keyframe_insert("scale", frame=24)
    splash.scale = (1, 0.7, 1)
    splash.keyframe_insert("scale", frame=32)
    cam = camera((-3.2, -2.0, 2.4), (-4.3, 2, 1.8), lens=35)
    cam_move(cam, 1, n, (-3.2, -2.0, 2.4), (-3.7, -0.6, 2.3), (-4.3, 2, 1.8), (-4.3, 2, 1.95))
    return sc, n


def s8_brigade_arrive():
    """18.1–19.95 s : la Brigade du Chill débarque."""
    n = int(1.95 * FPS)
    sc = L.reset()
    street_set()
    p = Char("passant", (-4.4, 2, 0.16), rot_z=0, skin="#f3d2b3", shirt="#90a4ae", pants="#37474f",
             hair="#5a3a22", hair_style="short", faces=("stress",), tie="#d8433b")
    p.stress(1, n, 1.2)
    B = [brigade("b1", (0, -1, 0), "hawai_red", "#1d1d1d", "short", "#c68b5e", rot=0),
         brigade("b2", (1.6, 1, 0), "hawai_blue", "#c9a14a", "spiky", "#f3d2b3"),
         brigade("b3", (-1.4, 3.5, 0), "hawai_green", "#5a3a22", "curly", "#8d5a3b")]
    targets = [(-3.0, 0.4, 0.16), (-2.6, 2.6, 0.16), (-4.4, 0.0, 0.16)]
    starts = [(6, -2, 0), (7.5, 1, 0), (8.5, 3, 0)]
    for b, s, t in zip(B, starts, targets):
        b.root.rotation_euler[2] = math.radians(-70)
        b.walk(1, n - 10, s, t)
        b.dance(n - 9, n)
    cam = camera((1.5, -6.5, 2.8), (-2.0, 1.5, 1.6), lens=28)
    cam_move(cam, 1, n, (1.5, -6.5, 2.8), (0.5, -5.5, 2.6), (-0.5, 1.5, 1.6), (-3.0, 1.5, 1.6))
    return sc, n


def s9_chant():
    """19.95–25.15 s : la Brigade danse autour du passant (chant)."""
    n = int(5.25 * FPS)
    sc = L.reset()
    street_set()
    p = Char("passant", (0, 0, 0.0), skin="#f3d2b3", shirt="#90a4ae", pants="#37474f", hair="#5a3a22",
             hair_style="short", faces=("stress", "shock", "relaxed"), tie="#d8433b")
    p.set_face("stress", 1)
    p.set_face("shock", 70)
    p.set_face("relaxed", 120)
    p.stress(1, 68, 1.0)
    p.idle(70, 118)
    p.chill(120, n)
    B = [brigade("b1", (-1.7, -0.6, 0), "hawai_red", "#1d1d1d", "short", "#c68b5e", rot=-30),
         brigade("b2", (1.7, -0.6, 0), "hawai_blue", "#c9a14a", "spiky", "#f3d2b3", rot=30),
         brigade("b3", (0, 1.8, 0), "hawai_green", "#5a3a22", "curly", "#8d5a3b")]
    for i, b in enumerate(B):
        b.set_face("cool_happy", 1)
        b.dance(1, n, bpm=96, big=0.9)
    ukulele((1.7 + 0.1, -1.0, 1.3), parent=B[1].torso)
    cam = camera((0, -7.5, 3.0), (0, 0, 1.8), lens=30)
    cam_move(cam, 1, n, (1.6, -5.6, 2.5), (-1.4, -4.8, 2.7), (0, 0.3, 1.7), (0, 0.3, 1.8))
    return sc, n


def s10_transat():
    """25.15–27.9 s : Transat. Smoothie. Ukulélé."""
    n = int(2.8 * FPS)
    sc = L.reset()
    street_set()
    transat((0, 0, 0))
    p = Char("passant", (0, 0.1, -0.3), skin="#f3d2b3", shirt="#90a4ae", pants="#37474f", hair="#5a3a22",
             hair_style="short", faces=("relaxed",), tie="#d8433b")
    for f in range(1, n + 1, 3):
        tt = f / FPS
        p.pose(f, arms=(-20, -75), arms_side=(10, 5), legs=(-85, -80), head=(-10, 0, 6 * math.sin(tt * 2)),
               hips_rot=(-38, 0, 0))
    smoothie((0.62, -0.55, 1.25))
    b = brigade("b2", (1.8, -0.4, 0), "hawai_blue", "#c9a14a", "spiky", "#f3d2b3", rot=20)
    b.set_face("cool_happy", 1)
    b.chill(1, n)
    ukulele((1.9, -0.85, 1.3), parent=b.torso)
    cam = camera((-3.2, -4.2, 2.6), (0.5, 0.2, 1.1), lens=32)
    cam_move(cam, 1, n, (-3.2, -4.2, 2.6), (-2.4, -3.4, 2.3), (0.5, 0.2, 1.1), (0.5, 0.2, 1.15))
    return sc, n


SHOTS = {k: v for k, v in globals().items() if k.startswith("s") and k[1:2].isdigit()}

if __name__ == "__main__":
    sc, n = SHOTS[SHOT]()
    L.setup_render(sc, W, H, n, OUT)
    if STILL:
        sc.frame_set(STILL)
        sc.render.filepath = os.path.join(OUT, f"still_{SHOT}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
