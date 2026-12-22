#!/usr/bin/env python3
"""Décors 3D originaux rendus avec Blender (module bpy), en 1080x1920.

Usage : python outils/decors.py <scene>[,<scene>...] <dossier_sortie> [--pct 100] [--samples 48] [--threads 2]
Chaque scène peut avoir plusieurs caméras : <scene>.jpg, <scene>_b.jpg...
"""
import argparse, math, random
from contextlib import contextmanager
from pathlib import Path
import bpy, bmesh
from mathutils import Matrix, Vector, noise

R = random.Random(7)
G = [Matrix()]
MATS, MESH = {}, {}


# ---------- outils ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear(); MESH.clear(); G[:] = [Matrix()]; R.seed(7)

@contextmanager
def at(x=0, y=0, z=0, rot=0, s=1):
    G.append(G[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Scale(s, 4))
    yield
    G.pop()

def rgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]

def mat(h, rough=.6, emit=0, metal=0, bump=0):
    k = (h, rough, emit, metal, bump)
    if k not in MATS:
        m = bpy.data.materials.new(str(k)); m.use_nodes = True
        n, l = m.node_tree.nodes, m.node_tree.links
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = rgb(h)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = rgb(h)
            b.inputs["Emission Strength"].default_value = emit
        if bump:
            t, bu = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump")
            t.inputs["Scale"].default_value = bump
            bu.inputs["Strength"].default_value = .35
            l.new(t.outputs[0], bu.inputs["Height"]); l.new(bu.outputs[0], b.inputs["Normal"])
        MATS[k] = m
    return MATS[k]

def plaid(a, c, n=7):
    m = bpy.data.materials.new("plaid"); m.use_nodes = True
    N, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in N if x.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .95
    tc, sep = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeSeparateXYZ")
    l.new(tc.outputs["UV"], sep.inputs[0])
    out = []
    for ax in "XY":
        mu, fr, lt = (N.new("ShaderNodeMath") for _ in range(3))
        mu.operation, fr.operation, lt.operation = "MULTIPLY", "FRACT", "LESS_THAN"
        mu.inputs[1].default_value = n; lt.inputs[1].default_value = .4
        l.new(sep.outputs[ax], mu.inputs[0]); l.new(mu.outputs[0], fr.inputs[0]); l.new(fr.outputs[0], lt.inputs[0])
        out.append(lt)
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"
    l.new(out[0].outputs[0], ad.inputs[0]); l.new(out[1].outputs[0], ad.inputs[1])
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 2
    l.new(ad.outputs[0], dv.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = rgb(a); cr.color_ramp.elements[1].color = rgb(c)
    l.new(dv.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], b.inputs["Base Color"])
    return m

def neige_tele(force=3):
    m = bpy.data.materials.new("static"); m.use_nodes = True
    N, l = m.node_tree.nodes, m.node_tree.links
    b = next(x for x in N if x.type == "BSDF_PRINCIPLED")
    tc, v, w = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeVectorMath"), N.new("ShaderNodeTexWhiteNoise")
    v.operation = "SNAP"; v.inputs[1].default_value = (.012,) * 3
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (.02, .03, .05, 1); cr.color_ramp.elements[1].color = (.6, .75, 1, 1)
    l.new(tc.outputs["Object"], v.inputs[0]); l.new(v.outputs[0], w.inputs[0]); l.new(w.outputs[0], cr.inputs[0])
    l.new(cr.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = force
    return m

def obj(me, m, M=Matrix(), smooth=False):
    o = bpy.data.objects.new("o", me)
    if not me.materials: me.materials.append(m)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o.matrix_world = G[-1] @ M
    bpy.context.scene.collection.objects.link(o)
    return o

def mesh(key, fn):
    if key not in MESH:
        bm = bmesh.new(); fn(bm); me = bpy.data.meshes.new(str(key)); bm.to_mesh(me); bm.free(); MESH[key] = me
    return MESH[key]

def rotm(r): return Matrix.Rotation(math.radians(r[2]), 4, "Z") @ Matrix.Rotation(math.radians(r[1]), 4, "Y") @ Matrix.Rotation(math.radians(r[0]), 4, "X")

def box(x, y, z, sx, sy, sz, m, bev=.02, rot=(0, 0, 0)):
    """Boîte centrée en x,y ; z = dessous."""
    def f(bm):
        bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((sx, sy, sz, 1)))
        if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bev, .49 * min(sx, sy, sz)), segments=3, affect="EDGES", profile=.5)
    return obj(mesh(("b", sx, sy, sz, bev), f), m, Matrix.Translation((x, y, z + sz / 2)) @ rotm(rot))

def cone(x, y, z, r1, r2, h, m, seg=32, rot=(0, 0, 0)):
    f = lambda bm: bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=h)
    o = obj(mesh(("c", r1, r2, h, seg), f), m, Matrix.Translation((x, y, z)) @ rotm(rot) @ Matrix.Translation((0, 0, h / 2)))
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o

def ball(x, y, z, r, m, sub=2, sq=(1, 1, 1)):
    f = lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
    return obj(mesh(("s", sub), f), m, Matrix.Translation((x, y, z)) @ Matrix.Diagonal((r * sq[0], r * sq[1], r * sq[2], 1)), True)

def prism(x, y, z, w, d, h, m):
    """Toit à deux pans, pignon face caméra (-y)."""
    def f(bm):
        v = [bm.verts.new(p) for p in [(-w/2, -d/2, 0), (w/2, -d/2, 0), (0, -d/2, h), (-w/2, d/2, 0), (w/2, d/2, 0), (0, d/2, h)]]
        for i in [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (2, 1, 4, 5), (0, 3, 4, 1)]: bm.faces.new([v[k] for k in i])
    return obj(mesh(("p", w, d, h), f), m, Matrix.Translation((x, y, z)))

def tube(pts, r, m, cyclic=False):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3
    s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = cyclic
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m)
    o = bpy.data.objects.new("t", c); o.matrix_world = G[-1]; bpy.context.scene.collection.objects.link(o)

def grille(x, y, z, sx, sy, fn, m, n=80):
    """Surface ondulée z = fn(x, y), avec UV."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    v = [[bm.verts.new((sx * (i / n - .5), sy * (j / n - .5), fn(sx * (i / n - .5), sy * (j / n - .5)))) for j in range(n + 1)] for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            f = bm.faces.new((v[i][j], v[i + 1][j], v[i + 1][j + 1], v[i][j + 1]))
            for lo, (a, b) in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lo[uv].uv = ((i + a) / n, (j + b) / n)
    me = bpy.data.meshes.new("g"); bm.to_mesh(me); bm.free()
    return obj(me, m, Matrix.Translation((x, y, z)), True)

def lampe(x, y, z, watts, col="ffc27a", size=.5, cible=None):
    d = bpy.data.lights.new("l", "AREA" if cible else "POINT"); d.energy = watts; d.color = rgb(col)[:3]
    if cible: d.size = size
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new("l", d)
    p = G[-1] @ Vector((x, y, z)); o.location = p
    if cible: o.rotation_euler = (G[-1] @ Vector(cible) - p).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)

def ciel(h, force=1):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value = rgb(h); b.inputs[1].default_value = force

def cam(pos, vise, focale=35, flou=None):
    c = bpy.data.cameras.new("c"); c.lens = focale; c.sensor_fit = "VERTICAL"; c.sensor_height = 36; c.clip_end = 500
    if flou: c.dof.use_dof = True; c.dof.aperture_fstop = flou; c.dof.focus_distance = (Vector(vise) - Vector(pos)).length
    o = bpy.data.objects.new("c", c); o.location = pos
    o.rotation_euler = (Vector(vise) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)
    return o


# ---------- objets ----------
COUL = ["ff3b2f", "ffb02e", "37c871", "3d8bff", "ff5fa2"]
CHAUD = "ffb45e"

def guirlande(a, b, fleche=.3, n=14, r=.035, emit=6, couleurs=COUL):
    a, b = Vector(a), Vector(b)
    p = [a.lerp(b, i / n) - Vector((0, 0, fleche * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    tube(p, r * .25, mat("0c1a10"))
    emit = min(emit, 7)
    for i, q in enumerate(p): ball(q.x, q.y, q.z - r, r, mat(couleurs[i % len(couleurs)], .3, emit))

def sapin(h=2.4, lum=True, neige=False, et=5):
    cone(0, 0, 0, h * .04, h * .04, h * .15, mat("4a2f1c"))
    for k in range(et):
        t = k / et; r = h * .34 * (1 - t * .82); z = h * (.12 + t * .74); hh = h * .32
        cone(0, 0, z, r, r * .12, hh, mat("1d4a2c" if k % 2 else "235634", .9, bump=60), 40)
        if neige: cone(0, 0, z + hh * .42, r * .62, r * .1, hh * .62, mat("eef4ff", .8), 40)
        if lum:
            for i in range(int(18 * (1 - t * .7))):
                a = i * 2.4 + k; f = R.uniform(.08, .85); rr = r * (1 - f * .88) + h * .008
                x, y, zz = rr * math.cos(a), rr * math.sin(a), z + hh * f
                if i % 4: ball(x, y, zz, h * .0095, mat("ffcf7d", .3, 25))
                else: ball(x, y, zz, h * .024, mat(R.choice(["c8202a", "d9a43a", "2f6fb5"]), .15, 0, .6))
    if lum: ball(0, 0, h * 1.05, h * .035, mat("ffd36b", .3, 18))

def cadeau(x, y, s, c1, c2, rot=0):
    with at(x, y, 0, rot):
        box(0, 0, 0, s, s, s * .8, mat(c1, .5)); box(0, 0, 0, s * 1.02, s * .16, s * .82, mat(c2, .3), .005); box(0, 0, 0, s * .16, s * 1.02, s * .82, mat(c2, .3), .005)
        for q in (-1, 1): ball(q * s * .13, 0, s * .88, s * .13, mat(c2, .3), sq=(1, .5, .6))

def canape(c, w=2.1, coussins=()):
    m = mat(c, .95, bump=180)
    box(0, 0, .12, w, .95, .32, m, .08); box(0, .38, .3, w, .3, .75, m, .12)
    for q in (-1, 1):
        box(q * w / 2, 0, .12, .26, 1, .58, m, .11); box(q * w * .235, -.06, .4, w * .46, .78, .2, m, .08)
        for y in (-.38, .38): cone(q * w * .45, y, 0, .035, .045, .14, mat("3a2416"))
    for i, k in enumerate(coussins): box((i - .5 * (len(coussins) - 1)) * w * .55, .13, .58, .46, .17, .44, mat(k, .95, bump=120), .08, (-14, 0, R.uniform(-9, 9)))

def tele(ecran, w=1.0):
    box(0, 0, .5, w, .6, w * .8, mat("4b2e1d", .45), .06); box(-w * .1, -.29, .5 + w * .1, w * .72, .05, w * .6, mat("15120f", .4), .05)
    box(-w * .1, -.31, .5 + w * .14, w * .64, .05, w * .52, ecran, .045)
    for i in range(3): cone(w * .39, -.3, .62 + w * (.2 + i * .17), .04, .035, .05, mat("d8c08a", .3, 0, .8), 20, (90, 0, 0))
    for q in (-1, 1): tube([(0, 0, .5 + w * .8), (q * .35, 0, .5 + w * 1.35)], .008, mat("bbbbbb", .2, 0, 1))
    box(0, 0, 0, w * 1.5, .6, .5, mat("6b4327", .5), .02)

def piece(mur="5a2f33", sol="6b4327", w=5, d=5, h=6):
    lampe(0, -d * .6, 3.6, 170, "ffdcb8", 2.5, (0, 1, 1.2))
    box(0, d / 2, 0, w, .1, h, mat(mur, .9), 0)
    for q in (-1, 1): box(q * w / 2, 0, 0, .1, d, h, mat(mur, .9), 0)
    box(0, d / 2 - .07, 0, w, .05, .16, mat("e6d9c4"), .01)
    n = int(w / .22)
    for i in range(n): box(-w / 2 + (i + .5) * w / n, 0, -.05, w / n - .008, d, .05, mat([sol, "744a2c", "623c22"][i % 3], .35), .004)

def fenetre(x, y, z, w, h, lum=2.5, cadre="f2ece0", col=CHAUD):
    box(x, y, z, w, .06, h, mat(col, .4, lum), 0)
    for q in (-.5, 0, .5): box(x + q * w, y - .04, z, .05, .05, h, mat(cadre), 0)
    for q in (0, .5, 1): box(x, y - .04, z + q * h - .025, w + .05, .05, .05, mat(cadre), 0)

def maison(w, d, h, mur, toit="4a4f5c", neige=True, lum=2.5, guir=True, pente=.62, porte="8c2f2a"):
    box(0, 0, 0, w, d, h, mat(mur, .85), .01)
    prism(0, 0, h, w, d, w * pente * .97, mat(mur, .85)); 
    e = w * pente
    for q in (-1, 1):
        L = math.hypot(w / 2 + .25, (w / 2 + .25) * 2 * pente); a = math.degrees(math.atan(2 * pente))
        cx = q * (w / 4 + .06); cz = h + e / 2
        box(cx, 0, cz - .02, L, d + .5, .1, mat(toit), .01, (0, q * a, 0))
        if neige: box(cx + q * .06, 0, cz + .1, L * 1.0, d + .56, .17, mat("eef4ff", .8), .07, (0, q * a, 0))
        if guir:
            z0 = h - .25 * 2 * pente
            guirlande((q * (w / 2 + .25), -d / 2 - .3, z0), (0, -d / 2 - .3, h + e), .06, 12, .05, 16)
    for q in (-1, 1): fenetre(q * w * .3, -d / 2, h * .32, w * .2, h * .4, lum)
    fenetre(0, -d / 2, h * 1.08, w * .2, h * .3, lum)
    box(0, -d / 2, 0, w * .17, .08, h * .62, mat(porte, .4), .01)
    ball(0, -d / 2 - .1, h * .43, .0001, mat("1d4a2c"))
    tube([(w * .055 * math.cos(t / 3), -d / 2 - .1, h * .43 + w * .055 * math.sin(t / 3)) for t in range(19)], w * .017, mat("245c35", .9), True)
    box(w * .28, d * .15, h + e * .3, w * .11, w * .11, e * .75, mat("7d4a3c", .9)); 
    if neige: box(w * .28, d * .15, h + e * 1.05, w * .13, w * .13, .12, mat("eef4ff"), .05)

def sol_neige(t=60, a=.18, y=15):
    grille(0, y, 0, t, t, lambda x, y: a * noise.noise(Vector((x * .35, y * .35, 1))) - a * .3, mat("e6eefc", .85, bump=25), 90)

def allee(x, y, w, l, a=.18, y0=15, t=60):
    f = lambda u, v: a * noise.noise(Vector(((u + x) * .35, (v + y - y0) * .35, 1))) - a * .3 + .035 - .09 * (abs(u) > w * .47)
    grille(x, y, 0, w, l, f, mat("9fabc8", .8), 120)

def flocons(n, x, y, z, r=.018):
    for _ in range(n): ball(R.uniform(*x), R.uniform(*y), R.uniform(*z), r * R.uniform(.5, 1.3), mat("ffffff", .5, .5), 1)

def mug(x, y, z, c, rot=0, s=1):
    with at(x, y, z, rot, s):
        cone(0, 0, 0, .13, .145, .3, mat(c, .25)); cone(0, 0, .285, .125, .125, .017, mat("3a1d10", .15))
        tube([(.15 + .085 * math.cos(t), 0, .15 + .085 * math.sin(t)) for t in [i * .5 for i in range(13)]], .022, mat(c, .25), True)
        for k, (a, b, r) in enumerate([(-.04, 0, .04), (.05, .02, .035), (0, -.05, .035)]): ball(a, b, .305, r, mat("fff6ea", .8), sq=(1, 1, .6))

def telephone(c):
    box(0, 0, 0, .62, .72, .17, mat(c, .35), .06, (0, 0, 0)); box(0, .16, .15, .3, .16, .07, mat(c, .35), .03)
    for i in range(3):
        for j in range(4): box(-.12 + i * .12, -.24 + j * .085, .165, .085, .06, .025, mat("f3ead8", .4), .012)
    box(0, .2, .25, .84, .13, .09, mat(c, .3), .045)
    for q in (-1, 1): box(q * .35, .2, .17, .2, .2, .13, mat(c, .3), .06)
    tube([(-.42 - .03 * t + .035 * math.cos(t * 3), .2 - .055 * t, .1 + .035 * math.sin(t * 3)) for t in [i * .15 for i in range(75)]], .01, mat(c, .4))

def dossiers(x, y, z, n, rot=0):
    for i in range(n):
        e = R.uniform(.035, .075)
        box(x + R.uniform(-.03, .03), y + R.uniform(-.03, .03), z, .62, .46, e * .7, mat("f1ece0", .9), .002, (0, 0, rot + R.uniform(-7, 7)))
        box(x, y, z + e * .7, .66, .5, e * .3, mat(R.choice(["d9b36c", "c99a55", "a84f3c", "5b7a8c"]), .8), .004, (0, 0, rot + R.uniform(-7, 7)))
        z += e
    return z

def telecommande(m="1c1c20"):
    box(0, 0, 0, .3, 1.05, .1, mat(m, .35), .045)
    ball(-.08, .42, .1, .032, mat("ff3b2f", .4, 1.5), sq=(1, 1, .4))
    for i in range(3):
        for j in range(4): ball(-.08 + i * .08, .28 - j * .09, .1, .028, mat("c9ccd4", .5), sq=(1, 1, .5))
    ball(0, -.2, .095, .09, mat("5b5f6b", .4), sq=(1, 1, .3)); ball(0, -.2, .115, .035, mat("c9ccd4", .4), sq=(1, 1, .4))
    for i in range(3): ball(-.08 + i * .08, -.38, .1, .028, mat(["d23c3c", "3f9e55", "e0b23c"][i], .5), sq=(1, 1, .5))

def popcorn(x, y, z, s=1):
    with at(x, y, z, 0, s):
        for i in range(9): 
            a, b = .2 + i * .022, .2 + (i + 1) * .022
            cone(0, 0, i * .035, a, b, .036, mat("c8202a" if i % 3 else "f4ead8", .35), 48)
        for _ in range(170):
            a, q = R.uniform(0, 6.28), math.sqrt(R.random()) * .36; h = .3 + .17 * (1 - (q / .37) ** 2) * R.uniform(.5, 1)
            for _ in range(3): ball(q * math.cos(a) + R.uniform(-.03, .03), q * math.sin(a) + R.uniform(-.03, .03), h + R.uniform(-.02, .02), R.uniform(.022, .038), mat(R.choice(["fff3d0", "ffe7ad", "fffaf0"]), .8), 1)

def voiture(c):
    m = mat(c, .12, 0, .3)
    box(0, 0, .28, 1.9, 4.6, .55, m, .24); box(0, .1, .74, 1.5, 2.1, .55, mat("10141c", .05), .25); box(0, .1, 1.18, 1.42, 1.7, .13, m, .06)
    for q in (-1, 1):
        box(q * .8, -1.7, .62, .22, 1.4, .34, m, .1); ball(q * .8, -2.36, .68, .1, mat("ff2a1c", .3, 12)); ball(q * .8, 2.3, .6, .13, mat("fff0c8", .3, 20))
        for y in (-1.45, 1.4):
            cone(q * .95 - .1, y, .36, .36, .36, .2, mat("0e0e10", .7), 32, (0, 90, 0))
    box(0, -2.3, .3, 1.85, .14, .16, mat("d8dbe2", .12, 0, 1), .06)

def palmier(h):
    p = [(.35 * math.sin(i / 10 * 1.6), 0, h * i / 10) for i in range(11)]; tube(p, .13, mat("6b5038", .9)); x, _, z = p[-1]
    for k in range(13):
        a = k * 2.4; l = R.uniform(1.7, 2.3); up = R.uniform(.1, .7)
        for s in range(9):
            t = s / 8; r = l * t; q = z + up * math.sin(t * 2.2) * 1.0 - 1.1 * t * t
            box(x + r * math.cos(a), r * math.sin(a), q, l / 7, .42 * (1 - t * .75), .02, mat("2c5a34", .7), 0, (0, 20 + 55 * t, math.degrees(a)))


# ---------- scènes : renvoient la liste des caméras ----------
def salon_tele():
    ciel("0a1020", .3); piece("3c2a3d")
    with at(1.25, 1.55): sapin(2.7)
    cadeau(.55, 1.0, .36, "b3262c", "e8c56a", 15); cadeau(1.5, .65, .28, "2c5e8a", "f0e6d2", -20); cadeau(1.95, .95, .42, "2e6b45", "d9b34a", 8)
    with at(-.95, 1.6, 0, 14): tele(neige_tele(3.2), 1.25)
    lampe(-.8, .5, 1.2, 28, "8fb4ff", .5); lampe(1.2, .4, 1.7, 45, CHAUD, .5)
    guirlande((-2.4, 2.35, 3.3), (0, 2.35, 3.4), .35, 16); guirlande((0, 2.35, 3.4), (2.4, 2.35, 3.3), .35, 16)
    grille(0, .1, .015, 3.4, 2.4, lambda x, y: .004 * math.sin(x * 40), plaid("7a1f28", "d8c3a0", 5))
    return [cam((.1, -5.2, 1.6), (.1, 1.5, 1.45), 36)]

def salon_famille():
    ciel("0a1020", .3); piece("2e4a4a")
    with at(0, 1.9): tele(mat("9fc4ff", .3, 3.5), 1.5)
    with at(-1.75, 1.6): sapin(2.5)
    with at(1.8, 1.8): cone(0, 0, 0, .2, .2, .03, mat("2a2a2a")); cone(0, 0, 0, .02, .02, 1.7, mat("c9a24a", .3, 0, 1)); cone(0, 0, 1.6, .32, .2, .4, mat("ffd9a0", .8, 3))
    with at(0, -.7, 0, 180): canape("a8553a", 2.6)
    popcorn(.0, -.75, .62, .7)
    grille(-.75, -.95, 1.09, .8, .5, lambda x, y: .02 * math.sin(x * 12), plaid("b3262c", "f0e3cc", 4))
    lampe(0, .8, 1.5, 40, "a9c8ff", .6); lampe(-1.4, .4, 1.8, 35, CHAUD); lampe(1.6, 1, 2.1, 30, CHAUD); lampe(0, -3, 3, 60, CHAUD, 2, (0, 0, .5))
    guirlande((-2.4, 2.35, 3.2), (2.4, 2.35, 3.2), .5, 28)
    return [cam((0, -5.4, 2.1), (0, 1, 1.35), 32)]

def tour():
    ciel("101b3a", .7)
    def immeuble(x, y, w, d, n, cols, on, c="1a2233"):
        with at(x, y):
            box(0, 0, 0, w, d, n * 1.1 + 1, mat(c, .25, 0, .3), .05)
            for f, larg, prof in ((0, w, d), (1, d, w)):
                with at(0, 0, 0, 90 * f):
                    nb = max(2, int(cols * larg / w))
                    for i in range(nb):
                        for j in range(n):
                            a = R.random() < on
                            box(-larg / 2 + (i + .5) * larg / nb, -prof / 2 - .01, .9 + j * 1.1, larg / nb * .8, .05, .72, mat(R.choice(["ffca82", "ffb45e", "ffe0ad"]), .3, R.choice([.35, .6, 1])) if a else mat("22304c", .08, 0, .5), 0)
    immeuble(0, 14, 8.5, 8.5, 27, 9, .4); immeuble(-13, 26, 9, 9, 20, 7, .3, "151c2c"); immeuble(14, 30, 10, 9, 23, 8, .3, "151c2c"); immeuble(-11, 8, 6, 6, 9, 5, .35, "1b2130"); immeuble(12.5, 12, 6, 7, 11, 5, .35, "1b2130")
    for j in range(2, 26, 3): guirlande((-4.2, 9.6, j * 1.1 + .8), (4.2, 9.6, j * 1.1 + .8), .55, 26, .1, 18)
    box(0, 0, -.1, 80, 60, .1, mat("1a2030", .12), 0)
    for q in (-1, 1):
        for y in (3, 7.5):
            with at(q * 3.6, y): sapin(3.4, True, True)
    lampe(0, -4, 9, 1500, "8fb0ff", 6, (0, 12, 10)); lampe(0, 5, 3, 250, CHAUD, 1)
    flocons(260, (-7, 7), (2.5, 9), (.5, 24), .045)
    return [cam((-1.6, -17, 1.7), (0, 12, 13.5), 24), cam((5.5, -2, 5), (-1.5, 12, 14), 26)]

def banlieue():
    ciel("5f6cb0", .6); sol_neige()
    tons = ["f2b8c6", "a9d8d0", "f6e0a0", "b9b7e6", "f4c3a1", "bfe0b0"]
    for k in range(5):
        for q in (-1, 1):
            with at(q * 6.6, 3 + k * 8.2, 0, -q * 58): maison(5.2, 4.6, 2.7, tons[(k * 2 + (q > 0)) % 6], R.choice(["6d7390", "8a6f86"]), True, 2.4, True, .5, R.choice(["d56a7a", "4f8f97"]))
            with at(q * 3.6, 7 + k * 8.2): ball(0, 0, .3, .55, mat("7fae8c", .9), sq=(1, 1, .9)); ball(0, 0, .62, .42, mat("f3f7ff", .9), sq=(1.05, 1.05, .6))
    allee(0, 18, 3.6, 52)
    for q in (-1, 1): 
        for k in range(18): box(q * 2.3, 0 + k * 2, 0, .1, .1, .7, mat("ffffff"), .02)
        for z in (.3, .52): box(q * 2.3, 17, z, .05, 35, .08, mat("ffffff"), .01)
    lampe(-14, -8, 16, 5000, "ffc2b0", 9, (2, 14, 0)); lampe(0, 46, 6, 2500, "ffb3c8", 6)
    flocons(420, (-5, 5), (-5, 14), (0, 9), .035)
    return [cam((0, -9, 2.3), (0, 14, 2.9), 30), cam((-1.2, 1.5, 1.4), (5.6, 11.5, 2.5), 28)]

def rue_noir():
    ciel("2c2358", .8); box(0, 30, -.1, 9, 90, .1, mat("14141c", .13, bump=6), 0)
    for q in (-1, 1): box(q * 6.2, 30, -.1, 3.6, 90, .28, mat("3a3844", .55), .05)
    neon = ["ff4d8d", "35d6ff", "ffb02e", "7dff9a", "ff5a3c"]
    for k in range(7):
        for q in (-1, 1):
            h = R.uniform(5, 11); y = 2 + k * 7.6
            with at(q * 11, y):
                box(0, 0, 0, 6.2, 7.2, h, mat(R.choice(["5c3a3a", "4a4458", "6a4b3a", "39505a"]), .85), .05); box(0, 0, h, 6.6, 7.5, .3, mat("2a2530"), .05)
                for i in range(3):
                    for j in range(int(h / 2.1) - 1):
                        box(-q * 3.12, -2.3 + i * 2.3, 3.3 + j * 2, .05, 1.1, 1.2, mat("ffc27a", .4, R.choice([.03, .03, .5, .9])), 0)
                box(-q * 3.13, 0, .3, .05, 5.6, 1.9, mat("ffb868", .3, .6), 0)
                box(-q * 3.8, 0, 2.5, 1.5, 6.2, .14, mat(R.choice(["9c2f36", "2f6b66"]), .7), .03)
                c = neon[(k + (q > 0) * 2) % 5]; X = -q * 4.2
                box(X, -2.6, 3.1, 1.5, .16, 2.6, mat("17151d", .4), .05)
                f = k % 3; e = mat(c, .3, 14); Y = -2.72
                if f == 0: tube([(X + .5 * math.cos(t * .33), Y, 4.4 + .8 * math.sin(t * .33)) for t in range(19)], .05, e, True); tube([(X + .28 * math.cos(t * .33), Y, 4.4 + .5 * math.sin(t * .33)) for t in range(19)], .04, mat("fff0c8", .3, 10), True)
                elif f == 1: tube([(X - .5, Y, 5.3), (X + .5, Y, 5.3), (X, Y, 4.4)], .05, e, True); tube([(X, Y, 4.4), (X, Y, 3.6)], .05, e); tube([(X - .35, Y, 3.55), (X + .35, Y, 3.55)], .05, e)
                else:
                    for z in (3.6, 4.2, 4.8): tube([(X - .5, Y, z), (X, Y, z + .45), (X + .5, Y, z)], .05, e)
                lampe(X, -3.4, 4.2, 130, c, .4)
    for k in range(5): guirlande((-7.8, 1 + k * 7.6, 6.4), (7.8, 1 + k * 7.6, 6.4), 1.1, 30, .1, 18)
    for k in range(5):
        for q in (-1, 1):
            with at(q * 5.3, 5.5 + k * 8.5): palmier(R.uniform(6.5, 9))
    for x, y, c, r in [(2.7, 3.5, "2f7f86", 0), (-2.9, 9, "8c1f2a", 180), (2.7, 13, "d9cfae", 0), (-2.9, 20, "26304a", 180)]:
        with at(x, y, 0, r): voiture(c)
    lampe(0, -4, 7, 700, "a99bff", 4, (0, 8, 1))
    for k in range(4): lampe(0, 6 + k * 8.5, 5.2, 260, "ffb070", .8)
    return [cam((-.3, -7.5, 1.5), (0, 14, 3.7), 27), cam((-.6, 5.5, .8), (3.5, 19, 3.6), 30), cam((4.6, 16, 2.0), (-5, 34, 4.4), 32)]

def canape_popcorn():
    ciel("0a1020", .3); piece("3a3550", w=6)
    with at(0, .5): canape("3f6b63", 2.5, ("d9a43a", "b3262c"))
    grille(.72, .25, .66, 1.0, 1.3, lambda x, y: .025 * math.sin(x * 14 + y * 3) - (max(0, -y - .32) * 1.35), plaid("9c2630", "f0e3cc", 6))
    popcorn(-.32, .22, .6, .85)
    with at(.72, .1, .69, 35, .42): telecommande()
    with at(-1.9, 1.7): sapin(2.9)
    guirlande((-2.9, 2.35, 3.0), (2.9, 2.35, 3.0), .6, 34)
    box(0, -1.15, 0, 1.5, .7, .42, mat("7a4c2c", .4), .04); mug(-.35, -1.15, .42, "b3262c", 200); mug(.3, -1.05, .42, "f0e6d2", -20)
    lampe(-1.3, -.6, 2.4, 70, CHAUD, .6); lampe(2.2, -1, 2.4, 55, CHAUD, .6); lampe(0, -4, 3, 50, "9db4ff", 2, (0, 0, .5))
    return [cam((.15, -4.6, 1.75), (0, .5, 1.05), 36)]

def maison_neige():
    ciel("182448", .75); sol_neige()
    with at(0, 9): maison(7.4, 6, 3.6, "4d6d8c", "39404f", True, 3.2, True, .6, "e0b04a")
    with at(6.3, 11): maison(4.4, 5, 2.6, "56779a", "39404f", True, 2.2, True, .5)
    with at(-5.2, 6): sapin(4.6, True, True)
    with at(4.6, 4.2): sapin(2.8, True, True)
    for x, y, h in [(-9, 16, 7), (-6, 20, 9), (9, 20, 8), (12, 15, 6), (2, 24, 9)]:
        with at(x, y): sapin(h, False, True)
    allee(0, 1.2, 1.7, 10)
    for y in (-2.5, 0, 2.5, 5):
        for q in (-1, 1): cone(q * 1.15, y, 0, .035, .035, .5, mat("222222")); ball(q * 1.15, y, .55, .1, mat("ffc877", .3, 14)); lampe(q * 1.15, y, .7, 6, CHAUD, .1)
    with at(-2.4, 1.2):
        ball(0, 0, .5, .6, mat("f4f8ff", .9), 3); ball(0, 0, 1.3, .42, mat("f4f8ff", .9), 3); ball(0, 0, 1.9, .29, mat("f4f8ff", .9), 3)
        cone(0, 0, 2.1, .33, .33, .04, mat("17171c")); cone(0, 0, 2.12, .21, .21, .36, mat("17171c")); cone(0, -.27, 1.9, .05, .005, .3, mat("ff8a2e"), 16, (90, 0, 0))
        tube([(.36 * math.cos(t * .35), .36 * math.sin(t * .35), 1.63) for t in range(18)], .075, mat("b3262c", .9), True)
        for z in (1.2, 1.42): ball(0, -.41, z, .04, mat("17171c"))
    lampe(-8, -7, 12, 1500, "8fb0ff", 5, (0, 9, 2)); lampe(0, 4.6, 2.4, 160, CHAUD, 1)
    flocons(380, (-5, 5), (-6, 8), (0, 9), .032)
    return [cam((.6, -9.5, 1.9), (0, 9, 3.5), 29), cam((-3.6, -3.2, 1.1), (1.5, 9, 3.1), 27)]

def bureau():
    ciel("0d1424", .4); piece("5a5346", "5b4030", 5, 5)
    box(.7, 2.42, 1.2, 1.9, .05, 1.9, mat("3a5fa0", .4, 1.0), 0)
    for i in range(19): box(.7, 2.33, 1.2 + i * .1, 2, .09, .012, mat("d8cfb8", .6), 0, (35, 0, 0))
    box(0, .9, .82, 3, 1.3, .08, mat("6e4326", .3), .02)
    for q in (-1, 1): box(q * 1.15, .9, 0, .6, 1.15, .82, mat("5d371f", .4), .02); [box(q * 1.15, .31, .1 + i * .24, .52, .03, .2, mat("6e4326", .4), .01) for i in range(3)]
    with at(-.05, 1.12, .9): 
        box(0, 0, 0, .75, .6, .12, mat("d6ccb2", .6), .02); box(0, .04, .12, .68, .56, .56, mat("d6ccb2", .6), .05); box(0, -.24, .18, .52, .04, .4, mat("16302a", .2, .7), .03); box(0, -.55, 0, .78, .26, .05, mat("cfc4a8", .6), .02)
    dossiers(-1.05, .75, .9, 17, 8); dossiers(1.05, .7, .9, 11, -12); dossiers(1.05, 1.25, .9, 19, 4)
    for x, n, r in [(-1.9, 24, 10), (1.95, 16, -14)]: dossiers(x, .0, 0, n, r)
    with at(-.62, 1.25, .9): cone(0, 0, 0, .13, .12, .03, mat("1d4a3a", .3)); tube([(0, 0, 0), (0, .05, .55), (.05, -.12, .85)], .015, mat("c9a24a", .3, 0, 1)); cone(.05, -.14, .74, .18, .07, .17, mat("1d6a4a", .3)); ball(.05, -.14, .74, .06, mat("ffdf9e", .3, 25)); lampe(.05, -.16, .66, 16, CHAUD, .06)
    mug(.52, .45, .9, "f0e6d2", -40, .55)
    with at(-1.75, 1.95): box(0, 0, 0, .7, .7, 1.9, mat("6c7a72", .4, 0, .5), .02); [box(0, -.36, .08 + i * .46, .62, .03, .4, mat("7d8c83", .4, 0, .5), .01) for i in range(4)]
    dossiers(-1.75, 1.95, 1.9, 7)
    lampe(-1.5, -1.6, 3.4, 75, CHAUD, 1, (0, 1, .8)); lampe(1.6, 1.9, 2.4, 25, "7fa4ff", .8)
    return [cam((.35, -3.7, 2.15), (0, 1, 1.35), 33), cam((-1.5, -1.0, 1.75), (.35, 1.3, 1.25), 32)]

def trois_canapes():
    ciel("0a1020", .4)
    for k, (mur, c, cs) in enumerate([("2e4a5a", "d08a3a", ("f0e3cc", "2e6b45", "b3262c")), ("4a6b4f", "c9b48a", ("b3262c", "d9a43a")), ("6b2f3a", "a83a48", ("f0d2c0", "f0d2c0"))]):
        with at(0, 0, k * 2.55):
            box(0, 1.6, 0, 4.2, .1, 2.4, mat(mur, .9), 0); box(0, .3, -.15, 4.4, 2.8, .15, mat("7a4c2c", .4), .02)
            for q in (-1, 1): box(q * 2.15, .3, 0, .1, 2.8, 2.4, mat(mur, .9), 0)
            with at(-.15, .7): canape(c, [2.7, 2.3, 1.7][k], cs)
            guirlande((-2.1, 1.5, 2.15), (2.1, 1.5, 2.15), .3, 26, .03, 14, COUL if k != 2 else ["ffb45e", "ff6a6a"])
            lampe(-.4, -.7, 1.9, 75, [CHAUD, "ffd9a0", "ff9a7a"][k], .4)
            if k == 0: box(0, -.55, 0, 1.1, .5, .35, mat("4b2e1d"), .03); popcorn(0, -.55, .35, .5)
            if k == 1:
                with at(1.65, .9): sapin(1.75)
                cadeau(1.35, .1, .3, "b3262c", "e8c56a", 20); cadeau(-1.7, 0, .36, "2c5e8a", "f0e6d2", -12)
            if k == 2:
                grille(.15, .55, .67, .8, .9, lambda x, y: .02 * math.sin(x * 14) - max(0, -y - .2) * 1.2, plaid("f0e3cc", "c8505a", 5))
                box(-1.55, .3, 0, .5, .5, .5, mat("4b2e1d"), .03); mug(-1.65, .3, .5, "f0e6d2", 180, .6); mug(-1.43, .25, .5, "b3262c", 0, .6)
    box(0, .3, 7.5, 4.4, 2.8, .15, mat("7a4c2c", .4), .02)
    lampe(0, -9, 6, 260, "b9c8ff", 4, (0, 0, 3.7))
    return [cam((0, -12.6, 4.1), (0, .5, 3.75), 51)]

def cottage():
    ciel("5a6fae", .6); sol_neige()
    with at(.6, 10, 0, -14):
        maison(6.2, 5, 2.5, "b8aa90", "5c4a3a", True, 3.4, False, .72, "3f6b52")
        for _ in range(120):
            x, z = R.uniform(-3, 3), R.uniform(.1, 2.3)
            if abs(x) > .65 and not (1.15 < abs(x) < 2.6 and .7 < z < 1.9): box(x, -2.5, z, R.uniform(.25, .5), .08, R.uniform(.14, .24), mat(R.choice(["a39478", "c9bc9f", "8f8168", "b3a386"]), .9), .04)
        lampe(0, -3.6, 1.6, 90, CHAUD, .5)
    for q in (-1, 1):
        for k in range(7): x = q * (1.2 + k * .75); box(x, 4.6, 0, .78, .5, .7, mat("7d7768", .95, bump=8), .12); box(x, 4.6, .66, .8, .55, .16, mat("f3f7ff", .9), .07)
    allee(.2, 1.5, 1.5, 12)
    for x, y, h in [(-5, 9, 5), (-7, 14, 7), (6.5, 13, 6.5), (8, 18, 8), (-2, 19, 8), (3, 21, 9)]:
        with at(x, y): sapin(h, False, True)
    box(0, -5.6, .35, 4, 1.1, .1, mat("7a4c2c", .5), .03); box(0, -5.2, .44, 4, .32, .06, mat("f3f7ff", .9), .03)
    mug(-.3, -5.75, .45, "b3262c", 200, 1.0); mug(.27, -5.7, .45, "f0e6d2", -15, 1.0)
    lampe(-1.5, -7.2, 1.8, 22, CHAUD, .4); lampe(-9, -6, 12, 1700, "ffd0b5", 5, (0, 9, 1))
    flocons(300, (-5, 5), (2, 10), (0, 9), .032)
    return [cam((0, -9, 1.55), (.1, 9, 2.7), 31), cam((-1.6, -2.5, 1.2), (1, 10, 2.4), 32)]

def montagne():
    ciel("16224a", .8)
    def f(x, y):
        d = math.hypot(x - 2, (y + 2) * .9); p = max(0, 1 - d / 26)
        return 21 * p ** 1.35 * (1 + .55 * noise.fractal(Vector((x * .11, y * .11, 3)), 1, 2, 5)) + .5 * noise.noise(Vector((x * .2, y * .2, 0)))
    grille(0, 46, -.6, 90, 60, f, mat("dfe8fb", .85, bump=3), 200)
    sol_neige(60, .5, 5)
    tons = ["b5523c", "d9a45a", "6b8c7a", "8a5a78", "c98a6a", "5a7a9c"]
    for k in range(26):
        y = 1.5 + (k // 5) * 3; x = (k % 5 - 2) * 3.0 + R.uniform(-.5, .5) + (1.3 if (k // 5) % 2 else 0)
        with at(x, y, -.22, R.uniform(-16, 16), R.uniform(.34, .44)): maison(4.6, 4.4, R.uniform(2.4, 3.8), tons[k % 6], "4a4f5c", True, 5, k % 2 == 0, .62)
    with at(.3, -1.1): sapin(3.4, True, True)
    for _ in range(45):
        x, y = R.uniform(-15, 15), R.uniform(17, 25)
        with at(x, y, f(x, y - 46) - .8 if y > 17 else 0): sapin(R.uniform(1.4, 2.6), False, True, 3)
    for k in range(4): guirlande((-6, .5 + k * 3, 2.2), (6, .5 + k * 3, 2.2), .5, 40, .045, 20)
    ball(-8.5, 75, 37, 2.6, mat("fff4d8", .5, 4), 4)
    lampe(-22, 0, 30, 16000, "a9c0ff", 8, (2, 44, 8)); lampe(0, 5, 5, 350, CHAUD, 3)
    flocons(330, (-6, 6), (-10, 4), (0, 13), .035)
    return [cam((0, -15, 5.2), (0, 20, 7.6), 27), cam((-4.5, -7, 2.2), (2.5, 20, 7.5), 25)]

def standard():
    ciel("0a1020", .3); piece("7a5a34", "5b4030", 5, 5)
    box(0, 1.6, .85, 3, .5, 1.75, mat("7a4c2c", .4), .05); box(0, 1.33, 1.05, 2.7, .05, 1.4, mat("2a2622", .5), .02)
    prises = []
    for i in range(14):
        for j in range(7):
            x, z = -1.2 + i * .185, 1.2 + j * .18; prises.append((x, z))
            cone(x, 1.31, z, .035, .035, .03, mat("c9a24a", .3, 0, 1), 20, (90, 0, 0)); ball(x, 1.3, z + .075, .02, mat(R.choice(["ff5a3c", "ffb02e", "4a2a20", "4a2a20", "4a2a20"]), .3, R.choice([0, 0, 9])))
    for k in range(11):
        (x, z), x2 = R.choice(prises), -1.2 + k * .24; c = ["b3262c", "e0b23c", "2e6b45", "e8dcc6"][k % 4]
        tube([(x, 1.27, z)] + [(x + (x2 - x) * t, 1.2 - .45 * math.sin(math.pi * t * .6), z + (.95 - z) * t - .35 * math.sin(math.pi * t) * (1 - t)) for t in [i / 16 for i in range(1, 17)]], .016, mat(c, .4))
        cone(x, 1.3, z, .024, .024, .12, mat(c, .3), 16, (90, 0, 0))
    box(0, .75, .8, 3.3, 1.5, .09, mat("8a5a34", .35), .03)
    for q in (-1, 1): box(q * 1.4, .75, 0, .12, 1.3, .8, mat("5d371f"), .02)
    with at(-.55, .42, .89, 12, .95): telephone("d8702e")
    with at(.72, .5, .89, -14, .8): telephone("e8dcc6")
    mug(.15, .2, .89, "2e6b45", -30, .6); dossiers(1.3, .85, .89, 4, 5)
    guirlande((-1.55, 1.3, 2.75), (0, 1.3, 2.7), .22, 16, .035); guirlande((0, 1.3, 2.7), (1.55, 1.3, 2.75), .22, 16, .035)
    guirlande((-2.4, 2.35, 3.6), (2.4, 2.35, 3.6), .4, 34, .04)
    guirlande((-1.65, -.03, .84), (1.65, -.03, .84), .16, 26, .03)
    with at(1.95, 1.5): sapin(1.9)
    lampe(-1.4, -1.4, 3.1, 40, "dfe6ff", .8, (0, 1, 1.2)); lampe(1.3, -.8, 2.5, 25, "ff9a7a", .5)
    return [cam((0, -3.5, 2.1), (0, 1.1, 1.65), 32), cam((-1.35, -1.25, 1.75), (0, .9, 1.15), 32)]

def telecommande_plaid():
    ciel("141a30", .5)
    f = lambda x, y: .07 * math.sin(x * 3.1 + y * 1.3) + .05 * math.sin(y * 4.2 - x) + .02 * noise.noise(Vector((x * 4, y * 4, 0)))
    grille(0, 1.2, 0, 7, 8, f, plaid("8c1f2a", "ecdcc0", 9), 160)
    with at(.02, .05, .1, -24, 1.35): telecommande()
    guirlande((-2.1, 1.7, .22), (2.1, 2.1, .22), 0, 14, .06, 22, ["ffb45e"]); guirlande((-2.4, 2.9, .3), (2.4, 2.6, .3), 0, 14, .07, 22, ["ffb45e", "ff6a4a"])
    mug(-.95, 1.05, .08, "f0e6d2", 160, 1.5)
    with at(.95, 1.25, .06, 15, .85): cadeau(0, 0, .6, "2e6b45", "e8c56a")
    lampe(-2, -1.4, 2.6, 60, CHAUD, .8, (0, .3, 0)); lampe(2.2, 2.2, 2, 35, "ff9a5a", .6)
    return [cam((0, -2.5, 3.3), (0, .55, .1), 38, 2.0)]


SCENES = {f.__name__: f for f in (salon_tele, salon_famille, tour, banlieue, rue_noir, canape_popcorn, maison_neige, bureau,
                                  trois_canapes, cottage, montagne, standard, telecommande_plaid)}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("scenes"); ap.add_argument("sortie", type=Path)
    ap.add_argument("--pct", type=int, default=100); ap.add_argument("--samples", type=int, default=16); ap.add_argument("--threads", type=int, default=2)
    a = ap.parse_args(); a.sortie.mkdir(parents=True, exist_ok=True)
    for nom in (SCENES if a.scenes == "tout" else a.scenes.split(",")):
        reset(); cams = SCENES[nom]()
        s = bpy.context.scene; r = s.render
        r.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = a.samples; s.cycles.use_denoising = True
        s.cycles.max_bounces = 5; s.cycles.sample_clamp_indirect = 4
        r.threads_mode = "FIXED"; r.threads = a.threads; r.use_persistent_data = True
        r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, a.pct
        r.image_settings.file_format = "JPEG"; r.image_settings.quality = 94
        s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"
        for k, c in enumerate(cams):
            s.camera = c; r.filepath = str(a.sortie.resolve() / f"{nom}{'' if k == 0 else '_' + 'abc'[k]}.jpg")
            bpy.ops.render.render(write_still=True)
        print("RENDU", nom, len(cams), flush=True)
