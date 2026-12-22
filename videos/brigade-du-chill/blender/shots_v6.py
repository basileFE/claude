"""Plans de « Brigade du Chill » v6 (≈ 94 s, 24 i/s).

xvfb-run -a blender -b -P shots_v6.py -- SHOT OUT_DIR [still_frame]
Réutilise les plans v5 (durées recalées sur ../v6/timeline.json) et ajoute les plans w_* :
w_hymne (refrain de la ville), w_regle (règle expliquée pas à pas : 1 visage rouge = 1 avertissement,
3 cartons = CAMP ZEN), w_demande (la bague glisse, rebondit, tombe dans l'égout), w_calendrier,
w_barrieres (gros plan des barrières qui s'abaissent), w_julien_rouge, w_av3.
"""
import sys, os, json, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import lib as L
from lib import Char, box, cyl, sphere, cone, plane, text, camera, cam_move
import shots_v5 as S

TL = json.load(open(os.path.join(HERE, "..", "v6", "timeline.json")))
EDIT = [tuple(e) for e in TL["edit"]]
MARKS = TL["marks"]
S.DUR.clear()
S.DUR.update({k: b - a for k, a, b in EDIT})
N, sec = S.N, S.sec
FPS = 24


def pop(o, f, dur=5, scale=1.0):
    """Fait apparaître un objet (échelle 0 -> 1.15 -> 1) à l'image f."""
    o.scale = (0.001, 0.001, 0.001); o.keyframe_insert("scale", frame=1)
    o.keyframe_insert("scale", frame=max(1, f))
    o.scale = (scale * 1.15,) * 3; o.keyframe_insert("scale", frame=f + dur - 2)
    o.scale = (scale,) * 3; o.keyframe_insert("scale", frame=f + dur)


def group(name, loc, objs):
    e = L.empty(name, loc)
    for o in objs:
        L.set_parent(o, e)
    return e


# ---------------------------------------------------------------- refrain de la ville
def w_hymne():
    n = N("w_hymne")
    sc = L.reset()
    S.street(seed=5, length=70)
    S.sign_zone((-4.6, 7, 0.16))
    random.seed(7)
    for i, (x, y) in enumerate(((-4.4, 2.5), (-5.2, 4.5), (4.4, 3.0), (5.2, 5.5), (-1.4, 6.0), (1.6, 4.0),
                                (-4.6, 9.0), (4.6, 10.0))):
        z = 0.16 if abs(x) > 3.5 else 0
        c = S.passerby(f"d{i}", (x, y, z), i + 3, faces=("cool_happy", "relaxed"), rot=random.choice([-20, 0, 20]))
        c.dance(1, n, big=0.9)
    for i, x in enumerate((-2.2, 2.4)):
        b = S.brig(f"b{i}", (x, 2.0, 0), i)
        b.dance(1, n, big=1.0)
    cam = camera((0, -5.5, 1.6), (0, 4, 1.8), lens=24)
    cam_move(cam, 1, n, (0, -5.5, 1.6), (0, -4.2, 2.6), (0, 4, 1.8), (0, 5, 1.6))
    return sc, n


# ---------------------------------------------------------------- la règle, pas à pas
def w_regle():
    n = N("w_regle")
    m = MARKS["w_regle"]
    sc = L.reset()
    L.sun(rot=(55, 0, 20))
    L.ground("#9ccf5e")
    box("wall", (14, 0.3, 7), (0, 2.5, 3.5), "#f3e3c3", bevel=0)
    box("board", (4.4, 0.12, 3.6), (0, 2.2, 2.6), "#1f5c3a", bevel=0.05)
    box("boardframe", (4.6, 0.1, 3.8), (0, 2.26, 2.6), "#d9b25a", bevel=0.04)
    text("r0", "LA RÈGLE", (0, 2.12, 4.05), size=0.36, color="#fdd835")
    # ligne 1 : visage rouge (+ fumée) = 1 avertissement
    face = box("pic_face", (0.7, 0.1, 0.7), (-1.4, 2.1, 3.1), "#e0201a", bevel=0.1)
    eyes = plane("pic_eyes", (0.5, 0.5), (-1.4, 2.04, 3.1), rot=(math.radians(90), 0, 0),
                 material=L.face_mat("stress"))
    sm = [sphere("pic_smk", 0.14, (-1.4 + s * 0.55, 2.08, 3.45 + k * 0.18), "#e9e9ee", seg=8)
          for s in (-1, 1) for k in range(2)]
    g1 = group("g_face", (-1.4, 2.1, 3.1), [face, eyes, *sm])
    pop(g1, sec(m["face"]))
    t1 = text("r1", "= 1 AVERTISSEMENT", (0.55, 2.1, 3.1), size=0.26, color="#ffffff")
    pop(t1, sec(m["av1"]))
    # ligne 2 : 3 cartons rouges = CAMP ZEN
    for i, key in enumerate(("c1", "c2", "c3")):
        c = box(f"card{i}", (0.36, 0.06, 0.52), (-1.85 + i * 0.48, 2.1, 1.75), "#e53935", bevel=0.02)
        pop(c, sec(m[key]))
    t2 = text("r2", "= CAMP ZEN", (0.75, 2.1, 1.75), size=0.36, color="#fdd835")
    pop(t2, sec(m["zen"]))
    cam = camera((0, -5.6, 2.7), (0, 2.2, 2.6), lens=30)
    cam_move(cam, 1, n, (0, -5.6, 2.7), (0, -5.2, 2.7), (0, 2.2, 2.6), (0, 2.2, 2.6))
    return sc, n


def v10_panneau():
    """Règle complète affichée + Kévin qui la montre (« facile à grasp ») — plan large, pas de zoom."""
    n = N("v10_panneau")
    sc = L.reset()
    S.rule_board()
    k = S.kevin((1.7, 0.6, 0), rot=-25, faces=("kevin_cool", "kevin_smug"))
    k.set_face("kevin_smug", sec(1.2))
    for f in range(1, n + 1, 3):
        k.pose(f, arms=(-90, 0), arms_side=(-30, 0), head=(0, 0, -15 + 3 * math.sin(f * 0.2)))
    cam = camera((0.3, -5.8, 2.4), (0.3, 2.2, 2.3), lens=30)
    cam_move(cam, 1, n, (0.3, -5.8, 2.4), (0.3, -5.3, 2.4), (0.3, 2.2, 2.3), (0.3, 2.2, 2.3))
    return sc, n


# ---------------------------------------------------------------- la demande en mariage
def w_demande():
    n = N("w_demande")
    m = MARKS["w_demande"]
    sc = L.reset("#ffd3b0")
    S.street(seed=12)
    z = 0.16
    l = S.lea((-5.5, 2.1, z), rot=35, faces=("lea_smile", "happy", "shock", "lea_angry"))
    j = S.julien((-4.3, 1.8, z), rot=-40, faces=("julien_smile", "julien_shock", "julien_stress"))
    g, gl, rb, eg = sec(m["genou"]), sec(m["glisse"]), sec(m["rebond"]), sec(m["egout"])
    l.idle(1, n)
    l.set_face("happy", g + 4); l.set_face("shock", gl + 3); l.set_face("lea_angry", eg + 6)
    j.idle(1, g - 6)
    for f in range(g, n + 1, 3):
        j.pose(f, arms=(-80, -10), legs=(-90, 0), hips_z=-0.42, head=(-8, 0, 0))
    j.set_face("julien_shock", gl + 2)
    j.set_face("julien_stress", eg + 3)
    j.redden(eg + 2, eg + 12)
    j.smoke(eg + 6, n + 6, rate=3)
    # bague : dans l'écrin, tendue, glisse, rebondit sur le trottoir, roule, plonge dans l'égout
    ring = L.empty("ringE", (-4.55, 1.35, 1.05))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.025, location=(-4.55, 1.35, 1.05),
                                     rotation=(math.radians(90), 0, 0))
    to = bpy.context.active_object; to.data.materials.append(L.mat("#fdd835", rough=0.3, emit=0.3))
    L.set_parent(to, ring)
    sphere("diam", 0.055, (-4.55, 1.35, 1.17), "#b3e5fc", emit=1.2, seg=8, parent=ring)
    keys = [(1, (-4.45, 1.45, 1.35)), (g - 6, (-4.45, 1.45, 1.35)), (g, (-4.55, 1.3, 1.05)),
            (gl, (-4.55, 1.3, 1.05)), (gl + 5, (-4.4, 1.15, 0.6)), (rb - 1, (-4.25, 1.0, 0.2)),
            (rb + 5, (-4.05, 0.85, 0.75)), (rb + 11, (-3.85, 0.7, 0.2)), (rb + 15, (-3.75, 0.65, 0.4)),
            (eg - 2, (-3.6, 0.6, 0.18)), (eg + 3, (-3.55, 0.6, -0.5))]
    for f, p in keys:
        ring.location = p; ring.keyframe_insert("location", frame=f)
        ring.rotation_euler = (0, 0, f * 0.35); ring.keyframe_insert("rotation_euler", frame=f)
    # bouche d'égout au bord du trottoir
    box("drain", (0.5, 0.7, 0.02), (-3.55, 0.6, 0.012), "#1d1d22", bevel=0)
    for i in range(4):
        box("bar", (0.04, 0.7, 0.03), (-3.73 + i * 0.12, 0.6, 0.03), "#6b6f78", bevel=0)
    cam = camera((-4.6, -2.6, 1.7), (-4.8, 1.8, 1.25), lens=30)
    cam_move(cam, 1, gl, (-4.6, -2.6, 1.7), (-4.5, -2.2, 1.6), (-4.8, 1.8, 1.25), (-4.6, 1.6, 1.1))
    cam_move(cam, gl + 1, eg - 4, (-2.5, -1.4, 1.5), (-2.6, -1.1, 1.2), (-4.1, 1.2, 0.6), (-3.8, 0.8, 0.3))
    cam_move(cam, eg - 3, eg + 4, (-2.9, -0.7, 0.9), (-3.1, -0.4, 0.8), (-3.6, 0.65, 0.1), (-3.55, 0.6, 0.0))
    cam_move(cam, eg + 5, n, (-4.4, -1.6, 1.9), (-4.4, -1.3, 1.85), (-4.3, 1.8, 1.4), (-4.3, 1.8, 1.4))
    return sc, n


# ---------------------------------------------------------------- calendrier 9 mois
def w_calendrier():
    n = N("w_calendrier")
    sc = L.reset("#f3e3c3")
    L.sun(rot=(60, 0, 30), strength=2.4)
    S.living_room()
    x, y, zc = 0.6, 3.05, 2.4
    box("calback", (1.9, 0.06, 2.2), (x, y, zc), "#ffffff", bevel=0.03)
    box("calhead", (1.9, 0.08, 0.5), (x, y - 0.02, zc + 0.85), "#e53935", bevel=0.02)
    text("calh", "CALENDRIER", (x, y - 0.08, zc + 0.85), size=0.2, color="#ffffff")
    pages = []
    for k in range(1, 10):
        t = text(f"mois{k}", f"MOIS {k}", (x, y - 0.06, zc + 0.15), size=0.42, color="#1d1d22")
        pages.append(t)
    step = max(2, int(sec(1.1) / 9))
    for k, t in enumerate(pages):
        on0 = 1 + k * step
        t.hide_render = True; t.keyframe_insert("hide_render", frame=1)
        t.hide_render = False; t.keyframe_insert("hide_render", frame=on0)
        if k < 8:
            t.hide_render = True; t.keyframe_insert("hide_render", frame=on0 + step)
    st = text("calstress", "0 STRESS", (x, y - 0.06, zc - 0.55), size=0.3, color="#2e7d32")
    pop(st, sec(MARKS["w_calendrier"]["stress"]))
    j = S.julien((-1.3, 1.6, 0), rot=-20, faces=("julien_smile", "julien_cool"))
    j.set_face("julien_cool", sec(1.2))
    for f in range(1, n + 1, 3):
        j.pose(f, arms=(0, -150), arms_side=(0, -10), head=(5 * math.sin(f * 0.4), 0, 15))
    cam = camera((-0.2, -3.6, 2.2), (0.0, 3.0, 2.0), lens=26)
    cam_move(cam, 1, n, (-0.2, -3.6, 2.2), (-0.1, -2.8, 2.2), (0.0, 3.0, 2.0), (0.2, 3.0, 2.1))
    return sc, n


# ---------------------------------------------------------------- passage à niveau
def v32_passage():
    n = N("v32_passage")
    sc = L.reset("#141a3a")
    S.crossing(sc, n)
    b, j, l = S.group_bike((0.8, -2.0, 0))
    j.idle(1, n); l.idle(1, n)
    cam = camera((2.6, -6.0, 1.6), (0, 2.6, 1.1), lens=26)
    cam_move(cam, 1, n, (2.6, -6.0, 1.6), (2.2, -5.4, 1.5), (0, 2.6, 1.1), (0, 2.6, 1.1))
    return sc, n


def w_barrieres():
    n = N("w_barrieres")
    sc = L.reset("#141a3a")
    S.crossing(sc, n, lower_at=1)
    L.point_light((-1.5, 0.5, 2.5), 250, "#ffe0e0", 1.0)
    cam = camera((-0.4, -1.8, 1.6), (-2.6, 2.2, 1.7), lens=26)
    cam_move(cam, 1, n, (-0.4, -1.8, 1.6), (-0.6, -1.4, 1.5), (-2.6, 2.2, 1.7), (-2.4, 2.2, 1.4))
    return sc, n


def w_julien_rouge():
    n = N("w_julien_rouge")
    sc = L.reset("#141a3a")
    S.crossing(sc, n, start_down=True, train=(1, n, -30, -60))
    b, j, l = S.group_bike((0.8, -2.0, 0), faces_j=("julien_neutral", "julien_stress"), faces_l=("lea_yell",))
    j.set_face("julien_stress", 3)
    j.redden(2, 10)
    j.smoke(5, n + 6, rate=3)
    j.stress(1, n, 1.4)
    l.stress(1, n, 0.8)
    cam = camera((1.0, -5.6, 1.9), (0.85, -1.9, 1.8), lens=32)
    cam_move(cam, 1, n, (1.0, -5.6, 1.9), (1.1, -5.0, 1.9), (0.85, -1.9, 1.8), (1.0, -1.9, 1.85))
    L.shake(cam, 1, n, 0.015)
    return sc, n


# ---------------------------------------------------------------- 3e avertissement
def w_av3():
    n = N("w_av3")
    sc = L.reset("#e0f2f1")
    S.maternity()
    j = S.julien((0, 0.6, 0), rot=0, faces=("julien_angry",))
    j.redden(1, 2)
    j.smoke(1, n + 6, rate=3)
    j.stress(1, n, 1.2)
    for i, x in enumerate((-1.05, 1.05)):
        b = S.brig(f"b{i}", (x, 0.5, 0), i, rot=(-35 if x < 0 else 35))
        for f in range(1, n + 1, 3):
            b.pose(f, arms=(-70, -70), arms_side=((-40, -40) if x < 0 else (40, 40)), head=(0, 0, 4 * math.sin(f)))
    cam = camera((0, -2.8, 2.0), (0, 0.6, 1.7), lens=32)
    cam_move(cam, 1, n, (0, -2.8, 2.0), (0, -2.3, 2.0), (0, 0.6, 1.7), (0, 0.6, 1.8))
    return sc, n


SHOTS = {k: getattr(S, k) for k, a, b in EDIT if hasattr(S, k)}
SHOTS.update({k: v for k, v in globals().items() if (k.startswith("w_") or k in ("v10_panneau", "v32_passage"))
              and callable(v)})

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHOT = argv[0] if argv else None
OUT = argv[1] if len(argv) > 1 else "/tmp/out/"
STILL = int(argv[2]) if len(argv) > 2 else None

if __name__ == "__main__" and SHOT:
    sc, n = SHOTS[SHOT]()
    sc.eevee.taa_render_samples = 8
    sc.eevee.use_soft_shadows = False
    sc.eevee.use_gtao = False
    sc.eevee.shadow_cascade_size = '1024'
    L.setup_render(sc, S.W, S.H, n, OUT)
    if STILL:
        sc.frame_set(STILL)
        sc.render.filepath = os.path.join(OUT, f"still_{SHOT}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
