"""Plans de « Brigade du Chill » v5 (script_v5, ≈ 95 s, 24 i/s).

xvfb-run -a blender -b -P shots_v5.py -- SHOT OUT_DIR [still_frame]
La durée de chaque plan vient de EDIT (temps de la timeline finale) + 6 images de marge.
"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import lib as L
from lib import Char, box, cyl, sphere, cone, plane, text, camera, cam_move

L.FPS = 24
FPS = 24
FACES = L.FACES
W, H = 720, 1280

# (plan, début, fin) sur la timeline finale (secondes)
EDIT = [
    ("v01_ville", 0.00, 2.30), ("v02_bloc", 2.30, 4.10), ("v03_bloc_pouce", 4.10, 5.85),
    ("v04_four", 5.85, 7.75), ("v05_chamallow", 7.75, 9.50), ("v06_cockpit", 9.50, 11.45),
    ("v07_hamac", 11.45, 13.20), ("v08_cafe", 13.20, 14.60), ("v09_brigade", 14.60, 16.30),
    ("v10_panneau", 16.30, 20.55), ("v11_panneau_zoom", 20.55, 24.10), ("v12_camp_hp", 24.10, 25.90),
    ("v13_camp_yoga", 25.90, 29.45), ("v14_camp_barbu", 29.45, 31.15), ("v15_julien", 31.15, 34.80),
    ("v16_demande", 34.80, 37.20), ("v17_av1", 37.20, 38.90), ("v18_vis", 38.90, 42.90),
    ("v19_lit", 42.90, 45.00), ("v20_av2", 45.00, 46.70), ("v21_gros_plan", 46.70, 49.20),
    ("v22_tableau", 49.20, 51.75), ("v23_cauchemar", 51.75, 54.25), ("v24_brigade_nuit", 54.25, 56.00),
    ("v25_hamac_salon", 56.00, 57.95), ("v26_pointe", 57.95, 61.05), ("v27_jourj", 61.05, 62.55),
    ("v28_kevin", 62.55, 65.05), ("v29_kevin_gp", 65.05, 67.40), ("v30_voiture", 67.40, 69.20),
    ("v31_velo", 69.20, 71.80), ("v32_passage", 71.80, 73.50), ("v33_train", 73.50, 76.15),
    ("v34_kevin_chant", 76.15, 77.85), ("v35_lea", 77.85, 79.30), ("v36_kevin_rouge", 79.30, 81.25),
    ("v37_kevin_transat", 81.25, 83.00), ("v38_barrieres", 83.00, 85.20), ("v39_bebe", 85.20, 85.95),
    ("v40_cri", 85.95, 88.30), ("v41_porte", 88.30, 89.95), ("v42_pmf", 89.95, 91.90),
    ("v43_campzen_fin", 91.90, 94.95),
]
DUR = {k: b - a for k, a, b in EDIT}

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHOT = argv[0] if argv else None
OUT = argv[1] if len(argv) > 1 else "/tmp/out/"
STILL = int(argv[2]) if len(argv) > 2 else None

SHIRTS = ["#e53935", "#fdd835", "#43a047", "#1e88e5", "#fb8c00", "#8e24aa", "#00acc1", "#ffffff", "#f06292"]
HAIRS = ["#3b2416", "#5a3a22", "#1d1d1d", "#c9a14a", "#8a4b2a"]
HAWAI = ["hawai_red", "hawai_blue", "hawai_green"]


def N(shot):
    return int(round(DUR[shot] * FPS)) + 6


def sec(t):
    return int(round(t * FPS)) + 1


# ---------------------------------------------------------------- personnages
def julien(loc, rot=0, faces=("julien_neutral",)):
    return Char("julien", loc, rot_z=rot, skin="#f3d2b3", shirt="#3c7fc4", pants="#3a3f55",
                hair="#5a3a22", hair_style="side", faces=faces)


def lea(loc, rot=0, faces=("lea_smile",), pregnant=True, name="lea"):
    c = Char(name, loc, rot_z=rot, skin="#e8b98f", shirt="#e86f9a", pants="#e86f9a",
             hair="#3b2416", hair_style="bun", faces=faces)
    if pregnant:
        x, y, z = loc
        sphere(name + "_belly", 0.42, (x, y - 0.3, z + 1.1), "#e86f9a", parent=c.hips, scale=(1, 0.9, 1))
    return c


def brig(name, loc, i=0, rot=0, faces=("cool", "cool_happy")):
    r = random.Random(i)
    return Char(name, loc, rot_z=rot, skin=r.choice(L.SKINS), shirt="#e8453c",
                shirt_tex=os.path.join(FACES, HAWAI[i % 3] + ".png"),
                pants="#e9d8a6", shoes="#ffffff", hair="#1d1d1d", hair_style="rasta", faces=faces)


def kevin(loc, rot=0, faces=("kevin_cool",)):
    c = Char("kevin", loc, rot_z=rot, skin="#c68b5e", shirt="#e8453c",
             shirt_tex=os.path.join(FACES, "hawai_blue.png"), pants="#e9d8a6", shoes="#ffffff",
             hair="#1d1d1d", hair_style="rasta", faces=faces)
    x, y, z = loc
    # sifflet doré + cordon
    box("whistle", (0.16, 0.1, 0.1), (x + 0.1, y - 0.3, z + 1.45), "#f6c900", bevel=0.02, parent=c.hips)
    box("cord", (0.04, 0.03, 0.25), (x + 0.05, y - 0.27, z + 1.58), "#ffffff", bevel=0, parent=c.hips)
    # galon de capitaine
    box("badge", (0.18, 0.04, 0.14), (x - 0.25, y - 0.27, z + 1.45), "#f6c900", bevel=0.01, parent=c.hips)
    return c


def passerby(name, loc, seed, faces=("smile", "relaxed"), rot=0):
    r = random.Random(seed)
    return Char(name, loc, rot_z=rot, skin=r.choice(L.SKINS), shirt=r.choice(SHIRTS),
                pants=r.choice(["#3a3f55", "#2f5d8a", "#5b4636", "#222222"]),
                hair=r.choice(HAIRS), hair_style=r.choice(["short", "curly", "bun", "spiky"]), faces=faces)


# ---------------------------------------------------------------- accessoires
def smoothie(loc, parent=None):
    c = cyl("cup", 0.12, 0.34, loc, "#ff8fb1", verts=12, parent=parent)
    cyl("straw", 0.02, 0.35, (loc[0] + 0.04, loc[1], loc[2] + 0.28), "#ffffff", verts=6, parent=parent,
        rot=(0, math.radians(12), 0))
    return c


def ukulele(loc, parent=None):
    b = sphere("uku", 0.22, loc, "#c98a4b", parent=parent, scale=(1, 0.35, 1.25))
    box("neck", (0.08, 0.05, 0.6), (loc[0], loc[1], loc[2] + 0.5), "#7a4b2a", bevel=0.01, parent=parent)
    return b


def transat(loc, rot_z=0):
    x, y, z = loc
    e = L.empty("transat", loc)
    for i, c in enumerate(["#ff7043", "#ffffff"] * 3):
        box("tr_strip", (0.13, 1.5, 0.04), (x - 0.33 + i * 0.13, y, z + 0.45), c, bevel=0, parent=e)
    box("tr_back", (0.8, 0.05, 1.0), (x, y + 0.85, z + 0.9), "#ff7043", bevel=0, parent=e,
        rot=(math.radians(-30), 0, 0))
    for sx in (-0.42, 0.42):
        box("tr_leg", (0.05, 0.05, 0.9), (x + sx, y, z + 0.3), "#8d6e63", bevel=0, parent=e,
            rot=(math.radians(55), 0, 0))
    e.rotation_euler[2] = math.radians(rot_z)
    return e


def sit_in_transat(c, f):
    """Pose « allongé dans le transat » (personnage placé sur le transat)."""
    c.pose(f, arms=(-20, -20), arms_side=(35, 35), legs=(-80, -80), hips_z=-0.35, hips_rot=(-35, 0, 0),
           head=(10, 0, 0))


def sit_cross(c, f, k=0):
    """Assis en tailleur, mains sur les genoux, yeux fermés (« méditation »)."""
    c.pose(f, arms=(-25, -25), arms_side=(10, 10), legs=(-90, -90), hips_z=-0.62 + 0.01 * math.sin(k),
           head=(3 * math.sin(k * 0.5), 0, 0))
    c.legL.rotation_euler = (math.radians(-90), 0, math.radians(-20))
    c.legR.rotation_euler = (math.radians(-90), 0, math.radians(20))
    c.legL.keyframe_insert("rotation_euler", frame=f)
    c.legR.keyframe_insert("rotation_euler", frame=f)


def zzz(loc, f0, f1):
    for i in range(3):
        t = text("z", "Z", (loc[0] + 0.2 * i, loc[1], loc[2] + 0.3 * i), size=0.28 + 0.1 * i, color="#ffffff",
                 emit=1.2)
        for f in range(f0 + i * 6, f1, 24):
            t.scale = (0.01, 0.01, 0.01); t.keyframe_insert("scale", frame=max(1, f))
            t.scale = (1, 1, 1); t.keyframe_insert("scale", frame=f + 6)
            t.scale = (0.01, 0.01, 0.01); t.keyframe_insert("scale", frame=f + 20)


def blink(objs, f0, f1, period=8):
    """Alterne la visibilité de deux groupes d'objets (feux clignotants)."""
    for f in range(f0, f1, period):
        on = ((f - f0) // period) % 2 == 0
        for k, o in enumerate(objs):
            o.hide_render = (k % 2 == 0) != on
            o.keyframe_insert("hide_render", frame=f)


def bounce_in(o, f0, f1, start, end):
    o.location = start; o.keyframe_insert("location", frame=f0)
    o.location = end; o.keyframe_insert("location", frame=f1)


# ------------------------------------------------------------------- décors
def street(seed=8, length=60):
    L.sun()
    L.city_street(length=length, y0=-8, seed=seed)
    L.mountains(y=60, spread=120, n=11)


def sign_zone(loc):
    x, y, z = loc
    cyl("signpole", 0.06, 2.6, (x, y, 1.3), "#555555", verts=8)
    box("signboard", (1.8, 0.08, 0.8), (x, y, 2.7), "#2bbd5f", bevel=0.03)
    text("signtxt", "ZONE CHILL", (x, y - 0.06, 2.7), size=0.32, color="#ffffff")


def living_room(night=False):
    plane("floor", (14, 14), (0, 0, 0), color="#c49a6c")
    box("wallB", (12, 0.2, 5), (0, 3.2, 2.5), "#f3e3c3" if not night else "#3a3f63", bevel=0)
    box("wallL", (0.2, 8, 5), (-5, 0, 2.5), "#efd9b0" if not night else "#343957", bevel=0)
    # canapé orange
    box("sofa", (3.2, 1.1, 0.55), (-1.2, 2.3, 0.45), "#f08a3c", bevel=0.12)
    box("sofaback", (3.2, 0.35, 0.9), (-1.2, 2.8, 0.95), "#f08a3c", bevel=0.12)
    for s in (-1, 1):
        box("sofaarm", (0.35, 1.1, 0.75), (-1.2 + s * 1.55, 2.3, 0.6), "#e4782a", bevel=0.1)
    box("rug", (4, 2.6, 0.02), (-0.5, 0.6, 0.01), "#3f9e5a", bevel=0)
    box("plant_pot", (0.4, 0.4, 0.5), (2.2, 2.6, 0.25), "#d8433b", bevel=0.05)
    sphere("plant", 0.5, (2.2, 2.6, 0.95), "#4caf50", seg=10)


def cork_board(loc, circled=True):
    x, y, z = loc
    box("cork", (2.6, 0.08, 1.7), (x, y, z), "#c88a4a", bevel=0.03)
    box("corkframe", (2.75, 0.06, 1.85), (x, y + 0.03, z), "#6d4325", bevel=0.02)
    plane("paper", (2.2, 0.32), (x, y - 0.05, z + 0.6), rot=(math.radians(90), 0, 0), color="#ffffff")
    text("t1", "PLAN ANTI-STRESS", (x, y - 0.07, z + 0.6), size=0.2, color="#1d1d22")
    plane("note1", (0.95, 0.6), (x - 0.6, y - 0.05, z - 0.1), rot=(math.radians(90), 0, math.radians(3)),
          color="#fff176")
    text("t2", "9 MOIS", (x - 0.6, y - 0.07, z - 0.1), size=0.22, color="#1d1d22")
    plane("note2", (0.95, 0.6), (x + 0.65, y - 0.05, z - 0.15), rot=(math.radians(90), 0, math.radians(-4)),
          color="#81d4fa")
    text("t3", "0 STRESS", (x + 0.65, y - 0.07, z - 0.15), size=0.2, color="#1d1d22")
    if circled:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.035, location=(x + 0.65, y - 0.1, z - 0.15),
                                         rotation=(math.radians(90), 0, 0))
        o = bpy.context.active_object
        o.scale = (1.0, 0.75, 1)
        o.data.materials.append(L.mat("#e53935", emit=0.4))
    for px, pz in ((-1.1, 0.7), (1.1, 0.7), (-0.6, 0.15), (0.65, 0.12)):
        sphere("pin", 0.05, (x + px, y - 0.09, z + pz), "#d62828", seg=8)


def bedroom(night=True):
    plane("floor", (12, 12), (0, 0, 0), color="#7a5a40")
    box("wallB", (10, 0.2, 5), (0, 3.0, 2.5), "#2e3358" if night else "#d6e4f0", bevel=0)
    box("wallL", (0.2, 8, 5), (-4, 0, 2.5), "#283052" if night else "#c8d8e8", bevel=0)
    box("bed", (2.4, 3.0, 0.5), (0, 1.2, 0.35), "#e9e2d0", bevel=0.08)
    box("headboard", (2.6, 0.2, 1.4), (0, 2.75, 0.7), "#6d4325", bevel=0.05)
    box("blanket", (2.45, 1.9, 0.12), (0, 0.6, 0.66), "#5c6bc0", bevel=0.05)
    box("pillow", (0.9, 0.5, 0.18), (-0.55, 2.3, 0.7), "#ffffff", bevel=0.08)
    box("pillow2", (0.9, 0.5, 0.18), (0.55, 2.3, 0.7), "#ffffff", bevel=0.08)
    box("window", (1.4, 0.1, 1.2), (2.4, 2.88, 2.6), "#1b2350", bevel=0.02)
    sphere("moon", 0.22, (2.5, 2.8, 2.8), "#fff8d0", emit=2.0, seg=12)
    box("nightstand", (0.6, 0.5, 0.6), (1.6, 2.4, 0.3), "#8d6e63", bevel=0.04)


def night_world(sc):
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = L.hexc("#141a3a")
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6


def camp_set():
    L.sun(rot=(55, 0, 25))
    L.ground("#8fd16a")
    L.mountains(y=40, spread=100, n=9, color="#a9c4e0")
    # clôture de fleurs
    for i in range(-12, 13):
        x = i * 0.8
        cyl("fence", 0.06, 1.2, (x, 6, 0.6), "#ffffff", verts=6)
        sphere("flower", 0.16, (x, 5.95, 1.25), random.Random(i).choice(["#e86f9a", "#fdd835", "#ff7043", "#ab47bc"]),
               seg=8)
    box("fencebar", (20, 0.05, 0.08), (0, 6, 0.95), "#ffffff", bevel=0)
    # arche
    for s in (-1, 1):
        cyl("archpole", 0.12, 3.6, (s * 2.2, 6, 1.8), "#8d6e63", verts=8)
    box("archtop", (5, 0.3, 0.7), (0, 6, 3.6), "#ffcc80", bevel=0.05)
    text("archtxt", "CAMP ZEN", (0, 5.82, 3.6), size=0.48, color="#7a3e12")
    # haut-parleurs
    hp = []
    for s in (-1, 1):
        cyl("hppole", 0.07, 4.5, (s * 3.6, 5.2, 2.25), "#555555", verts=8)
        h = cone("hp", 0.45, 0.8, (s * 3.6, 4.9, 4.3), "#cfd8dc", verts=12, rot=(math.radians(-70), 0, 0))
        hp.append(h)
    return hp


def yoga_mat(loc, color):
    box("mat", (0.9, 1.9, 0.03), loc, color, bevel=0)


# ===================================================================== PLANS
def v01_ville():
    n = N("v01_ville")
    sc = L.reset()
    street(seed=5, length=80)
    sign_zone((-2.6, 6, 0.16))
    random.seed(2)
    for i in range(14):
        x = random.choice([-4.6, 4.6, -1.6, 1.6])
        y = random.uniform(0, 36)
        transat((x, y, 0.16 if abs(x) > 3 else 0), rot_z=random.choice([0, 180, 20]))
        c = passerby(f"p{i}", (x, y + 0.2, (0.16 if abs(x) > 3 else 0)), i, faces=("relaxed",))
        for f in range(1, n + 1, 4):
            sit_in_transat(c, f)
    cam = camera((0, -14, 13), (0, 12, 0), lens=26)
    cam_move(cam, 1, n, (0, -14, 13), (0, -9, 9), (0, 12, 0), (0, 14, 0))
    return sc, n


def operating_room():
    L.sun(rot=(60, 0, 10), strength=2.0)
    plane("floor", (14, 14), (0, 0, 0), color="#b9e0d6")
    box("wall", (12, 0.2, 5), (0, 3.2, 2.5), "#d8f0ea", bevel=0)
    box("table", (1.2, 2.6, 0.9), (0, 0.6, 0.45), "#90a4ae", bevel=0.05)
    patient = L.empty("patient", (0, 0.6, 0.95))
    box("sheet", (1.1, 2.3, 0.35), (0, 0.75, 1.1), "#7fd3c0", bevel=0.12, parent=patient)
    box("phead", (0.45, 0.4, 0.4), (0, -0.55, 1.15), "#f3d2b3", bevel=0.08, parent=patient)
    box("cap", (0.48, 0.42, 0.18), (0, -0.55, 1.36), "#7fd3c0", bevel=0.05, parent=patient)
    # moniteur
    cyl("monpole", 0.05, 1.8, (1.6, 1.6, 0.9), "#555555", verts=8)
    box("monitor", (1.0, 0.12, 0.7), (1.6, 1.55, 2.0), "#263238", bevel=0.05)
    scr_r = plane("scr_r", (0.85, 0.55), (1.6, 1.48, 2.0), rot=(math.radians(90), 0, 0), material=L.mat("#ff1f1f", emit=4))
    scr_g = plane("scr_g", (0.85, 0.55), (1.6, 1.485, 2.0), rot=(math.radians(90), 0, 0), material=L.mat("#2be36b", emit=2))
    text("bip", "BIP", (1.6, 1.46, 2.0), size=0.25, color="#ffffff", emit=1)
    sphere("lampOR", 0.5, (0, 0.6, 3.6), "#fffde7", emit=3, scale=(1, 1, 0.3))
    return patient, scr_r, scr_g


def surgeon(loc, rot=0):
    c = Char("surgeon", loc, rot_z=rot, skin="#e8b98f", shirt="#4fb3a5", pants="#4fb3a5",
             hair="#4fb3a5", hair_style="cap", faces=("cool", "cool_happy"))
    return c


def v02_bloc():
    n = N("v02_bloc")
    sc = L.reset("#d8f0ea")
    patient, sr, sg = operating_room()
    blink([sr, sg], 1, n + 1, 6)
    s = surgeon((-1.2, 0.2, 0), rot=-30)
    s.chill(1, n)
    smoothie((-1.85, -0.2, 1.05), parent=s.armL)
    cam = camera((-3.8, -4.6, 2.6), (0.0, 0.8, 1.4), lens=30)
    cam_move(cam, 1, n, (-3.8, -4.6, 2.6), (-3.0, -3.7, 2.4), (0.0, 0.8, 1.4), (0.2, 0.8, 1.5))
    L.shake(cam, 1, n, 0.015)
    return sc, n


def v03_bloc_pouce():
    n = N("v03_bloc_pouce")
    sc = L.reset("#d8f0ea")
    patient, sr, sg = operating_room()
    blink([sr, sg], 1, n + 1, 6)
    s = surgeon((-1.0, 0.0, 0), rot=-15)
    s.set_face("cool", 1); s.set_face("cool_happy", 8)
    s.idle(1, 6)
    for f in range(8, n + 1, 3):
        s.pose(f, arms=(0, -150), arms_side=(0, 15), head=(0, 0, 5 * math.sin(f * 0.3)))
    # pouce du patient qui sort sous le drap
    th = box("pthumb", (0.14, 0.14, 0.35), (0.35, 0.3, 1.0), "#f3d2b3", bevel=0.04)
    bounce_in(th, 10, 18, (0.35, 0.3, 1.0), (0.35, 0.3, 1.5))
    cam = camera((-2.2, -3.4, 2.4), (-0.3, 0.3, 1.5), lens=32)
    cam_move(cam, 1, n, (-2.2, -3.4, 2.4), (-1.9, -2.9, 2.3), (-0.3, 0.3, 1.5), (-0.3, 0.3, 1.5))
    return sc, n


def bakery():
    L.sun(rot=(55, 0, 20))
    plane("floor", (30, 30), (0, 0, 0), color="#d9c7a3")
    box("wall", (14, 0.3, 8), (0, 3, 4), "#f2c14e", bevel=0)
    text("sign", "BOULANGERIE", (0, 2.8, 5.0), size=0.7, color="#7a3e12")
    box("oven", (3.0, 1.6, 2.4), (1.8, 2.0, 1.2), "#8d6e63", bevel=0.08)
    box("ovenmouth", (1.6, 0.1, 1.0), (1.8, 1.16, 1.3), "#2b1a12", bevel=0.05)
    flames = []
    random.seed(3)
    for i in range(9):
        f = cone("flame", 0.3, 1.1, (1.0 + i * 0.2, 1.05, 2.0 + random.uniform(0, 0.3)),
                 random.choice(["#ff5a1f", "#ffb321", "#ff8a1f"]), verts=5, emit=6)
        flames.append(f)
    L.point_light((1.8, 0.4, 2.2), 700, "#ff7a1a", 1.0)
    for i in range(4):
        sphere("smoke", 0.5 + i * 0.15, (1.6 + i * 0.3, 1.2, 3.4 + i * 0.7), "#777777")
    return flames


def animate_flames(flames, n):
    for f0 in range(1, n + 1, 2):
        for k, f in enumerate(flames):
            f.scale = (1, 1, 1 + 0.4 * math.sin(f0 * 0.9 + k * 1.7))
            f.keyframe_insert("scale", frame=f0)


def baker(loc, rot=10, faces=("mustache_smile",)):
    return Char("baker", loc, rot_z=rot, skin="#f3d2b3", shirt="#ffffff", pants="#ffffff",
                hair="#ffffff", hair_style="chef", faces=faces)


def v04_four():
    n = N("v04_four")
    sc = L.reset("#bfe3ff")
    fl = bakery(); animate_flames(fl, n)
    b = baker((-1.0, 0, 0), rot=25)
    b.chill(1, n)
    cam = camera((-0.8, -6.5, 2.5), (0.8, 1.0, 1.8), lens=30)
    cam_move(cam, 1, n, (-0.8, -6.5, 2.5), (-0.4, -5.3, 2.4), (0.8, 1.0, 1.8), (0.6, 1.0, 1.9))
    return sc, n


def v05_chamallow():
    n = N("v05_chamallow")
    sc = L.reset("#bfe3ff")
    fl = bakery(); animate_flames(fl, n)
    b = baker((0.4, 0.2, 0), rot=-35)
    for f in range(1, n + 1, 2):
        b.pose(f, arms=(-75, -10 + 5 * math.sin(f * 0.3)), arms_side=(0, 10), head=(0, 0, 25 + 4 * math.sin(f * 0.25)))
    stick = box("stick", (0.04, 1.2, 0.04), (-0.17, -0.65, 1.35), "#8d6e63", bevel=0, parent=b.armL,
                rot=(0, 0, math.radians(-30)))
    mallow = box("mallow", (0.18, 0.18, 0.22), (0.15, -1.2, 1.35), "#ffffff", bevel=0.06, parent=b.armL)
    m = mallow.data.materials[0] = L.mat("#f5deb3", unique=True, name="mallowmat")
    bc = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
    bc.default_value = L.hexc("#ffffff"); bc.keyframe_insert("default_value", frame=1)
    bc.default_value = L.hexc("#c98a4b"); bc.keyframe_insert("default_value", frame=n)
    cam = camera((0.9, -3.4, 2.2), (0.6, 0.3, 1.7), lens=30)
    cam_move(cam, 1, n, (0.9, -3.4, 2.2), (0.8, -2.8, 2.1), (0.6, 0.3, 1.7), (0.5, 0.3, 1.8))
    return sc, n


def cockpit(tilt=True):
    L.sun(rot=(40, 0, -30))
    root = L.empty("cockpit", (0, 0, 0))
    box("floor", (8, 8, 0.2), (0, 0, -0.1), "#3d4250", bevel=0, parent=root)
    box("dash", (5, 1.0, 1.1), (0, 1.6, 1.25), "#2a2e38", bevel=0.08, parent=root)
    al = []
    for i in range(6):
        g = box("gauge", (0.35, 0.05, 0.35), (-1.6 + i * 0.64, 1.08, 1.45), "#101216", bevel=0.05, parent=root)
    a1 = box("alarm", (0.6, 0.06, 0.3), (0, 1.07, 1.62), material=L.mat("#ff1f1f", emit=8), parent=root)
    a2 = box("alarm2", (0.6, 0.06, 0.3), (0, 1.075, 1.62), material=L.mat("#5a0000"), parent=root)
    al = [a1, a2]
    text("txt", "ALARME", (0, 1.03, 1.95), size=0.2, color="#ff3b3b", emit=3, parent=root)
    for x in (-2.5, 0, 2.5):
        box("frame", (0.15, 0.15, 2.6), (x, 2.2, 2.9), "#2a2e38", bevel=0.02, parent=root)
    box("frametop", (5.2, 0.2, 0.2), (0, 2.2, 4.2), "#2a2e38", bevel=0.02, parent=root)
    return root, al


def clouds_rush(n):
    random.seed(1)
    for i in range(14):
        c = sphere("cloud", random.uniform(0.8, 1.6), (0, 0, 0), "#ffffff", seg=12)
        x, z = random.uniform(-9, 9), random.uniform(-1, 7)
        y0 = random.uniform(10, 40)
        c.location = (x, y0, z); c.keyframe_insert("location", frame=1)
        c.location = (x, y0 - 40, z + 8); c.keyframe_insert("location", frame=n)
        for fc in c.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def v06_cockpit():
    n = N("v06_cockpit")
    sc = L.reset("#7fc4ff")
    root, al = cockpit()
    blink(al, 1, n + 1, 5)
    clouds_rush(n)
    pilot = Char("pilot", (0, 0, 0.0), skin="#c68b5e", shirt="#ffffff", pants="#1f2d4d", hair="#1f2d4d",
                 hair_style="cap", faces=("cool",), tie="#1f2d4d")
    box("seat", (1.3, 1.0, 1.6), (0, 0.65, 0.9), "#5a4636", bevel=0.1)
    pilot.chill(1, n)
    for f, r in ((1, 0), (n, -14)):
        root.rotation_euler = (math.radians(r * 0.6), math.radians(r), 0)
        root.keyframe_insert("rotation_euler", frame=f)
    cam = camera((-2.6, -4.0, 2.4), (0.3, 0.6, 1.6), lens=28)
    cam_move(cam, 1, n, (-2.6, -4.0, 2.4), (-2.2, -3.4, 2.2), (0.3, 0.6, 1.6), (0.3, 0.6, 1.6))
    L.shake(cam, 1, n, 0.04)
    return sc, n


def v07_hamac():
    n = N("v07_hamac")
    sc = L.reset("#7fc4ff")
    root, al = cockpit()
    blink(al, 1, n + 1, 5)
    clouds_rush(n)
    # hamac tendu entre deux poteaux
    for s in (-1, 1):
        cyl("hpost", 0.06, 2.0, (s * 1.3, 0.3, 1.0), "#6d4325", verts=8)
    ham = L.empty("ham", (0, 0.3, 1.0))
    box("hammock", (2.4, 0.9, 0.08), (0, 0.3, 0.95), "#ff7043", bevel=0.03, parent=ham)
    pilot = Char("pilot", (-1.2, 0.3, 1.42), skin="#c68b5e", shirt="#ffffff", pants="#1f2d4d", hair="#1f2d4d",
                 hair_style="cap", faces=("cool_happy",), tie="#1f2d4d")
    pilot.root.rotation_euler = (0, math.radians(90), 0)
    set_p = L.set_parent
    set_p(pilot.root, ham)
    for f in range(1, n + 1, 2):
        ham.rotation_euler = (math.radians(10 * math.sin(f * 0.18)), 0, 0)
        ham.keyframe_insert("rotation_euler", frame=f)
        pilot.pose(f, arms=(-170, -20), arms_side=(10, 10), legs=(0, -20), head=(0, 0, 0))
    smoothie((0.4, 0.0, 1.1), parent=pilot.armR)
    cam = camera((-0.4, -3.8, 2.2), (0, 0.3, 1.1), lens=30)
    cam_move(cam, 1, n, (-0.4, -3.8, 2.2), (-0.2, -3.2, 2.0), (0, 0.3, 1.1), (0, 0.3, 1.1))
    return sc, n


def v08_cafe():
    n = N("v08_cafe")
    sc = L.reset()
    street()
    p = Char("passant", (-4.4, 2, 0.16), skin="#f3d2b3", shirt="#90a4ae", pants="#37474f", hair="#5a3a22",
             hair_style="short", faces=("smile", "shock", "stress"), tie="#d8433b")
    p.set_face("smile", 1); p.set_face("shock", 10); p.set_face("stress", 18)
    p.idle(1, 8)
    p.stress(10, n, 1.4)
    p.redden(12, 22)
    p.smoke(16, n + 6, rate=3)
    cup = cyl("coffee", 0.11, 0.26, (-3.75, 1.55, 1.2), "#ffffff", verts=12)
    for f, z, rx in ((1, 1.2, 0), (6, 1.2, 0), (11, 0.6, 90), (16, 0.25, 160)):
        cup.location.z = z; cup.rotation_euler[0] = math.radians(rx)
        cup.keyframe_insert("location", frame=f); cup.keyframe_insert("rotation_euler", frame=f)
    stain = box("stain", (0.5, 0.04, 0.4), (-4.4, 1.73, 1.2), "#5d3a1a", bevel=0.05, parent=p.hips)
    stain.scale = (0.01, 1, 0.01); stain.keyframe_insert("scale", frame=8)
    stain.scale = (1, 1, 1); stain.keyframe_insert("scale", frame=12)
    cam = camera((-2.6, -1.6, 2.4), (-4.4, 2, 1.8), lens=32)
    cam_move(cam, 1, n, (-2.6, -1.6, 2.4), (-3.2, -0.6, 2.25), (-4.4, 2, 1.8), (-4.4, 2, 1.9))
    return sc, n


def v09_brigade():
    n = N("v09_brigade")
    sc = L.reset()
    street()
    p = Char("passant", (-4.4, 2, 0.16), skin="#f3d2b3", shirt="#90a4ae", pants="#37474f", hair="#5a3a22",
             hair_style="short", faces=("stress", "relaxed"), tie="#d8433b")
    p.redden(1, 2, back=24)
    p.smoke(1, 18, rate=3)
    p.stress(1, 18, 1.2)
    p.set_face("relaxed", 26)
    tr = transat((-4.4, 3.2, 0.16), rot_z=180)
    tr.scale = (0.01, 0.01, 0.01); tr.keyframe_insert("scale", frame=14)
    tr.scale = (1, 1, 1); tr.keyframe_insert("scale", frame=20)
    p.root.location = (-4.4, 2, 0.16); p.root.keyframe_insert("location", frame=20)
    p.root.location = (-4.4, 3.1, 0.3); p.root.keyframe_insert("location", frame=26)
    for f in range(26, n + 1, 4):
        sit_in_transat(p, f)
    smoothie((-4.9, 2.6, 1.0))
    bs = []
    for i, (x, y) in enumerate(((-6.2, 1.4), (-2.6, 1.0), (-3.4, 3.8), (-5.6, 4.0))):
        b = brig(f"b{i}", (x, y - 6, 0.16), i)
        b.walk(1, 12, (x, y - 6, 0.16), (x, y, 0.16))
        b.dance(13, n, big=0.8)
        b.set_face("cool_happy", 14)
        bs.append(b)
    cam = camera((-1.6, -3.4, 2.8), (-4.4, 2.5, 1.4), lens=26)
    cam_move(cam, 1, n, (-1.6, -3.4, 2.8), (-2.0, -2.6, 2.6), (-4.4, 2.5, 1.4), (-4.4, 2.8, 1.2))
    return sc, n


def rule_board():
    L.sun(rot=(55, 0, 20))
    L.ground("#9ccf5e")
    box("wall", (14, 0.3, 6), (0, 2.5, 3), "#f3e3c3", bevel=0)
    box("board", (4.4, 0.12, 3.2), (0, 2.2, 2.6), "#1f5c3a", bevel=0.05)
    box("boardframe", (4.6, 0.1, 3.4), (0, 2.26, 2.6), "#d9b25a", bevel=0.04)
    text("r0", "RÈGLEMENT OFFICIEL", (0, 2.12, 3.85), size=0.25, color="#fdd835")
    # visage rouge (pictogramme)
    box("pic_face", (0.6, 0.1, 0.6), (-1.35, 2.12, 2.95), "#e0201a", bevel=0.08)
    text("r1", "= 1 AVERTISSEMENT", (0.45, 2.12, 2.95), size=0.24, color="#ffffff")
    for i in range(3):
        box("card", (0.32, 0.06, 0.45), (-1.7 + i * 0.42, 2.12, 1.85), "#e53935", bevel=0.02)
    t = text("r2", "= CAMP ZEN", (0.55, 2.12, 1.85), size=0.32, color="#fdd835")
    plane("smoke_pic", (0.2, 0.2), (-1.75, 2.1, 3.25), rot=(math.radians(90), 0, 0), color="#e9e9ee")
    plane("smoke_pic2", (0.2, 0.2), (-0.95, 2.1, 3.25), rot=(math.radians(90), 0, 0), color="#e9e9ee")
    return t


def v10_panneau():
    n = N("v10_panneau")
    sc = L.reset()
    rule_board()
    k = kevin((2.9, 1.2, 0), rot=-20)
    for f in range(1, n + 1, 3):
        k.pose(f, arms=(-90, 0), arms_side=(-30, 0), head=(0, 0, -15 + 3 * math.sin(f * 0.2)))
    cam = camera((0.6, -4.2, 2.7), (0.4, 2.2, 2.6), lens=30)
    cam_move(cam, 1, n, (0.6, -4.2, 2.7), (0.4, -3.2, 2.65), (0.4, 2.2, 2.6), (0.3, 2.2, 2.6))
    return sc, n


def v11_panneau_zoom():
    n = N("v11_panneau_zoom")
    sc = L.reset()
    t = rule_board()
    for f in range(1, n + 1, 4):
        t.scale = [1 + 0.06 * abs(math.sin(f * 0.25))] * 3
        t.keyframe_insert("scale", frame=f)
    cam = camera((-0.2, -3.0, 1.9), (-0.2, 2.2, 1.9), lens=35)
    cam_move(cam, 1, n, (-0.2, -3.0, 1.9), (-0.2, -1.6, 1.9), (-0.2, 2.2, 1.9), (-0.2, 2.2, 1.9))
    return sc, n


def v12_camp_hp():
    n = N("v12_camp_hp")
    sc = L.reset("#ffe0b2")
    hp = camp_set()
    for f in range(1, n + 1, 2):
        for h in hp:
            s = 1 + 0.12 * abs(math.sin(f * 0.9))
            h.scale = (s, s, s); h.keyframe_insert("scale", frame=f)
    cam = camera((0, -6, 1.4), (0, 6, 3.4), lens=24)
    cam_move(cam, 1, n, (0, -6, 1.4), (0, -3.5, 1.8), (0, 6, 3.4), (0, 6, 3.6))
    return sc, n


def v13_camp_yoga():
    n = N("v13_camp_yoga")
    sc = L.reset("#ffe0b2")
    camp_set()
    random.seed(4)
    k = 0
    for row in range(2):
        for col in range(4):
            x, y = -3 + col * 2.0, 1.5 + row * 2.4
            yoga_mat((x, y, 0.02), random.choice(["#ab47bc", "#26a69a", "#ffa726", "#ec407a"]))
            c = passerby(f"y{k}", (x, y, 0), k + 20, faces=("relaxed",))
            for f in range(1, n + 1, 3):
                u = math.sin(f * 0.12 + k)
                c.pose(f, arms=(-170, -170), arms_side=(20 * u, 20 * u), legs=(0, -40 - 20 * u), hips_rot=(0, 10 * u, 0))
            k += 1
    # transat + poche de smoothie en perfusion
    transat((3.6, -0.6, 0), rot_z=200)
    c = passerby("drip", (3.6, -0.5, 0.1), 99, faces=("relaxed",))
    c.root.rotation_euler[2] = math.radians(200)
    for f in range(1, n + 1, 4):
        sit_in_transat(c, f)
    cyl("ivpole", 0.04, 2.4, (4.6, -0.2, 1.2), "#b0bec5", verts=8)
    box("ivbag", (0.4, 0.12, 0.6), (4.6, -0.2, 2.3), "#ff8fb1", bevel=0.08)
    cyl("ivtube", 0.015, 1.6, (4.2, -0.4, 1.6), "#ffffff", verts=6, rot=(0, math.radians(35), 0))
    cam = camera((-1.0, -7.2, 3.6), (0.5, 2.5, 0.8), lens=26)
    cam_move(cam, 1, n, (-1.0, -7.2, 3.6), (1.4, -5.6, 3.0), (0.5, 2.5, 0.8), (2.4, 0.8, 1.0))
    return sc, n


def barbu(loc):
    c = Char("barbu", loc, skin="#e8b98f", shirt="#ffffff", pants="#ffffff", hair="#9e9e9e",
             hair_style="short", faces=("barbu_zen",))
    x, y, z = loc
    box("beard", (0.6, 0.2, 0.45), (x, y - 0.36, z + 1.68), "#bdbdbd", bevel=0.08, parent=c.head)
    return c


def v14_camp_barbu():
    n = N("v14_camp_barbu")
    sc = L.reset("#ffe0b2")
    hp = camp_set()
    yoga_mat((0, 0.8, 0.02), "#26a69a")
    b = barbu((0, 0.8, 0))
    for f in range(1, n + 1, 3):
        sit_cross(b, f, f * 0.2)
    # toiles d'araignée
    for s in (-1, 1):
        for k in range(4):
            cyl("web", 0.008, 0.9, (s * 0.55, 0.6, 1.2 + k * 0.12), "#ffffff", verts=4,
                rot=(0, math.radians(s * (30 + k * 12)), 0))
    sphere("spider", 0.06, (0.62, 0.55, 1.5), "#1d1d1d", seg=8)
    for f in range(1, n + 1, 2):
        for h in hp:
            s = 1 + 0.12 * abs(math.sin(f * 0.9))
            h.scale = (s, s, s); h.keyframe_insert("scale", frame=f)
    cam = camera((0.6, -3.2, 1.5), (0, 0.8, 1.2), lens=34)
    cam_move(cam, 1, n, (0.6, -3.2, 1.5), (0.4, -2.6, 1.45), (0, 0.8, 1.2), (0, 0.8, 1.25))
    return sc, n


def v15_julien():
    n = N("v15_julien")
    sc = L.reset()
    street(seed=12)
    j = julien((0, 2, 0), faces=("julien_smile", "julien_neutral"))
    j.wave_hand(1, 20)
    j.idle(22, n)
    j.set_face("julien_neutral", 50)
    for i in range(4):
        passerby(f"p{i}", (random.Random(i).choice([-4.5, 4.5]), 6 + i * 3, 0.16), i + 40, faces=("relaxed",))
    cam = camera((0.3, -4.2, 2.0), (0, 2, 1.65), lens=30)
    cam_move(cam, 1, n, (0.3, -4.2, 2.0), (0.2, -2.8, 1.95), (0, 2, 1.65), (0, 2, 1.75))
    return sc, n


def drain(loc):
    x, y, z = loc
    box("drain", (0.8, 0.6, 0.02), (x, y, z), "#2b2b30", bevel=0)
    for i in range(5):
        box("bar", (0.06, 0.6, 0.03), (x - 0.3 + i * 0.15, y, z + 0.01), "#6b6f78", bevel=0)


def v16_demande():
    n = N("v16_demande")
    sc = L.reset("#ffd3b0")
    street(seed=12)
    l = lea((-0.9, 2.2, 0.16), rot=40, faces=("lea_smile", "happy"))
    l.idle(1, n)
    j = julien((0.6, 1.6, 0.16), rot=-130, faces=("julien_smile", "julien_shock", "julien_stress"))
    for f in range(1, n + 1, 3):
        j.pose(f, arms=(-80, -10), legs=(-90, 0), hips_z=-0.42, head=(-10, 0, 0))
    ring = box("ring", (0.1, 0.1, 0.1), (0.3, 1.2, 1.1), "#fdd835", bevel=0.04)
    sphere("diam", 0.06, (0.3, 1.2, 1.2), "#b3e5fc", emit=0.6, seg=8, parent=ring)
    drain((0.25, 0.9, 0.17))
    k = sec(1.1)
    ring.keyframe_insert("location", frame=k)
    ring.location = (0.25, 0.9, 0.5); ring.keyframe_insert("location", frame=k + 5)
    ring.location = (0.25, 0.9, -0.6); ring.keyframe_insert("location", frame=k + 9)
    j.set_face("julien_shock", k + 4)
    j.set_face("julien_stress", k + 12)
    j.redden(k + 8, k + 20)
    j.smoke(k + 14, n + 4, rate=3)
    cam = camera((-2.6, -0.4, 1.9), (0.5, 1.7, 1.2), lens=30)
    cam_move(cam, 1, n, (-2.6, -0.4, 1.9), (-2.0, 0.0, 1.7), (0.5, 1.7, 1.2), (0.5, 1.5, 1.0))
    return sc, n


def v17_av1():
    n = N("v17_av1")
    sc = L.reset("#ffd3b0")
    street(seed=12)
    transat((-0.9, 2.6, 0.16), rot_z=180)
    l = lea((-0.9, 2.5, 0.35), rot=180, faces=("lea_cool",))
    for f in range(1, n + 1, 4):
        sit_in_transat(l, f)
    l.wave_hand(4, n, "R")
    j = julien((0.9, 1.2, 0.16), rot=-25, faces=("julien_stress",))
    j.redden(1, 2)
    j.smoke(1, n, rate=4)
    for i, x in enumerate((-2.4, 2.4, 0)):
        b = brig(f"b{i}", (x, 3.6 if x == 0 else 1.0, 0.16), i)
        b.dance(1, n, big=0.7)
    cam = camera((0.0, -4.5, 2.4), (0, 2.0, 1.4), lens=26)
    cam_move(cam, 1, n, (0.0, -4.5, 2.4), (0.0, -3.6, 2.3), (0, 2.0, 1.4), (0, 2.0, 1.4))
    return sc, n


def crib(loc, collapse_f=None):
    x, y, z = loc
    root = L.empty("crib", loc)
    parts = []
    parts.append(box("crib_base", (1.6, 0.9, 0.12), (x, y, z + 0.5), "#ffffff", bevel=0.02, parent=root))
    for sx in (-0.75, 0.75):
        for sy in (-0.4, 0.4):
            parts.append(box("crib_leg", (0.08, 0.08, 1.1), (x + sx, y + sy, z + 0.55), "#ffffff", bevel=0.01, parent=root))
    for i in range(9):
        parts.append(box("crib_bar", (0.04, 0.04, 0.6), (x - 0.7 + i * 0.175, y - 0.42, z + 0.85), "#ffcc80", bevel=0, parent=root))
    parts.append(box("crib_rail", (1.6, 0.06, 0.06), (x, y - 0.42, z + 1.15), "#ffffff", bevel=0.01, parent=root))
    if collapse_f:
        random.seed(11)
        for o in parts:
            o.keyframe_insert("location", frame=collapse_f)
            o.keyframe_insert("rotation_euler", frame=collapse_f)
            o.location.z = 0.05 + random.uniform(0, 0.08)
            o.location.x += random.uniform(-0.6, 0.6)
            o.location.y += random.uniform(-0.6, 0.4)
            o.rotation_euler = (math.radians(90 * random.random()), math.radians(90), math.radians(360 * random.random()))
            o.keyframe_insert("location", frame=collapse_f + 7)
            o.keyframe_insert("rotation_euler", frame=collapse_f + 7)
    return root


def v18_vis():
    n = N("v18_vis")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    living_room()
    crib((1.6, 1.2, 0))
    box("carton", (1.0, 0.7, 0.6), (2.8, -0.2, 0.3), "#c8a06e", bevel=0.03)
    for i in range(10):
        r = random.Random(i)
        box("piece", (r.uniform(0.2, 0.6), 0.05, 0.08), (r.uniform(-0.5, 3), r.uniform(-1.2, 0.2), 0.03), "#ffffff", bevel=0)
    j = julien((-1.2, 0.8, 0), rot=0, faces=("julien_neutral",))
    for f in range(1, n + 1, 3):
        u = math.sin(f * 0.15)
        j.pose(f, arms=(-80 + 8 * u, -80 - 8 * u), legs=(-80, -80), hips_z=-0.6, hips_rot=(70, 0, 8 * u),
               head=(-40, 0, 15 * u))
    torch = cyl("torch", 0.06, 0.3, (-1.75, 0.2, 0.9), "#fdd835", verts=8, parent=j.armL, rot=(math.radians(90), 0, 0))
    L.point_light((-1.6, 1.4, 0.4), 60, "#fff59d", 0.2)
    cam = camera((-3.6, -2.6, 1.3), (-1.0, 1.4, 0.5), lens=30)
    cam_move(cam, 1, n, (-3.6, -2.6, 1.3), (-3.0, -2.0, 1.15), (-1.0, 1.4, 0.5), (-1.0, 1.4, 0.5))
    return sc, n


def v19_lit():
    n = N("v19_lit")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    living_room()
    crib((0.9, 1.6, 0), collapse_f=sec(0.45))
    j = julien((-0.9, 0.2, 0), rot=180, faces=("julien_neutral", "julien_shock", "julien_stress"))
    k = sec(0.8)
    for f in range(1, k, 3):
        j.pose(f, arms=(-80, -80), legs=(-80, -80), hips_z=-0.6, hips_rot=(70, 0, 0), head=(-40, 0, 0))
    j.pose(k + 3, arms=(-30, -30), legs=(0, 0), hips_z=0, hips_rot=(0, 0, 0), head=(0, 0, 0))
    j.stress(k + 6, n, 1.0)
    j.root.rotation_euler[2] = math.radians(180); j.root.keyframe_insert("rotation_euler", frame=k)
    j.root.rotation_euler[2] = 0; j.root.keyframe_insert("rotation_euler", frame=k + 4)
    j.set_face("julien_shock", k + 4)
    j.set_face("julien_stress", k + 12)
    j.redden(k + 6, k + 16)
    j.smoke(k + 10, n + 4, rate=3)
    cam = camera((-0.6, -3.4, 1.6), (0.0, 1.0, 0.8), lens=28)
    cam_move(cam, 1, k, (-0.6, -3.4, 1.6), (-0.6, -3.4, 1.6), (0.0, 1.0, 0.8), (0.6, 1.4, 0.6))
    cam_move(cam, k + 1, n, (-1.2, -2.0, 1.4), (-1.0, -1.6, 1.4), (-0.9, 0.2, 1.2), (-0.9, 0.2, 1.3))
    return sc, n


def v20_av2():
    n = N("v20_av2")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    living_room()
    crib((0.9, 1.6, 0), collapse_f=1)
    j = julien((-0.3, 0.2, 0), rot=0, faces=("julien_stress",))
    j.redden(1, 2)
    j.smoke(1, n, rate=4)
    j.stress(1, n, 0.8)
    for i, (x, y) in enumerate(((-2.0, 1.2), (1.6, 0.6), (-0.3, 2.0))):
        b = brig(f"b{i}", (x, y, 0), i + 3)
        b.dance(1, n, big=0.8)
    cam = camera((-0.3, -4.6, 2.2), (-0.3, 1.0, 1.4), lens=28)
    cam_move(cam, 1, n, (-0.3, -4.6, 2.2), (-0.3, -4.0, 2.1), (-0.3, 1.0, 1.4), (-0.3, 1.0, 1.4))
    return sc, n


def v21_gros_plan():
    n = N("v21_gros_plan")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    living_room()
    j = julien((0, 0.5, 0), rot=0, faces=("julien_stress",))
    j.idle(1, n, 0.6)
    cam = camera((0, -1.9, 2.1), (0, 0.5, 2.05), lens=40)
    cam_move(cam, 1, n, (0, -1.9, 2.1), (0, -1.2, 2.1), (0, 0.5, 2.05), (0, 0.5, 2.05))
    return sc, n


def v22_tableau():
    n = N("v22_tableau")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    living_room()
    cork_board((0.9, 3.05, 2.3))
    j = julien((-0.9, 1.6, 0), rot=-20, faces=("julien_smile",))
    for f in range(1, n + 1, 3):
        j.pose(f, arms=(0, -110), arms_side=(0, -20), head=(8 * math.sin(f * 0.5), 0, 20))
    cam = camera((0.0, -3.0, 2.1), (0.4, 3.0, 1.9), lens=26)
    cam_move(cam, 1, n, (0.0, -3.0, 2.1), (0.2, -1.8, 2.15), (0.4, 3.0, 1.9), (0.6, 3.0, 2.0))
    return sc, n


def bed_julien(faces):
    j = julien((0.45, 1.5, 0.45), rot=0, faces=faces)
    j.root.rotation_euler = (math.radians(-80), 0, 0)
    return j


def v23_cauchemar():
    n = N("v23_cauchemar")
    sc = L.reset("#141a3a")
    night_world(sc)
    L.sun(rot=(60, 0, 30), strength=0.6, color="#9fa8ff")
    bedroom()
    L.point_light((2.4, 2.0, 2.6), 120, "#b3c1ff", 1.0)
    l = lea((-0.5, 1.6, 0.5), faces=("relaxed",), pregnant=False)
    l.root.rotation_euler = (math.radians(-80), 0, 0)
    j = julien((0.5, 1.6, 0.5), faces=("julien_snore", "julien_shock"))
    k = sec(1.0)
    j.root.rotation_euler = (math.radians(-80), 0, 0); j.root.keyframe_insert("rotation_euler", frame=k)
    j.root.rotation_euler = (math.radians(-5), 0, 0); j.root.keyframe_insert("rotation_euler", frame=k + 3)
    j.set_face("julien_shock", k + 1)
    j.redden(k + 2, k + 10)
    cam = camera((0.4, -3.0, 2.0), (0.2, 1.4, 1.0), lens=30)
    cam_move(cam, 1, n, (0.4, -3.0, 2.0), (0.4, -2.4, 1.9), (0.2, 1.4, 1.0), (0.3, 1.4, 1.3))
    return sc, n


def v24_brigade_nuit():
    n = N("v24_brigade_nuit")
    sc = L.reset("#141a3a")
    night_world(sc)
    L.sun(rot=(60, 0, 30), strength=0.5, color="#9fa8ff")
    bedroom()
    L.point_light((0, 1.2, 2.6), 400, "#b3c1ff", 1.0)
    for i, x in enumerate((-1.2, 0.0, 1.2)):
        b = brig(f"b{i}", (x, -0.7, 0), i, rot=180)
        b.dance(1, n, big=0.5)
        # lunettes qui brillent
        sphere("glint", 0.05, (x - 0.15, -0.7 + 0.4, 2.15), "#ffffff", emit=12, seg=8, parent=b.head)
    cam = camera((0.0, 2.4, 1.6), (0.0, -0.7, 1.9), lens=26)
    cam_move(cam, 1, n, (0.0, 2.4, 1.6), (0.0, 1.8, 1.55), (0.0, -0.7, 1.9), (0.0, -0.7, 1.95))
    return sc, n


def v25_hamac_salon():
    n = N("v25_hamac_salon")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    living_room()
    for s in (-1, 1):
        cyl("hpost", 0.06, 2.0, (s * 1.4, 0.8, 1.0), "#6d4325", verts=8)
    ham = L.empty("ham", (0, 0.8, 1.0))
    box("hammock", (2.6, 0.9, 0.08), (0, 0.8, 0.95), "#ff7043", bevel=0.03, parent=ham)
    j = Char("julien", (-1.2, 0.8, 1.42), skin="#f3d2b3", shirt="#ffffff", pants="#ffffff", hair="#5a3a22",
             hair_style="side", faces=("julien_cool",))
    j.root.rotation_euler = (0, math.radians(90), 0)
    L.set_parent(j.root, ham)
    for f in range(1, n + 1, 2):
        ham.rotation_euler = (math.radians(6 * math.sin(f * 0.15)), 0, 0)
        ham.keyframe_insert("rotation_euler", frame=f)
        j.pose(f, arms=(-170, -170), arms_side=(10, 10), legs=(0, -15), head=(0, 0, 0))
    # le plafond fuit, la goutte tombe dans sa bouche
    for k in range(3):
        d = sphere("drop", 0.06, (1.1, 0.45, 3.2), "#64b5f6", seg=8)
        f0 = 4 + k * 14
        d.keyframe_insert("location", frame=f0)
        d.location.z = 1.55; d.keyframe_insert("location", frame=f0 + 8)
        d.scale = (1, 1, 1); d.keyframe_insert("scale", frame=f0 + 8)
        d.scale = (0.01, 0.01, 0.01); d.keyframe_insert("scale", frame=f0 + 9)
    box("ceilstain", (0.5, 0.5, 0.02), (1.1, 0.45, 3.6), "#8d9fb0", bevel=0)
    box("ceiling", (12, 8, 0.2), (0, 0, 3.7), "#f8f0de", bevel=0)
    # le chien lui lèche le visage
    dog = L.empty("dog", (-1.9, 0.2, 0))
    box("dbody", (0.5, 0.9, 0.45), (-1.9, 0.2, 0.5), "#c8a06e", bevel=0.08, parent=dog)
    hd = box("dhead", (0.42, 0.42, 0.4), (-1.75, -0.2, 1.0), "#c8a06e", bevel=0.08, parent=dog)
    box("dtongue", (0.12, 0.2, 0.04), (-1.68, -0.45, 0.92), "#ff6f91", bevel=0.02, parent=dog)
    dog.location.x += 4.3
    dog.rotation_euler[2] = math.radians(150)
    for f in range(1, n + 1, 2):
        dog.location.z = 0.15 * abs(math.sin(f * 0.6)); dog.keyframe_insert("location", frame=f)
    cam = camera((1.6, -2.0, 2.1), (0.7, 0.8, 1.45), lens=28)
    cam_move(cam, 1, n, (1.6, -2.0, 2.1), (1.4, -1.6, 2.0), (0.7, 0.8, 1.45), (0.8, 0.8, 1.5))
    return sc, n


def v26_pointe():
    n = N("v26_pointe")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.0)
    living_room()
    for s in (-1, 1):
        cyl("hpost", 0.06, 2.0, (s * 1.4, 0.8, 1.0), "#6d4325", verts=8)
    box("hammock", (2.6, 0.9, 0.08), (0, 0.8, 0.95), "#ff7043", bevel=0.03)
    j = Char("julien", (-1.2, 0.8, 1.42), skin="#f3d2b3", shirt="#ffffff", pants="#ffffff", hair="#5a3a22",
             hair_style="side", faces=("julien_snore",))
    j.root.rotation_euler = (0, math.radians(90), 0)
    zzz((1.3, 0.5, 2.2), 1, n)
    for i in range(3):
        b = brig(f"b{i}", (-4.5 - i * 1.1, -0.6, 0), i, rot=-90)
        mid = n // 2
        # entre sur la pointe des pieds, regarde, ressort
        for f in range(1, n + 1, 2):
            u = f / n
            x = -4.5 - i * 1.1 + (3.2 * min(1, u * 2.4) if u < 0.55 else 3.2 - 3.2 * min(1, (u - 0.55) * 2.6))
            b.root.location = (x, -0.6, 0.05 + 0.04 * abs(math.sin(f * 0.6)))
            b.root.keyframe_insert("location", frame=f)
            b.root.rotation_euler[2] = math.radians(-90 if u < 0.5 else 90)
            b.root.keyframe_insert("rotation_euler", frame=f)
            s = math.sin(f * 0.6)
            b.pose(f, arms=(-40, -40), arms_side=(-30, -30), legs=(15 * s, -15 * s), head=(0, 0, 0))
        b.root.keyframe_insert("location", frame=1)
    cam = camera((0.0, -5.0, 2.2), (-0.8, 0.4, 1.1), lens=24)
    cam_move(cam, 1, n, (0.0, -5.0, 2.2), (-0.2, -4.4, 2.1), (-0.8, 0.4, 1.1), (-0.8, 0.4, 1.1))
    return sc, n


def v27_jourj():
    n = N("v27_jourj")
    sc = L.reset("#141a3a")
    night_world(sc)
    L.sun(rot=(60, 0, 30), strength=0.6, color="#9fa8ff")
    bedroom()
    L.point_light((1.6, 1.6, 1.6), 140, "#ffcc80", 0.6)
    box("clock", (0.45, 0.2, 0.25), (1.6, 2.35, 0.75), "#1d1d22", bevel=0.03)
    text("clocktxt", "03:00", (1.6, 2.24, 0.75), size=0.14, color="#ff3b3b", emit=4)
    l = lea((-0.5, 1.7, 0.5), faces=("lea_smile",))
    l.root.rotation_euler = (math.radians(-40), 0, 0)
    j = julien((0.5, 1.6, 0.5), faces=("julien_snore", "julien_shock"))
    j.root.rotation_euler = (math.radians(-80), 0, 0)
    j.root.keyframe_insert("rotation_euler", frame=sec(1.0))
    j.root.rotation_euler = (math.radians(-5), 0, 0); j.root.keyframe_insert("rotation_euler", frame=sec(1.0) + 3)
    j.set_face("julien_shock", sec(1.0) + 1)
    cam = camera((0.2, -2.6, 2.2), (0.0, 1.6, 1.0), lens=28)
    cam_move(cam, 1, n, (0.2, -2.6, 2.2), (0.3, -1.9, 2.0), (0.0, 1.6, 1.0), (0.2, 1.8, 1.0))
    return sc, n


def night_street(sc, seed=8):
    night_world(sc)
    L.sun(rot=(55, 0, 30), strength=0.5, color="#9fa8ff")
    L.city_street(length=60, y0=-8, seed=seed)
    L.mountains(y=60, spread=120, n=11, color="#3a4670")
    for y in range(-6, 50, 8):
        for s in (-1, 1):
            L.point_light((s * 3.95, y + 3, 4.0), 90, "#ffd9a0", 0.4)


def v28_kevin():
    n = N("v28_kevin")
    sc = L.reset("#141a3a")
    night_street(sc)
    k = kevin((-3.0, 3.0, 0.0), rot=-15)
    L.point_light((-3.0, 2.6, 3.4), 220, "#fff3c4", 0.3)
    sphere("hamster", 0.15, (-2.62, 3.0, 2.05), "#d7a86e", seg=10, parent=k.hips)
    k.idle(1, n)
    for f in range(1, n + 1, 3):
        k.pose(f, arms=(-25, 0), arms_side=(0, 10), head=(0, 0, 8 * math.sin(f * 0.1)))
    cam = camera((-1.0, -3.6, 1.0), (-3.0, 3.0, 2.0), lens=26)
    cam_move(cam, 1, n, (-1.0, -3.6, 1.0), (-1.6, -2.2, 1.2), (-3.0, 3.0, 2.0), (-3.0, 3.0, 2.0))
    return sc, n


def v29_kevin_gp():
    n = N("v29_kevin_gp")
    sc = L.reset("#141a3a")
    night_street(sc)
    k = kevin((0, 2.0, 0.0), faces=("kevin_cool", "kevin_smug"))
    L.point_light((0.4, 0.2, 3.0), 160, "#fff3c4", 0.4)
    k.idle(1, n, 0.5)
    k.set_face("kevin_smug", sec(1.3))
    k.wave_hand(sec(1.3), sec(1.3) + 6, "R")
    cam = camera((0.2, -0.6, 2.15), (0, 2.0, 2.1), lens=40)
    cam_move(cam, 1, n, (0.2, -0.6, 2.15), (0.1, 0.0, 2.12), (0, 2.0, 2.1), (0, 2.0, 2.1))
    return sc, n


def car(loc, color="#3c7fc4", rot=0):
    x, y, z = loc
    root = L.empty("car", loc)
    box("carbody", (1.9, 3.8, 0.8), (x, y, z + 0.6), color, bevel=0.15, parent=root)
    box("cartop", (1.7, 2.0, 0.7), (x, y + 0.2, z + 1.3), color, bevel=0.15, parent=root)
    box("windshield", (1.6, 0.05, 0.55), (x, y - 0.82, z + 1.3), "#9fb6cf", bevel=0.02, parent=root)
    for sx in (-0.95, 0.95):
        for sy in (-1.2, 1.2):
            cyl("wheel", 0.35, 0.25, (x + sx, y + sy, z + 0.35), "#1d1d1d", rot=(0, math.radians(90), 0), parent=root)
    root.rotation_euler[2] = math.radians(rot)
    return root


def bike(loc, rot=0):
    x, y, z = loc
    root = L.empty("bike", loc)
    for sy in (-0.65, 0.65):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.05, location=(x, y + sy, z + 0.45),
                                         rotation=(0, math.radians(90), 0))
        o = bpy.context.active_object; o.data.materials.append(L.mat("#1d1d1d")); L.set_parent(o, root)
    box("bframe", (0.08, 1.3, 0.08), (x, y, z + 0.75), "#e53935", bevel=0.02, parent=root)
    box("bfork", (0.08, 0.08, 0.6), (x, y - 0.6, z + 0.8), "#e53935", bevel=0.02, parent=root)
    box("bbar", (0.7, 0.06, 0.06), (x, y - 0.6, z + 1.1), "#1d1d1d", bevel=0.02, parent=root)
    box("bseat", (0.25, 0.4, 0.08), (x, y + 0.2, z + 1.0), "#1d1d1d", bevel=0.03, parent=root)
    box("brack", (0.35, 0.5, 0.05), (x, y + 0.65, z + 0.95), "#555555", bevel=0.01, parent=root)
    root.rotation_euler[2] = math.radians(rot)
    return root


def v30_voiture():
    n = N("v30_voiture")
    sc = L.reset("#141a3a")
    night_street(sc)
    c = car((1.6, 2.0, 0.0))
    for f in range(1, n + 1, 2):
        c.location.x = 1.6 + (0.02 * math.sin(f * 2.3) if f < sec(0.9) else 0)
        c.keyframe_insert("location", frame=f)
    sphere("smokecar", 0.3, (1.6, 4.2, 0.4), "#555555", seg=8)
    j = julien((0.2, 1.4, 0.0), rot=60, faces=("julien_neutral", "julien_shock"))
    j.redden(sec(0.6), sec(1.2), k=0.35)
    j.set_face("julien_shock", sec(0.6))
    j.idle(1, n)
    l = lea((-0.6, 2.6, 0.0), rot=40, faces=("lea_yell",))
    l.idle(1, n)
    cam = camera((-1.8, -3.0, 1.8), (0.8, 2.0, 1.2), lens=26)
    cam_move(cam, 1, n, (-1.8, -3.0, 1.8), (-1.4, -2.5, 1.7), (0.8, 2.0, 1.2), (0.8, 2.0, 1.2))
    return sc, n


def v31_velo():
    n = N("v31_velo")
    sc = L.reset("#141a3a")
    night_street(sc)
    root = L.empty("group", (0, 0, 0))
    b = bike((0, 0, 0))
    L.set_parent(b, root)
    j = julien((0, 0.0, 0.25), faces=("julien_effort",))
    L.set_parent(j.root, root)
    l = lea((0, 0.75, 0.3), faces=("lea_yell",))
    L.set_parent(l.root, root)
    for f in range(1, n + 1, 2):
        s = math.sin(f * 0.8)
        j.pose(f, arms=(-60, -60), legs=(-60 + 25 * s, -60 - 25 * s), hips_z=-0.25, hips_rot=(15, 0, 0))
        l.pose(f, arms=(-40, -40), legs=(-80, -80), hips_z=-0.3, head=(0, 0, 10 * s))
    root.location = (1.0, 22, 0); root.rotation_euler[2] = math.radians(180)
    root.keyframe_insert("location", frame=1)
    root.location = (1.0, 8, 0); root.keyframe_insert("location", frame=n)
    root.keyframe_insert("rotation_euler", frame=1)
    k = kevin((0, 0, 0), faces=("kevin_cool",))
    sc_ = box("scooter", (0.25, 1.1, 0.08), (0, 0, 0.12), "#90a4ae", bevel=0.02)
    kroot = L.empty("kroot", (0, 0, 0))
    L.set_parent(k.root, kroot); L.set_parent(sc_, kroot)
    ukulele((0.3, -0.3, 1.3), parent=k.hips)
    for f in range(1, n + 1, 2):
        k.pose(f, arms=(-60, -40 + 25 * math.sin(f * 1.4)), head=(0, 0, 10 * math.sin(f * 0.4)))
    kroot.location = (-1.4, 26, 0.1); kroot.rotation_euler[2] = math.radians(180)
    kroot.keyframe_insert("location", frame=1); kroot.keyframe_insert("rotation_euler", frame=1)
    kroot.location = (-1.4, 11.5, 0.1); kroot.keyframe_insert("location", frame=n)
    cam = camera((3.4, 3.0, 2.2), (0, 18, 1.2), lens=30)
    cam_move(cam, 1, n, (3.4, 3.0, 2.2), (3.2, 2.0, 2.0), (0.5, 18, 1.2), (0, 10, 1.2))
    return sc, n


# ----------------------------------------------------------- passage à niveau
def crossing(sc, n, lower_at=None, raise_at=None, start_down=False, train=None):
    """Passage à niveau : voie ferrée selon X à y=4, route selon Y."""
    night_world(sc)
    L.sun(rot=(55, 0, 30), strength=0.6, color="#9fa8ff")
    L.ground("#3f5a3a")
    plane("road", (6, 40), (0, 0, 0.01), color="#4a4d57")
    for i in range(30):
        box("sleeper", (0.4, 2.6, 0.12), (-30 + i * 2.0, 4, 0.06), "#6d4c33", bevel=0)
    for sy in (-0.7, 0.7):
        box("rail", (60, 0.1, 0.12), (0, 4 + sy, 0.16), "#b0bec5", bevel=0)
    arms, lights = [], []
    for s in (-1, 1):
        x = s * 3.4
        cyl("bpost", 0.12, 1.4, (x, 2.2 if s < 0 else 5.8, 0.7), "#eeeeee", verts=10)
        piv = L.empty("bpiv", (x, 2.2 if s < 0 else 5.8, 1.2))
        for k in range(8):
            box("barm", (0.4, 0.12, 0.14), (x - s * (0.3 + k * 0.4), 2.2 if s < 0 else 5.8, 1.2),
                "#e53935" if k % 2 == 0 else "#ffffff", bevel=0.01, parent=piv)
        arms.append((piv, s))
        # croix de Saint-André + feux
        yy = 2.2 if s < 0 else 5.8
        cyl("lpost", 0.07, 2.6, (x + s * 0.4, yy, 1.3), "#333333", verts=8)
        for r in (45, -45):
            box("cross", (1.1, 0.05, 0.16), (x + s * 0.4, yy - 0.05, 2.75), "#ffffff", bevel=0.01, rot=(0, math.radians(r), 0))
        l1 = sphere("lamp", 0.12, (x + s * 0.4 - 0.2, yy - 0.12, 2.15), "#ff1f1f", emit=10, seg=10)
        l2 = sphere("lamp", 0.12, (x + s * 0.4 + 0.2, yy - 0.12, 2.15), "#ff1f1f", emit=10, seg=10)
        lights += [l1, l2]
    blink(lights, 1, n + 1, 8)
    L.point_light((-3.0, 1.9, 2.2), 60, "#ff3030", 1.0)
    up, down = math.radians(85), 0.0
    for piv, s in arms:
        ang = (lambda a: -s * a)
        if start_down:
            piv.rotation_euler = (0, ang(down), 0); piv.keyframe_insert("rotation_euler", frame=1)
        else:
            piv.rotation_euler = (0, ang(up), 0); piv.keyframe_insert("rotation_euler", frame=1)
        if lower_at:
            piv.rotation_euler = (0, ang(up), 0); piv.keyframe_insert("rotation_euler", frame=lower_at)
            piv.rotation_euler = (0, ang(down), 0); piv.keyframe_insert("rotation_euler", frame=lower_at + 24)
        if raise_at:
            piv.rotation_euler = (0, ang(down), 0); piv.keyframe_insert("rotation_euler", frame=raise_at)
            piv.rotation_euler = (0, ang(up), 0); piv.keyframe_insert("rotation_euler", frame=raise_at + 18)
    if train:
        f0, f1, x0, x1 = train
        tr = L.empty("train", (x0, 4, 0))
        cols = ["#c62828", "#1565c0", "#2e7d32", "#f9a825", "#6a1b9a"]
        for i in range(14):
            box("wagon", (4.2, 2.2, 2.4), (x0 + i * 4.4, 4, 1.45), cols[i % 5], bevel=0.12, parent=tr)
            for w in range(3):
                box("twin", (0.7, 0.05, 0.6), (x0 + i * 4.4 - 1.2 + w * 1.2, 2.88, 1.9), "#fff59d",
                    material=L.mat("#fff59d", emit=1.5), bevel=0, parent=tr)
        tr.location = (0, 0, 0); tr.keyframe_insert("location", frame=f0)
        tr.location = (x1 - x0, 0, 0); tr.keyframe_insert("location", frame=f1)
        for fc in tr.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    return arms


def group_bike(loc, faces_j=("julien_neutral",), faces_l=("lea_smile",)):
    x, y, z = loc
    b = bike((x, y, z))
    j = julien((x + 0.55, y, z), rot=0, faces=faces_j)
    l = lea((x - 0.6, y + 0.4, z), rot=10, faces=faces_l)
    return b, j, l


def v32_passage():
    n = N("v32_passage")
    sc = L.reset("#141a3a")
    crossing(sc, n, lower_at=4)
    b, j, l = group_bike((0.8, -2.0, 0))
    j.set_face("julien_neutral", 1)
    j.idle(1, n); l.idle(1, n)
    cam = camera((2.6, -6.0, 1.6), (0, 2.6, 1.1), lens=26)
    cam_move(cam, 1, n, (2.6, -6.0, 1.6), (2.2, -5.0, 1.5), (0, 2.6, 1.1), (0, 2.6, 1.1))
    return sc, n


def v33_train():
    n = N("v33_train")
    sc = L.reset("#141a3a")
    crossing(sc, n, start_down=True, train=(1, n, -20, -80))
    b, j, l = group_bike((0.8, -2.0, 0), faces_j=("julien_neutral", "julien_stress"), faces_l=("lea_smile", "lea_yell"))
    l.set_face("lea_yell", sec(0.5))
    l.stress(sec(0.5), n, 0.8)
    j.set_face("julien_stress", sec(1.0))
    j.redden(sec(0.8), sec(1.6))
    j.smoke(sec(1.2), n + 6, rate=3)
    j.stress(sec(1.0), n, 1.0)
    cam = camera((1.2, -5.2, 1.7), (0.3, -1.6, 1.6), lens=30)
    cam_move(cam, 1, n, (1.2, -5.2, 1.7), (0.9, -4.4, 1.7), (0.3, -1.6, 1.6), (0.4, -1.8, 1.7))
    return sc, n


def v34_kevin_chant():
    n = N("v34_kevin_chant")
    sc = L.reset("#141a3a")
    crossing(sc, n, start_down=True, train=(1, n, -50, -90))
    k = kevin((-1.6, -1.0, 0), rot=-30, faces=("kevin_cool",))
    k.dance(1, n, big=0.6)
    for i, x in enumerate((-4.0, -2.8, 2.8, 4.0)):
        b = brig(f"b{i}", (x, 1.2, 0), i)
        b.dance(1, n, big=0.8)
    cam = camera((-0.6, -5.4, 1.8), (-1.2, 0.4, 1.6), lens=24)
    cam_move(cam, 1, n, (-0.6, -5.4, 1.8), (-0.8, -4.6, 1.75), (-1.2, 0.4, 1.6), (-1.2, 0.4, 1.6))
    return sc, n


def v35_lea():
    n = N("v35_lea")
    sc = L.reset("#141a3a")
    crossing(sc, n, start_down=True, train=(1, n, -60, -95))
    l = lea((0.4, -2.0, 0), rot=-35, faces=("lea_angry", "lea_yell"))
    l.set_face("lea_yell", 6)
    for f in range(1, n + 1, 3):
        l.pose(f, arms=(-100, 0), arms_side=(0, 0), head=(-5, 0, 0))
    k = kevin((-1.2, -3.0, 0), rot=150, faces=("kevin_cool",))
    k.idle(1, n)
    cam = camera((-1.0, -6.0, 2.2), (0.1, -2.0, 1.9), lens=34)
    cam_move(cam, 1, n, (-1.0, -6.0, 2.2), (-0.8, -5.4, 2.15), (0.1, -2.0, 1.9), (0.2, -2.0, 1.95))
    return sc, n


def v36_kevin_rouge():
    n = N("v36_kevin_rouge")
    sc = L.reset("#141a3a")
    crossing(sc, n, start_down=True, train=(1, n, -70, -100))
    k = kevin((0, -1.0, 0), rot=0, faces=("kevin_cool", "kevin_shock", "kevin_yell"))
    k.set_face("kevin_shock", 4)
    k.set_face("kevin_yell", sec(1.0))
    k.redden(4, sec(1.0))
    k.smoke(sec(0.6), n + 6, rate=3)
    k.stress(1, n, 1.4)
    cam = camera((0.1, -3.4, 2.1), (0, -1.0, 2.05), lens=36)
    cam_move(cam, 1, n, (0.1, -3.4, 2.1), (0.1, -2.6, 2.1), (0, -1.0, 2.05), (0, -1.0, 2.05))
    return sc, n


def v37_kevin_transat():
    n = N("v37_kevin_transat")
    sc = L.reset("#141a3a")
    crossing(sc, n, start_down=True, train=(1, n, -80, -110))
    transat((0, -0.4, 0), rot_z=180)
    k = kevin((0, -1.4, 0), rot=0, faces=("kevin_yell", "kevin_shock"))
    k.redden(1, 2, back=sec(1.2))
    k.smoke(1, sec(1.0), rate=3)
    k.set_face("kevin_shock", sec(1.2))
    k.root.keyframe_insert("location", frame=8)
    k.root.location = (0, -0.4, 0.2); k.root.keyframe_insert("location", frame=16)
    k.stress(1, 14, 1.4)
    for f in range(16, n + 1, 4):
        sit_in_transat(k, f)
    for i, x in enumerate((-1.3, 1.3)):
        b = brig(f"b{i}", (x, -1.6, 0), i)
        b.dance(1, n, big=0.7)
    cam = camera((0.6, -4.6, 2.2), (0, -0.8, 1.2), lens=28)
    cam_move(cam, 1, n, (0.6, -4.6, 2.2), (0.4, -3.8, 2.0), (0, -0.8, 1.2), (0, -0.8, 1.2))
    return sc, n


def v38_barrieres():
    n = N("v38_barrieres")
    sc = L.reset("#141a3a")
    crossing(sc, n, start_down=True, raise_at=sec(0.6))
    root = L.empty("group", (0, 0, 0))
    b = bike((0, 0, 0)); L.set_parent(b, root)
    j = julien((0, 0.0, 0.25), faces=("julien_effort",)); L.set_parent(j.root, root)
    l = lea((0, 0.75, 0.3), faces=("lea_yell",)); L.set_parent(l.root, root)
    for f in range(1, n + 1, 2):
        s = math.sin(f * 0.8)
        j.pose(f, arms=(-60, -60), legs=(-60 + 25 * s, -60 - 25 * s), hips_z=-0.25, hips_rot=(15, 0, 0))
        l.pose(f, arms=(-40, -40), legs=(-80, -80), hips_z=-0.3)
    root.rotation_euler[2] = math.radians(180)
    root.location = (0.8, -2.0, 0); root.keyframe_insert("location", frame=sec(1.2))
    root.location = (0.8, 9, 0); root.keyframe_insert("location", frame=n)
    cam = camera((6.5, -1.0, 1.8), (0.8, -1.0, 1.2), lens=26)
    cam_move(cam, 1, sec(1.2), (6.5, -1.0, 1.8), (6.5, -1.0, 1.8), (0.8, 1.0, 1.2), (0.8, 0.0, 1.2))
    cam_move(cam, sec(1.2) + 1, n, (6.5, -1.0, 1.8), (6.5, 4.0, 1.8), (0.8, 0.0, 1.2), (0.8, 7.0, 1.2))
    return sc, n


def maternity():
    L.sun(rot=(55, 0, 20), strength=2.6)
    plane("floor", (14, 14), (0, 0, 0), color="#e0f2f1")
    box("wall", (12, 0.2, 5), (0, 3.2, 2.5), "#bfe6f5", bevel=0)
    box("wallL", (0.2, 8, 5), (-4.5, 0, 2.5), "#b3def0", bevel=0)
    box("hbed", (2.0, 3.0, 0.6), (1.6, 1.4, 0.5), "#ffffff", bevel=0.08)
    box("hhead", (2.2, 0.15, 1.2), (1.6, 2.9, 0.9), "#90a4ae", bevel=0.04)
    text("mtxt", "MATERNITÉ", (0, 3.05, 3.6), size=0.4, color="#1565c0")
    door = L.empty("doorpiv", (-1.4, 3.05, 0))
    box("door", (1.4, 0.12, 2.6), (-2.1, 3.05, 1.3), "#ffcc80", bevel=0.03, parent=door)
    return door


def v39_bebe():
    n = N("v39_bebe")
    sc = L.reset("#e0f2f1")
    maternity()
    l = lea((1.6, 1.6, 0.6), faces=("lea_smile",), pregnant=False)
    l.root.rotation_euler = (math.radians(-60), 0, 0)
    j = julien((0, 0.6, 0), rot=10, faces=("julien_cry",))
    for f in range(1, n + 1, 3):
        j.pose(f, arms=(-60, -60), arms_side=(-15, -15), head=(-12, 0, 0))
    bb = L.empty("baby", (0, 0.1, 1.45))
    box("bblanket", (0.45, 0.35, 0.3), (0, 0.1, 1.45), "#f8bbd0", bevel=0.1, parent=bb)
    box("bhead", (0.3, 0.28, 0.28), (0, 0.0, 1.68), "#f3d2b3", bevel=0.08, parent=bb)
    L.set_parent(bb, j.hips)
    cam = camera((0.3, -1.8, 2.0), (0, 0.4, 1.7), lens=36)
    cam_move(cam, 1, n, (0.3, -1.8, 2.0), (0.2, -1.5, 1.95), (0, 0.4, 1.7), (0, 0.4, 1.7))
    return sc, n


def baby_close(n, cry_at=1, red=True):
    bb = L.empty("baby", (0, 0, 1.6))
    box("bblanket", (0.9, 0.7, 0.6), (0, 0, 1.4), "#f8bbd0", bevel=0.18, parent=bb)
    skin = L.mat("#f3d2b3", unique=True, name="babyskin")
    box("bhead", (0.62, 0.58, 0.58), (0, -0.05, 1.95), material=skin, bevel=0.16, parent=bb)
    fh = plane("bface", (0.55, 0.55), (0, -0.345, 1.94), rot=(math.radians(90), 0, 0), material=L.face_mat("baby_happy"))
    fc = plane("bface2", (0.55, 0.55), (0, -0.346, 1.94), rot=(math.radians(90), 0, 0), material=L.face_mat("baby_cry"))
    for o, on in ((fh, True), (fc, False)):
        o.hide_render = not on; o.keyframe_insert("hide_render", frame=1)
        o.hide_render = on; o.keyframe_insert("hide_render", frame=cry_at)
    if red:
        bc = skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        bc.default_value = L.hexc("#f3d2b3"); bc.keyframe_insert("default_value", frame=cry_at)
        bc.default_value = L.hexc("#e0201a"); bc.keyframe_insert("default_value", frame=cry_at + 10)
    for f in range(1, n + 1, 2):
        bb.rotation_euler = (0, math.radians(4 * math.sin(f * 1.3)) if f > cry_at else 0, 0)
        bb.keyframe_insert("rotation_euler", frame=f)
    return bb


def v40_cri():
    n = N("v40_cri")
    sc = L.reset("#e0f2f1")
    maternity()
    baby_close(n, cry_at=sec(0.5))
    cam = camera((0, -1.6, 2.1), (0, 0, 1.85), lens=38)
    cam_move(cam, 1, n, (0, -1.6, 2.1), (0, -1.2, 2.0), (0, 0, 1.85), (0, 0, 1.9))
    L.shake(cam, sec(0.6), n, 0.01)
    return sc, n


def v41_porte():
    n = N("v41_porte")
    sc = L.reset("#e0f2f1")
    door = maternity()
    door.rotation_euler[2] = 0; door.keyframe_insert("rotation_euler", frame=3)
    door.rotation_euler[2] = math.radians(-100); door.keyframe_insert("rotation_euler", frame=7)
    for i, x in enumerate((-2.1, -1.2, -3.0)):
        b = brig(f"b{i}", (x, 5.0, 0), i, rot=0)
        b.walk(5, 20, (x, 5.0, 0), (x + 0.6, 1.2 + i * 0.3, 0))
        b.dance(21, n, big=0.8)
    cam = camera((1.4, -3.6, 1.9), (-1.8, 2.4, 1.5), lens=26)
    cam_move(cam, 1, n, (1.4, -3.6, 1.9), (1.2, -3.0, 1.8), (-1.8, 2.4, 1.5), (-1.6, 1.6, 1.5))
    L.shake(cam, 3, 12, 0.05)
    return sc, n


def v42_pmf():
    n = N("v42_pmf")
    sc = L.reset("#e0f2f1")
    maternity()
    j = julien((0, 0.4, 0), rot=0, faces=("julien_angry",))
    j.redden(1, sec(0.8))
    j.smoke(4, n + 6, rate=2)
    for f in range(1, n + 1, 3):
        j.pose(f, arms=(-90, -90), arms_side=(-60, -60), head=(-5, 0, 0))
    cam = camera((0, -1.8, 2.0), (0, 0.4, 2.05), lens=36)
    cam_move(cam, 1, n, (0, -1.8, 2.0), (0, -1.0, 2.05), (0, 0.4, 2.05), (0, 0.4, 2.05))
    L.shake(cam, 1, n, 0.012)
    return sc, n


def v43_campzen_fin():
    n = N("v43_campzen_fin")
    sc = L.reset("#ffe0b2")
    hp = camp_set()
    yoga_mat((0, 1.0, 0.02), "#26a69a")
    j = julien((0, 1.0, 0), faces=("julien_snore",))
    for f in range(1, n + 1, 3):
        sit_cross(j, f, f * 0.2)
    for i, x in enumerate((-1.8, 1.8)):
        yoga_mat((x, 1.6, 0.02), "#ab47bc")
        c = barbu((x, 1.6, 0)) if i == 0 else passerby("yogi", (x, 1.6, 0), 77, faces=("relaxed",))
        for f in range(1, n + 1, 3):
            sit_cross(c, f, f * 0.2 + i)
    for f in range(1, n + 1, 2):
        for h in hp:
            s = 1 + 0.12 * abs(math.sin(f * 0.9))
            h.scale = (s, s, s); h.keyframe_insert("scale", frame=f)
    cam = camera((0, -3.4, 1.6), (0, 1.2, 1.3), lens=28)
    cam_move(cam, 1, n, (0, -3.4, 1.6), (0, -5.2, 2.4), (0, 1.2, 1.3), (0, 3.0, 2.0))
    return sc, n


SHOTS = {k: v for k, v in globals().items() if k.startswith("v") and k[1:3].isdigit()}

if __name__ == "__main__" and SHOT:
    sc, n = SHOTS[SHOT]()
    sc.eevee.taa_render_samples = 8
    sc.eevee.use_soft_shadows = False
    sc.eevee.use_gtao = False
    sc.eevee.shadow_cascade_size = '1024'
    L.setup_render(sc, W, H, n, OUT)
    if STILL:
        sc.frame_set(STILL)
        sc.render.filepath = os.path.join(OUT, f"still_{SHOT}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
