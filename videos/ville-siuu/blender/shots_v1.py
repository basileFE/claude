"""Plans de « Ville SIUUU » v1 (≈ 74 s, 24 i/s, 720x1280).

xvfb-run -a blender -b -P shots_v1.py -- SHOT OUT_DIR [still_frame]
Les temps viennent de ../audio/timeline_audio.json (voix + SIUUU/WOUF insérés).
"""
import sys, os, math, random, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from chars import *  # noqa  (L, Char, box, cyl, sphere, plane, text, camera, cam_move, ronaldo, speed, siuu, ball, mairie_set, GOLD)
import shots_v5 as B  # décors de la Brigade du Chill : boulangerie, maternité, rue, passants

L.FPS = 24
FPS = 24
TA = json.load(open(os.path.join(HERE, "..", "audio", "timeline_audio.json")))
WD = TA["words"]
EV = TA["events"]
TOTAL = TA["total"]


def w(i):
    return WD[i]["start"]


def ev(after, nth=1):
    k = 0
    for e in EV:
        if e["after"] == after:
            k += 1
            if k == nth:
                return e["at"]
    raise KeyError(after)


# (plan, début) ; la fin = début du plan suivant
CUTS = [
    ("s01_maire", 0.0), ("s02_regle", w(10)), ("s03_siuu", w(16)),
    ("s04_boulanger", w(19)), ("s05_mamie", w(24)), ("s06_bebe", w(29)), ("s07_police", w(35)),
    ("s08_speed_arrive", w(39)), ("s09_speed_tout", w(49)), ("s10_glace", w(60)), ("s11_poteau", w(65)),
    ("s12_aboie", w(70)), ("s13_ville_imite", w(78)), ("s14_statue", w(85)), ("s15_election", w(95)),
    ("s16_face_a_face", w(104)), ("s17_ronaldo_siuu", w(110)), ("s18_speed_vrille", w(115)),
    ("s19_victoire", w(126)), ("s20_loi", w(137)), ("s21_boulanger_wouf", w(148)),
    ("s22_mamie_wouf", w(150)), ("s23_police_wouf", w(152)), ("s24_ronaldo_seul", w(154)),
    ("s25_amende", w(163)), ("s26_ronaldo_wouf", w(164)),
]
EDIT = [(k, a, (CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL)) for i, (k, a) in enumerate(CUTS)]
T0 = {k: a for k, a, b in EDIT}
DUR = {k: b - a for k, a, b in EDIT}

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SHOT = argv[0] if argv else None
OUT = argv[1] if len(argv) > 1 else "/tmp/out/"
STILL = int(argv[2]) if len(argv) > 2 else None


def N(shot):
    return int(round(DUR[shot] * FPS)) + 6


def F(shot, t):
    """image locale (1 = début du plan) pour un temps absolu t."""
    return int(round((t - T0[shot]) * FPS)) + 1


def siuu_at(c, shot, t_insert, **kw):
    """Réception du SIUUU calée 0,35 s après le début du son SIUUU."""
    land = F(shot, t_insert + 0.35)
    siuu(c, max(1, land - 21), **kw)


def bark(c, f, face, face_back=None, dur=10):
    """Aboiement : tête en avant, bouche ouverte, petit rebond."""
    c.set_face(face, f)
    c.pose(max(1, f - 2), arms=(-10, -10), arms_side=(-10, -10))
    c.pose(f + 2, arms=(-35, -35), arms_side=(-25, -25), head=(-15, 0, 0), hips_rot=(10, 0, 0), hips_z=-0.05)
    c.pose(f + 6, arms=(-20, -20), arms_side=(-15, -15), head=(-5, 0, 0), hips_rot=(4, 0, 0))
    c.pose(f + 8, arms=(-35, -35), arms_side=(-25, -25), head=(-15, 0, 0), hips_rot=(10, 0, 0), hips_z=-0.05)
    if face_back:
        c.set_face(face_back, f + dur)


def cam_static(loc, look, lens=35):
    return camera(loc, look, lens=lens)


def statue_char(rot=15, name="statue"):
    """Statue dorée seule (pour l'animer)."""
    box("socle", (1.6, 1.6, 1.4), (-1.9, 5.2, 0.7), "#d8cbb5", bevel=0.05)
    st = Char(name, (-1.9, 5.2, 1.4), rot_z=rot, skin=GOLD, shirt=GOLD, pants=GOLD, shoes=GOLD,
              hair=GOLD, hair_style="slick_back", faces=("rona_siuu",))
    st.pose(1, arms=(28, 28), arms_side=(-38, -38), hips_z=-0.12)
    for leg, a in ((st.legL, 22), (st.legR, -22)):
        leg.rotation_euler = (0, math.radians(a), 0); leg.keyframe_insert("rotation_euler", frame=1)
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.type == "MESH" and "face" not in o.name:
            o.data.materials.clear(); o.data.materials.append(L.mat(GOLD, rough=0.25))
    return st


def mairie_no_statue():
    """mairie_set sans la statue (on l'ajoute à part quand elle doit bouger)."""
    mairie_set()
    for o in list(bpy.data.objects):
        if o.name.startswith(("statue", "socle")):
            bpy.data.objects.remove(o, do_unlink=True)


def baguette(parent, loc):
    return box("baguette", (0.14, 0.14, 1.1), loc, "#d9a04a", bevel=0.06, parent=parent, rot=(0, math.radians(70), 0))


def mamie(loc, rot=0):
    c = Char("mamie", loc, rot_z=rot, skin="#f3d2b3", shirt="#e48fb8", pants="#8a6d8f", shoes="#6d4c41",
             hair="#eeeeee", hair_style="bun", faces=("mamie", "mamie_siuu", "mamie_bark"))
    cyl("canne", 0.04, 1.0, (loc[0] + 0.62, loc[1] - 0.1, loc[2] + 0.45), "#6d4c41", verts=8, parent=c.armR)
    return c


def cop(loc, rot=0, name="cop"):
    c = Char(name, loc, rot_z=rot, skin="#e0ac69", shirt="#1f3b73", pants="#16264a", shoes="#111111",
             hair="#2b1d14", hair_style="short", faces=("cop", "cop_siuu", "cop_bark", "cop_angry"))
    x, y, z = loc
    box(name + "_cap", (0.84, 0.82, 0.18), (x, y, z + 2.52), "#16264a", bevel=0.03, parent=c.head)
    box(name + "_visor", (0.7, 0.3, 0.05), (x, y - 0.5, z + 2.45), "#111111", bevel=0.02, parent=c.head)
    box(name + "_badge", (0.14, 0.03, 0.16), (x - 0.22, y - 0.27, z + 1.45), GOLD, bevel=0.01, parent=c.hips)
    return c


def voleur(loc, rot=0):
    c = Char("voleur", loc, rot_z=rot, skin="#f1c27d", shirt="#222222", pants="#333333",
             hair="#111111", hair_style="short", faces=("shock",))
    x, y, z = loc
    for i in range(3):
        box("rayure", (0.92, 0.54, 0.08), (x, y, z + 1.05 + i * 0.25), "#ffffff", bevel=0.01, parent=c.hips)
    box("masque", (0.8, 0.05, 0.16), (x, y - 0.39, z + 2.15), "#111111", bevel=0.01, parent=c.head)
    box("sac", (0.5, 0.4, 0.5), (x + 0.7, y, z + 0.8), "#c9a14a", bevel=0.1, parent=c.armR)
    text("dollar", "$", (x + 0.7, y - 0.21, z + 0.8), size=0.3, color="#2e7d32", parent=c.armR)
    return c


def crowd(n, x0, x1, y0, y1, seed=1, faces=("smile", "gen_siuu", "gen_bark"), rot=0):
    r = random.Random(seed)
    out = []
    for i in range(n):
        out.append(B.passerby(f"pp{i}", (r.uniform(x0, x1), r.uniform(y0, y1), 0), seed * 31 + i,
                              faces=faces, rot=rot + r.uniform(-20, 20)))
    return out


def crosswalk(y, road_w=7):
    for i in range(6):
        box("zebra", (0.6, 2.4, 0.02), (-road_w / 2 + 0.7 + i * 1.15, y, 0.03), "#ffffff", bevel=0)


def ice_cream(parent, loc):
    x, y, z = loc
    g = L.empty("glace", loc, parent)
    L.cone("cornet", 0.12, 0.35, (x, y, z - 0.15), "#d9a04a", verts=10, parent=g, rot=(math.pi, 0, 0))
    s = sphere("boule", 0.15, (x, y, z + 0.08), "#f8bbd0", parent=g, seg=10)
    return g, s


def lamp_post(x, y):
    cyl("poteau", 0.1, 4.0, (x, y, 2.0), "#455a64", verts=10)
    sphere("lampe", 0.28, (x, y, 4.1), "#fff59d", emit=1.5, seg=10)


def poster(loc, title, color="#c8102e", rot_z=0, w=3.2, h=1.6, size=0.42):
    x, y, z = loc
    box("poster", (w, 0.08, h), loc, color, bevel=0.03, rot=(0, 0, math.radians(rot_z)))
    text("ptxt", title, (x, y - 0.06, z), size=size, color="#ffffff")


def confetti(n, f0, f1, area=(-4, 4, -1, 4), z=(6, 0)):
    r = random.Random(4)
    cols = ["#e53935", "#fdd835", "#43a047", "#1e88e5", "#fb8c00", "#8e24aa"]
    for i in range(n):
        x, y = r.uniform(area[0], area[1]), r.uniform(area[2], area[3])
        o = box("conf", (0.08, 0.02, 0.12), (x, y, z[0]), r.choice(cols), bevel=0)
        d = r.randint(0, 12)
        o.location.z = z[0] + 3; o.keyframe_insert("location", frame=f0 + d)
        o.location.z = z[1] + r.uniform(0, 1.5); o.location.x += r.uniform(-0.6, 0.6)
        o.keyframe_insert("location", frame=f1)
        o.rotation_euler = (0, 0, 0); o.keyframe_insert("rotation_euler", frame=f0 + d)
        o.rotation_euler = (r.uniform(4, 12), r.uniform(4, 12), 0); o.keyframe_insert("rotation_euler", frame=f1)


def sash(c, text_="MAIRE"):
    """Écharpe de maire (bleu-blanc-rouge simplifiée) en travers du torse."""
    x, y, z = c.c
    for k, col in enumerate(("#1e3a8a", "#ffffff", "#c8102e")):
        box(c.name + "_sash", (0.16, 0.56, 0.95), (x - 0.12 + k * 0.1, y, z - 0.75), col, bevel=0.01,
            parent=c.hips, rot=(0, math.radians(-35), 0))


# =================================================================== plans
def s01_maire(n):
    """0–3 s : place de la mairie, gros plan qui s'ouvre sur Ronaldo maire, clin d'œil."""
    s = "s01_maire"
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), faces=("rona_grin", "rona_wink", "rona_siuu"))
    ball((0.75, 2.2, 0.33))
    r.idle(1, n)
    r.set_face("rona_wink", F(s, w(7))); r.set_face("rona_grin", F(s, w(7)) + 10)
    cam = camera((0, 0.4, 2.3), (0, 2.6, 2.15), lens=40)
    cam_move(cam, 1, n, (0, 0.4, 2.3), (0, -4.2, 2.7), (0, 2.6, 2.15), (0, 3.6, 2.4))
    return n


def s02_regle(n):
    s = "s02_regle"
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), faces=("rona_grin", "rona_wink", "rona_siuu"))
    r.idle(1, n)
    for f in range(1, n + 1, 2):  # doigt levé : la règle
        r.armR.rotation_euler = (math.radians(-150), math.radians(10), 0); r.armR.keyframe_insert("rotation_euler", frame=f)
    r.set_face("rona_wink", F(s, w(16)))
    cam = camera((0.5, -0.3, 2.4), (0, 2.6, 2.1), lens=42)
    cam_move(cam, 1, n, (0.5, -0.3, 2.4), (0.2, 0.4, 2.3), (0, 2.6, 2.1), (0, 2.6, 2.1))
    return n


def s03_siuu(n):
    s = "s03_siuu"
    mairie_set()
    r = ronaldo((0, 2.6, 0.1), faces=("rona_grin", "rona_siuu", "rona_wink"))
    ball((0.9, 2.0, 0.33))
    siuu_at(r, s, ev("faire…"))
    cam = camera((0, -1.6, 2.2), (0, 2.6, 1.9), lens=30)
    land = F(s, ev("faire…") + 0.35)
    cam_move(cam, 1, land, (0, -1.6, 2.2), (0, -2.6, 2.4), (0, 2.6, 1.9), (0, 2.6, 2.1))
    L.shake(cam, land, land + 8, amp=0.08)
    return n


def s04_boulanger(n):
    s = "s04_boulanger"
    fl = B.bakery()
    B.animate_flames(fl, n)
    b = B.baker((-0.6, 0.6, 0), rot=0, faces=("mustache_smile", "mustache_siuu", "mustache_bark"))
    baguette(b.armR, (-0.0, 0.3, 0.95))
    for f in range(1, F(s, w(23)), 2):
        b.armR.rotation_euler = (math.radians(-80), 0, 0); b.armR.keyframe_insert("rotation_euler", frame=f)
    b.armR.rotation_euler = (math.radians(-170), 0, 0); b.armR.keyframe_insert("rotation_euler", frame=F(s, w(23)) + 3)
    siuu_at(b, s, ev("baguette…"), face0="mustache_smile", face1="mustache_siuu", height=1.0)
    cam = camera((-0.4, -4.8, 2.3), (-0.5, 0.8, 1.7), lens=30)
    land = F(s, ev("baguette…") + 0.35)
    L.shake(cam, land, land + 6, amp=0.06)
    return n


def s05_mamie(n):
    s = "s05_mamie"
    L.sun(); L.city_street(length=50, y0=-8, seed=5)
    crosswalk(2.0)
    m = mamie((-2.6, 2.0, 0.02), rot=-90)
    t_end = ev("route…") - 0.65
    m.walk(1, F(s, t_end), (-2.6, 2.0, 0.02), (2.3, 2.0, 0.02))
    m.root.rotation_euler[2] = math.radians(-90); m.root.keyframe_insert("rotation_euler", frame=F(s, t_end))
    siuu_at(m, s, ev("route…"), face0="mamie", face1="mamie_siuu", height=0.9)
    B.car((-1.2, -3.5, 0), color="#e53935", rot=0)
    cam = camera((0.0, -4.2, 2.1), (-0.5, 2.0, 1.3), lens=30)
    cam_move(cam, 1, n, (0.0, -4.2, 2.1), (1.0, -3.6, 2.0), (-0.5, 2.0, 1.3), (2.0, 2.0, 1.3))
    return n


def s06_bebe(n):
    s = "s06_bebe"
    B.maternity()
    bb = Char("bebe", (0, 1.0, 0.0), rot_z=0, skin="#f3d2b3", shirt="#bfe3ff", pants="#bfe3ff", shoes="#ffffff",
              hair="#c9a14a", hair_style="short", faces=("baby_happy", "baby_siuu"), scale=0.55)
    bb.idle(1, F(s, w(34)))
    bb.set_face("baby_happy", 1)
    # le rot : petit bond + bulle
    fr = F(s, w(34)) + 4
    bb.pose(fr, head=(-12, 0, 0), hips_z=0.05)
    bub = sphere("bulle", 0.12, (0.15, 0.6, 1.25), "#e3f2fd", seg=10)
    bub.scale = (0.01,) * 3; bub.keyframe_insert("scale", frame=fr - 1)
    bub.scale = (1.4,) * 3; bub.keyframe_insert("scale", frame=fr + 5)
    bub.scale = (0.01,) * 3; bub.keyframe_insert("scale", frame=fr + 9)
    siuu_at(bb, s, ev("rot…"), face0="baby_happy", face1="baby_siuu", height=0.8)
    p = B.passerby("papa", (1.4, 1.8, 0), 7, faces=("happy",), rot=-25)
    p.idle(1, n)
    cam = camera((0.2, -2.8, 1.4), (0.2, 1.2, 0.8), lens=32)
    return n


def s07_police(n):
    s = "s07_police"
    B.street(seed=9)
    v = voleur((1.4, 1.0, 0.02), rot=-90)
    c = cop((-1.8, 1.0, 0.02), rot=-90)
    t_catch = w(38) + 0.1
    v.walk(1, F(s, t_catch), (2.8, 1.0, 0.02), (0.8, 1.0, 0.02))
    c.walk(1, F(s, t_catch), (-2.6, 1.0, 0.02), (0.0, 1.0, 0.02))
    v.set_face("shock", 1)
    # menotté : le voleur se fige
    v.pose(F(s, t_catch) + 2, arms=(20, 20), arms_side=(-20, -20))
    c.root.rotation_euler[2] = math.radians(-90); c.root.keyframe_insert("rotation_euler", frame=F(s, t_catch))
    siuu_at(c, s, ev("police…"), face0="cop", face1="cop_siuu", height=1.1)
    cam = camera((0.4, -5.0, 2.0), (0.4, 1.0, 1.4), lens=30)
    return n


def s08_speed_arrive(n):
    s = "s08_speed_arrive"
    B.street(seed=4)
    sp = speed((0, 18, 0.02), rot=180)
    t_in = w(48) - 0.1
    for f in range(1, F(s, t_in) + 1, 2):  # course rapide depuis le fond
        u = (f - 1) / max(1, F(s, t_in) - 1); t = f / FPS; si = math.sin(t * 18)
        sp.root.location = (0, 18 - 16.5 * u, 0.02); sp.root.keyframe_insert("location", frame=f)
        sp.pose(f, arms=(50 * si, -50 * si), legs=(-45 * si, 45 * si), hips_rot=(12, 0, 0))
    # salto arrière sur « IShowSpeed »
    f1 = F(s, t_in)
    R = sp.root
    R.rotation_euler = (0, 0, math.pi); R.keyframe_insert("rotation_euler", frame=f1)
    R.location = (0, 1.5, 0.02); R.keyframe_insert("location", frame=f1)
    R.location = (0, 1.5, 1.6); R.keyframe_insert("location", frame=f1 + 6)
    R.rotation_euler = (-math.pi, 0, math.pi); R.keyframe_insert("rotation_euler", frame=f1 + 6)
    R.location = (0, 1.5, 0.02); R.keyframe_insert("location", frame=f1 + 12)
    R.rotation_euler = (-2 * math.pi, 0, math.pi); R.keyframe_insert("rotation_euler", frame=f1 + 12)
    sp.set_face("speed_hype", f1 + 12)
    sp.pose(f1 + 12, arms=(-150, -150), arms_side=(25, 25), hips_z=-0.08)
    sp.pose(f1 + 18, arms=(-160, -160), arms_side=(30, 30))
    cam = camera((0, -3.5, 2.0), (0, 6, 1.6), lens=32)
    cam_move(cam, f1, f1 + 14, (0, -3.5, 2.0), (0, -1.6, 2.1), (0, 6, 1.6), (0, 1.5, 2.1))
    return n


def s09_speed_tout(n):
    """« Il faisait des SIUUU pour tout » : trois mini-SIUUU (porte, chaussure, bus)."""
    s = "s09_speed_tout"
    B.street(seed=6)
    sp = speed((0, 1.5, 0.02), rot=0)
    sp.set_face("speed_grin", 1)
    siuu(sp, F(s, w(53)) - 14, face0="speed_grin", face1="speed_hype", height=1.0)
    siuu(sp, F(s, w(59)) - 14, face0="speed_grin", face1="speed_hype", height=0.7, set_face0=False)
    for i in range(3):
        B.passerby(f"tm{i}", (-2.2 + i * 2.2, 4.0, 0.02), 40 + i, faces=("shock",), rot=180 + 10 * (i - 1))
    cam = camera((0.3, -3.2, 2.0), (0, 2.5, 1.7), lens=30)
    return n


def s10_glace(n):
    s = "s10_glace"
    B.street(seed=7)
    sp = speed((0, 1.5, 0.02), rot=0)
    g, boule = ice_cream(sp.armR, (0.52, 1.35, 1.0))
    for f in range(1, F(s, w(62)), 2):
        sp.armR.rotation_euler = (math.radians(-70), 0, 0); sp.armR.keyframe_insert("rotation_euler", frame=f)
    # la boule tombe
    fd = F(s, w(62)) + 3
    boule.keyframe_insert("location", frame=fd)
    m = boule.matrix_world.copy()
    bpy.context.view_layer.update()
    boule.location.z -= 1.0; boule.location.y -= 0.6; boule.keyframe_insert("location", frame=fd + 8)
    boule.scale = (1, 1, 1); boule.keyframe_insert("scale", frame=fd + 7)
    boule.scale = (1.6, 1.6, 0.3); boule.keyframe_insert("scale", frame=fd + 9)
    sp.set_face("speed_shock", fd + 2)
    siuu_at(sp, s, ev("glace…"), face0="speed_shock", face1="speed_hype", height=1.2, set_face0=False)
    cam = camera((0.6, -3.0, 1.8), (0, 1.5, 1.4), lens=34)
    return n


def s11_poteau(n):
    s = "s11_poteau"
    B.street(seed=3)
    lamp_post(0.6, -0.3)
    sp = speed((0.6, 3.6, 0.02), rot=0)
    t_hit = w(69) + 0.1
    sp.walk(1, F(s, t_hit), (0.6, 3.6, 0.02), (0.6, 0.12, 0.02))
    fh = F(s, t_hit)
    sp.set_face("speed_shock", fh)
    sp.pose(fh + 2, head=(-18, 0, 0), arms=(30, 30), hips_rot=(12, 0, 0))
    sp.root.location = (0.6, 0.5, 0.02); sp.root.keyframe_insert("location", frame=fh + 4)
    siuu_at(sp, s, ev("poteau…"), face0="speed_shock", face1="speed_hype", height=1.0, set_face0=False)
    cam = camera((2.4, -3.4, 2.0), (0.6, 0.8, 1.6), lens=30)
    L.shake(cam, fh, fh + 6, amp=0.07)
    return n


def s12_aboie(n):
    s = "s12_aboie"
    mairie_set()
    sp = speed((0, 2.4, 0.1), rot=0)
    sp.idle(1, F(s, ev("aboyait.")) - 2)
    sp.set_face("speed_hype", 1)
    for f in range(1, F(s, ev("aboyait.")), 2):  # trop content : il sautille
        t = f / FPS
        sp.pose(f, arms=(-140, -140), arms_side=(25, 25), hips_z=0.06 * abs(math.sin(t * 9)))
    fb = F(s, ev("aboyait."))
    bark(sp, fb, "speed_bark")
    bark(sp, fb + 10, "speed_bark")
    cam = camera((0.3, 0.2, 2.3), (0, 2.4, 2.0), lens=36)
    cam_move(cam, fb - 4, fb + 6, (0.3, 0.2, 2.3), (0.2, 1.0, 2.2), (0, 2.4, 2.05), (0, 2.4, 2.1))
    L.shake(cam, fb, fb + 18, amp=0.05)
    return n


def s13_ville_imite(n):
    s = "s13_ville_imite"
    mairie_set()
    cr = crowd(9, -4.5, 4.5, -0.5, 3.5, seed=3, faces=("smile", "gen_siuu"))
    r = random.Random(8)
    for i, c in enumerate(cr):
        f0 = 2 + r.randint(0, 14)
        siuu(c, f0, face0="smile", face1="gen_siuu", height=r.uniform(0.7, 1.2))
        if n > f0 + 40:
            siuu(c, f0 + 26, face0="gen_siuu", face1="gen_siuu", height=r.uniform(0.6, 1.0), set_face0=False)
    cam = camera((0, -7.5, 3.6), (0, 2.0, 1.4), lens=28)
    cam_move(cam, 1, n, (0, -7.5, 3.6), (0, -6.0, 3.0), (0, 2.0, 1.4), (0, 2.0, 1.6))
    return n


def s14_statue(n):
    """La statue pivote et se tourne vers Speed."""
    s = "s14_statue"
    mairie_no_statue()
    st = statue_char(rot=15)
    sp = speed((1.6, 3.0, 0.1), rot=-20)
    sp.set_face("speed_grin", 1)
    sp.idle(1, n)
    R = st.root
    fa, fb = F(s, w(92)), F(s, w(94)) + 4
    R.rotation_euler[2] = math.radians(15); R.keyframe_insert("rotation_euler", frame=fa)
    R.rotation_euler[2] = math.radians(-70); R.keyframe_insert("rotation_euler", frame=fb)
    cam = camera((0.2, -3.4, 2.8), (-0.2, 4.4, 2.3), lens=28)
    return n


def s15_election(n):
    s = "s15_election"
    mairie_set()
    poster((-3.3, 4.3, 2.2), "VOTE SPEED", color="#111111", w=2.4, h=1.1, size=0.34)
    poster((3.3, 4.3, 2.2), "VOTE RONALDO", color="#c8102e", w=2.6, h=1.1, size=0.28)
    sp = speed((-1.4, 2.4, 0.1), rot=15)
    r = ronaldo((1.4, 2.4, 0.1), rot=-15, faces=("rona_grin", "rona_shock", "rona_siuu"))
    sp.set_face("speed_hype", 1)
    for f in range(1, n + 1, 2):
        t = f / FPS
        sp.pose(f, arms=(-150, -40), arms_side=(20, 5), hips_z=0.04 * abs(math.sin(t * 8)))
    r.idle(1, n)
    r.set_face("rona_shock", F(s, w(102)))
    cam = camera((0, -5.2, 2.4), (0, 2.6, 1.9), lens=28)
    cam_move(cam, 1, n, (0, -5.2, 2.4), (0, -4.4, 2.3), (0, 2.6, 1.9), (0, 2.6, 1.9))
    return n


def s16_face_a_face(n):
    s = "s16_face_a_face"
    mairie_set()
    cr = crowd(10, -5, 5, -3.5, -1.5, seed=5, faces=("happy",), rot=0)
    for c in cr:
        c.root.rotation_euler[2] = math.pi
    sp = speed((-1.2, 1.4, 0.1), rot=-90 + 180)
    r = ronaldo((1.2, 1.4, 0.1), rot=90, faces=("rona_grin", "rona_siuu", "rona_shock"))
    sp.root.rotation_euler[2] = math.radians(-90); r.root.rotation_euler[2] = math.radians(90)
    sp.set_face("speed_hype", 1)
    sp.idle(1, n); r.idle(1, n)
    cam = camera((0, -4.4, 2.3), (0, 1.4, 1.9), lens=28)
    cam_move(cam, 1, n, (0, -4.4, 2.3), (0, -3.2, 2.2), (0, 1.4, 1.9), (0, 1.4, 2.0))
    return n


def s17_ronaldo_siuu(n):
    s = "s17_ronaldo_siuu"
    mairie_set()
    cr = crowd(10, -5, 5, -4, -2, seed=6, faces=("happy", "gen_siuu"), rot=0)
    for c in cr:
        c.root.rotation_euler[2] = math.pi
    r = ronaldo((0, 2.4, 0.1), faces=("rona_grin", "rona_siuu", "rona_wink"))
    # élan : petits pas sur place
    fl = F(s, ev("parfaite…") + 0.35)
    for f in range(1, fl - 21, 2):
        t = f / FPS; si = math.sin(t * 10)
        r.pose(f, arms=(20 * si, -20 * si), legs=(-15 * si, 15 * si))
    r.set_face("rona_wink", F(s, w(112)))
    siuu_at(r, s, ev("parfaite…"), height=1.7)
    for c in cr:
        c.set_face("gen_siuu", fl + 2)
    cam = camera((0, -3.0, 1.2), (0, 2.4, 2.4), lens=24)
    cam_move(cam, 1, fl, (0, -3.0, 1.2), (0, -2.0, 1.1), (0, 2.4, 2.4), (0, 2.4, 2.6))
    L.shake(cam, fl, fl + 8, amp=0.1)
    return n


def s18_speed_vrille(n):
    s = "s18_speed_vrille"
    mairie_set()
    r = ronaldo((0.8, 2.4, 0.1), faces=("rona_grin", "rona_shock", "rona_siuu"))
    r.idle(1, n)
    sp = speed((-5, 2.4, 0.1), rot=-90)
    sp.root.rotation_euler[2] = math.radians(-90)
    fr = F(s, w(117)); fs = F(s, w(118)); fv = F(s, w(120)); fl = F(s, w(125)) + 3
    for f in range(1, fs, 2):  # course
        u = (f - 1) / max(1, fs - 1); t = f / FPS; si = math.sin(t * 18)
        sp.root.location = (-5 + 3.5 * u, 2.4, 0.1); sp.root.keyframe_insert("location", frame=f)
        sp.pose(f, arms=(50 * si, -50 * si), legs=(-45 * si, 45 * si), hips_rot=(12, 0, 0))
    sp.set_face("speed_hype", fs)
    R = sp.root
    R.location = (-1.5, 2.4, 0.1); R.keyframe_insert("location", frame=fs)
    R.rotation_euler = (0, 0, math.radians(-90)); R.keyframe_insert("rotation_euler", frame=fs)
    sp.pose(fs, arms=(-160, -160), legs=(-30, -30))
    # salto + double vrille, très haut
    R.location = (-0.4, 2.4, 3.2); R.keyframe_insert("location", frame=(fs + fl) // 2)
    R.rotation_euler = (0, -2 * math.pi, math.radians(-90) + 4 * math.pi); R.keyframe_insert("rotation_euler", frame=fl - 2)
    # atterrit sur le maire
    R.location = (0.75, 2.4, 1.15); R.keyframe_insert("location", frame=fl)
    sp.pose(fl, arms=(25, 25), arms_side=(-35, -35), hips_z=-0.12)
    sp.set_face("speed_grin", fl)
    r.set_face("rona_shock", fl - 6)
    r.root.scale = (1, 1, 1); r.root.keyframe_insert("scale", frame=fl - 1)
    r.root.scale = (1.25, 1.25, 0.45); r.root.keyframe_insert("scale", frame=fl + 1)
    cam = camera((0, -6.0, 2.6), (-0.5, 2.4, 2.0), lens=30)
    cam_move(cam, fs, fl, (0, -6.0, 2.6), (0.4, -4.2, 2.4), (-0.5, 2.4, 2.4), (0.6, 2.4, 1.6))
    L.shake(cam, fl, fl + 10, amp=0.12)
    return n


def s19_victoire(n):
    s = "s19_victoire"
    mairie_no_statue()
    st = statue_char(rot=0)
    sp = speed((0, 2.4, 0.1))
    sash(sp)
    sp.set_face("speed_hype", 1)
    for f in range(1, n + 1, 2):
        t = f / FPS
        sp.pose(f, arms=(-160, -160), arms_side=(25, 25), hips_z=0.06 * abs(math.sin(t * 8)))
    confetti(60, 1, n)
    cam = camera((0, -3.2, 2.2), (0, 2.4, 2.0), lens=32)
    return n


def s20_loi(n):
    s = "s20_loi"
    mairie_set()
    poster((0, 6.5, 4.35), "LOI N°1 : ABOYER", color="#111111", w=5.2, h=1.0, size=0.42)
    box("pupitre", (1.0, 0.6, 1.1), (0, 1.9, 0.6), "#8d6e63", bevel=0.05)
    sp = speed((0, 2.5, 0.1))
    sash(sp)
    sp.idle(1, n)
    sp.set_face("speed_grin", 1)
    sp.set_face("speed_bark", F(s, w(147)))
    cam = camera((0, -2.4, 2.4), (0, 3.0, 2.6), lens=30)
    cam_move(cam, 1, n, (0, -2.4, 2.4), (0, -1.2, 2.3), (0, 3.0, 2.6), (0, 2.5, 2.2))
    return n


def s21_boulanger_wouf(n):
    s = "s21_boulanger_wouf"
    fl = B.bakery(); B.animate_flames(fl, n)
    b = B.baker((-0.6, 0.6, 0), rot=0, faces=("mustache_smile", "mustache_bark"))
    baguette(b.armR, (-0.0, 0.3, 0.95))
    b.idle(1, F(s, ev("boulanger…")) - 2)
    bark(b, F(s, ev("boulanger…")), "mustache_bark")
    camera((-0.5, -2.2, 2.1), (-0.6, 0.6, 1.9), lens=32)
    return n


def s22_mamie_wouf(n):
    s = "s22_mamie_wouf"
    L.sun(); L.city_street(length=50, y0=-8, seed=5)
    crosswalk(2.0)
    m = mamie((0, 2.0, 0.02))
    m.idle(1, F(s, ev("mamie…")) - 2)
    bark(m, F(s, ev("mamie…")), "mamie_bark")
    camera((0.3, -0.6, 2.1), (0, 2.0, 1.9), lens=34)
    return n


def s23_police_wouf(n):
    s = "s23_police_wouf"
    B.street(seed=9)
    c = cop((0, 1.5, 0.02))
    c.idle(1, F(s, ev("police…", 2)) - 2)
    bark(c, F(s, ev("police…", 2)), "cop_bark")
    camera((0.3, -0.9, 2.2), (0, 1.5, 2.0), lens=34)
    return n


def s24_ronaldo_seul(n):
    s = "s24_ronaldo_seul"
    B.street(seed=2)
    r = ronaldo((0, 1.5, 0.02), faces=("rona_sad", "rona_siuu", "rona_shock"), armband=False)
    r.set_face("rona_sad", 1)
    for f in range(1, F(s, w(162)) - 4, 2):
        t = f / FPS
        r.pose(f, arms=(5, 5), head=(14 + 2 * math.sin(t * 2), 0, 0), hips_z=-0.04)
    # tout petit siu : mini-saut
    fs = F(s, w(162))
    R = r.root
    R.location = (0, 1.5, 0.02); R.keyframe_insert("location", frame=fs - 2)
    r.set_face("rona_siuu", fs)
    R.location = (0, 1.5, 0.22); R.keyframe_insert("location", frame=fs + 4)
    R.location = (0, 1.5, 0.02); R.keyframe_insert("location", frame=fs + 8)
    r.pose(fs + 8, arms=(12, 12), arms_side=(-12, -12))
    r.set_face("rona_shock", fs + 14)
    # la voiture de police déboule
    car = B.car((-9, -1.5, 0), color="#1f3b73", rot=-90)
    sphere("gyro", 0.15, (-9, -1.5, 1.55), "#2962ff", emit=4, seg=8, parent=car if car else None)
    if car:
        car.location = (-14, -1.5, 0); car.keyframe_insert("location", frame=fs + 6)
        car.location = (-1.5, -1.5, 0); car.keyframe_insert("location", frame=n)
    cam = camera((1.4, -4.2, 1.9), (0, 1.5, 1.6), lens=32)
    cam_move(cam, 1, fs, (1.4, -4.2, 1.9), (0.8, -2.6, 1.9), (0, 1.5, 1.6), (0, 1.5, 1.7))
    return n


def s25_amende(n):
    s = "s25_amende"
    B.street(seed=2)
    r = ronaldo((0.5, 1.5, 0.02), rot=-30, faces=("rona_shock", "rona_sad"), armband=False)
    c = cop((-0.8, 1.3, 0.02), rot=40)
    c.set_face("cop_angry", 1)
    tk = box("ticket", (0.5, 0.03, 0.7), (-0.2, 1.0, 1.5), "#fff8e1", bevel=0.01, parent=c.armR)
    text("tktxt", "AMENDE", (-0.2, 0.98, 1.6), size=0.12, color="#c8102e", parent=c.armR)
    c.pose(1, arms=(0, -80)); c.pose(n, arms=(0, -90))
    r.idle(1, n)
    camera((0, -2.6, 2.0), (0, 1.4, 1.8), lens=32)
    return n


def s26_ronaldo_wouf(n):
    s = "s26_ronaldo_wouf"
    mairie_no_statue()
    st = statue_char(rot=0)  # la statue… a toujours SA pose
    r = ronaldo((0, 2.4, 0.1), faces=("rona_sad", "rona_bark"), armband=False)
    r.set_face("rona_sad", 1)
    r.idle(1, F(s, ev("aboyé.")) - 2, amp=0.5)
    bark(r, F(s, ev("aboyé.")), "rona_bark")
    bark(r, F(s, ev("aboyé.")) + 10, "rona_bark")
    cam = camera((0, -1.0, 2.3), (0, 2.4, 2.1), lens=36)
    cam_move(cam, 1, n, (0, -1.0, 2.3), (0, 0.6, 2.25), (0, 2.4, 2.1), (0, 2.4, 2.15))
    return n


SHOTS = {k: globals()[k] for k, a, b in EDIT}

if __name__ == "__main__" and SHOT:
    sc = L.reset(sky="#a9d8ff")
    if SHOT not in ("s04_boulanger", "s06_bebe", "s21_boulanger_wouf"):
        L.sun(2.6) if SHOT.startswith(("s01", "s02", "s03", "s12", "s13", "s14", "s15", "s16", "s17", "s18", "s19", "s20", "s26")) else None
    n = N(SHOT)
    SHOTS[SHOT](n)
    sc.eevee.taa_render_samples = 8
    sc.eevee.use_soft_shadows = False
    sc.eevee.use_gtao = False
    sc.eevee.shadow_cascade_size = '1024'
    L.setup_render(sc, 720, 1280, frames=n, out=OUT)
    sc.render.fps = 24
    if STILL:
        sc.frame_set(STILL)
        sc.render.filepath = os.path.join(OUT, f"{SHOT}_{STILL}.png")
        bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)
