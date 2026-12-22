"""Bibliothèque Blender (4.0) : personnages « blocs », décors, caméra, rendu.

Importée par les scripts de plans (shots_*.py) exécutés avec :
  xvfb-run -a blender -b -P shots_test.py -- SHOT_NAME OUT_DIR
"""
import bpy, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FACES = os.path.join(HERE, "faces")
FONT = os.path.join(HERE, "..", "..", "..", ".claude", "skills", "tiktok-histoire-blocs",
                    "assets", "fonts", "Poppins_900Black.ttf")
FPS = 30

PALETTE_HOUSES = ["#d8433b", "#f2c14e", "#3f9e5a", "#f08a3c", "#3c7fc4", "#e86f9a", "#8fd16a"]
SKINS = ["#f3d2b3", "#e8b98f", "#c68b5e", "#8d5a3b", "#f6dcc4"]


def hexc(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    # sRGB -> linéaire
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), a)


# ----------------------------------------------------------------- scène
def reset(sky="#9fd0f5"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.fps = FPS
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    ee = sc.eevee
    ee.taa_render_samples = 16
    ee.use_gtao = True
    ee.gtao_distance = 1.2
    ee.use_soft_shadows = True
    ee.shadow_cube_size = "1024"
    ee.shadow_cascade_size = "2048"
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = hexc(sky)
    bg.inputs[1].default_value = 0.9
    # lumière d'appoint frontale (éclaire les visages tournés vers -Y), sans ombre
    d = bpy.data.lights.new("Fill", "SUN")
    d.energy = 1.3
    d.use_shadow = False
    o = bpy.data.objects.new("Fill", d)
    o.rotation_euler = (math.radians(70), 0, 0)
    bpy.context.collection.objects.link(o)
    return sc


def setup_render(sc, w=720, h=1280, frames=60, out="/tmp/out/"):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.resolution_percentage = 100
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = os.path.join(out, "f_")


def sun(strength=3.2, rot=(50, 10, 35), color="#fff4e0"):
    d = bpy.data.lights.new("Sun", "SUN")
    d.energy = strength
    d.angle = math.radians(8)
    d.color = hexc(color)[:3]
    o = bpy.data.objects.new("Sun", d)
    o.rotation_euler = [math.radians(a) for a in rot]
    bpy.context.collection.objects.link(o)
    return o


def point_light(loc, energy=200, color="#ffd9a0", radius=0.5):
    d = bpy.data.lights.new("P", "POINT")
    d.energy, d.color, d.shadow_soft_size = energy, hexc(color)[:3], radius
    o = bpy.data.objects.new("P", d)
    o.location = loc
    bpy.context.collection.objects.link(o)
    return o


# ------------------------------------------------------------- matériaux
_mats = {}


def mat(color, rough=0.75, emit=0.0, name=None, unique=False):
    key = (color, rough, emit)
    if key in _mats and not unique:
        return _mats[key]
    m = bpy.data.materials.new(name or f"M_{color}")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = hexc(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.2
    if emit:
        p.inputs["Emission Color"].default_value = hexc(color)
        p.inputs["Emission Strength"].default_value = emit
    if not unique:
        _mats[key] = m
    return m


def image_mat(path, name=None, emit=0.0):
    m = bpy.data.materials.new(name or os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Cubic"
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(tex.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.9
    p.inputs["Specular IOR Level"].default_value = 0.0
    if emit:
        nt.links.new(tex.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = emit
    m.blend_method = "BLEND"
    m.shadow_method = "NONE"
    m.show_transparent_back = False
    return m


# ------------------------------------------------------------ primitives
def box(name, size, loc, color=None, material=None, bevel=0.04, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    o.data.materials.append(material or mat(color or "#cccccc"))
    for poly in o.data.polygons:
        poly.use_smooth = False
    if parent:
        set_parent(o, parent)
    return o


def cyl(name, r, depth, loc, color, verts=16, rot=(0, 0, 0), parent=None, emit=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat(color, emit=emit))
    if parent:
        set_parent(o, parent)
    return o


def sphere(name, r, loc, color, parent=None, emit=0, seg=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat(color, emit=emit))
    bpy.ops.object.shade_smooth()
    if parent:
        set_parent(o, parent)
    return o


def cone(name, r, depth, loc, color, verts=6, parent=None, emit=0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat(color, emit=emit))
    if parent:
        set_parent(o, parent)
    return o


def plane(name, size, loc, rot=(0, 0, 0), material=None, color=None, parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0], size[1], 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material or mat(color or "#ffffff"))
    if parent:
        set_parent(o, parent)
    return o


def text(name, body, loc, size=0.5, color="#ffffff", rot=(math.radians(90), 0, 0), extrude=0.02,
         parent=None, align="CENTER", emit=0):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    if os.path.exists(FONT):
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    o = bpy.data.objects.new(name, cu)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(mat(color, emit=emit))
    bpy.context.collection.objects.link(o)
    if parent:
        set_parent(o, parent)
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    bpy.context.collection.objects.link(o)
    if parent:
        set_parent(o, parent)
    return o


def world(o):
    """Matrice monde calculée sans attendre le depsgraph."""
    m = o.matrix_basis.copy()
    if o.parent:
        m = world(o.parent) @ o.matrix_parent_inverse @ m
    return m


def set_parent(child, parent):
    child.parent = parent
    child.matrix_parent_inverse = world(parent).inverted()


# ------------------------------------------------------------ personnage
class Char:
    """Personnage en blocs. Pivots : root > hips > (torso, head, armL/R) ; legL/R sous root."""

    def __init__(self, name, loc=(0, 0, 0), rot_z=0, skin="#f3d2b3", shirt="#ffffff", pants="#3a3f55",
                 shoes="#2a1f1a", hair="#5a3a22", hair_style="short", faces=("neutral",),
                 tie=None, shirt_tex=None, scale=1.0, sleeves=None):
        self.name = name
        self.root = empty(name, loc)
        R = self.root
        self.hips = empty(name + "_hips", (loc[0], loc[1], loc[2] + 0.85), R)
        H = self.hips
        self.hips_z0 = H.location.z
        x0, y0, z0 = loc
        # jambes (pivot à la hanche)
        self.legL = empty(name + "_legL", (x0 - 0.2, y0, z0 + 0.85), R)
        self.legR = empty(name + "_legR", (x0 + 0.2, y0, z0 + 0.85), R)
        for side, piv in ((-0.2, self.legL), (0.2, self.legR)):
            box(name + "_leg", (0.34, 0.36, 0.72), (x0 + side, y0, z0 + 0.5), pants, parent=piv)
            box(name + "_shoe", (0.38, 0.46, 0.16), (x0 + side, y0 - 0.04, z0 + 0.08), shoes, parent=piv)
        # torse
        tm = image_box_mat(shirt_tex) if shirt_tex else None
        self.torso = box(name + "_torso", (0.9, 0.52, 0.8), (x0, y0, z0 + 1.25), shirt, material=tm, parent=H)
        if tie:
            box(name + "_tie", (0.12, 0.03, 0.55), (x0, y0 - 0.27, z0 + 1.3), tie, bevel=0.01, parent=H)
            box(name + "_collar", (0.4, 0.04, 0.08), (x0, y0 - 0.26, z0 + 1.62), "#ffffff", bevel=0.01, parent=H)
        # bras (pivot épaule)
        self.armL = empty(name + "_armL", (x0 - 0.6, y0, z0 + 1.55), H)
        self.armR = empty(name + "_armR", (x0 + 0.6, y0, z0 + 1.55), H)
        for side, piv in ((-0.6, self.armL), (0.6, self.armR)):
            box(name + "_arm", (0.28, 0.32, 0.62), (x0 + side, y0, z0 + 1.3), sleeves or shirt,
                material=tm, parent=piv)
            box(name + "_hand", (0.26, 0.28, 0.2), (x0 + side, y0, z0 + 0.92), skin, parent=piv)
        # tête
        self.head = empty(name + "_head", (x0, y0, z0 + 1.68), H)
        hz = z0 + 2.08
        self.skin = skin
        self.skin_mat = mat(skin, name=name + "_skinmat", unique=True)
        box(name + "_skull", (0.78, 0.74, 0.74), (x0, y0, hz), material=self.skin_mat, bevel=0.1,
            parent=self.head)
        self.c = (x0, y0, hz)
        self.face_planes = {}
        for f in faces:
            p = plane(name + "_face_" + f, (0.7, 0.7), (x0, y0 - 0.376, hz - 0.02),
                      rot=(math.radians(90), 0, 0), material=face_mat(f), parent=self.head)
            self.face_planes[f] = p
        self.set_face(faces[0], 1)
        add_hair(self, hair_style, hair, (x0, y0, hz))
        self.root.rotation_euler[2] = math.radians(rot_z)
        self.root.scale = (scale, scale, scale)

    # ---- visages
    def set_face(self, f, frame):
        for k, p in self.face_planes.items():
            p.hide_render = (k != f)
            p.keyframe_insert("hide_render", frame=frame)
            for fc in (p.animation_data.action.fcurves if p.animation_data else []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "CONSTANT"

    # ---- stress : visage rouge + fumée par les oreilles
    def redden(self, f0, f1, k=1.0, back=None):
        """Peau -> rouge entre f0 et f1 (k = intensité 0..1). back = image où elle redevient normale."""
        bc = self.skin_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        a, b = Vector(hexc(self.skin)), Vector(hexc("#e0201a"))
        for f, u in ((f0, 0.0), (f1, k)):
            bc.default_value = a.lerp(b, u)
            bc.keyframe_insert("default_value", frame=f)
        if back:
            bc.default_value = a
            bc.keyframe_insert("default_value", frame=back)

    def smoke(self, f0, f1, rate=4):
        """Bouffées de fumée grise qui sortent des deux oreilles."""
        x, y, z = self.c
        i = 0
        for f in range(f0, f1, rate):
            for s in (-1, 1):
                o = sphere(self.name + "_smk", 0.11, (x + s * 0.47, y + 0.05, z), "#e9e9ee",
                           parent=self.head, seg=8)
                o.scale = (0.01, 0.01, 0.01)
                o.keyframe_insert("scale", frame=max(1, f - 1))
                o.keyframe_insert("location", frame=max(1, f - 1))
                o.scale = (1, 1, 1)
                o.keyframe_insert("scale", frame=f)
                o.location.x += s * 0.35
                o.location.z += 0.55
                o.scale = (2.2, 2.2, 2.2)
                o.keyframe_insert("scale", frame=f + 14)
                o.keyframe_insert("location", frame=f + 14)
                o.scale = (0.01, 0.01, 0.01)
                o.keyframe_insert("scale", frame=f + 20)
                i += 1

    # ---- animations (keys toutes les 2 images)
    def key(self, obj, path, frame):
        obj.keyframe_insert(path, frame=frame)

    def pose(self, frame, arms=(0, 0), legs=(0, 0), head=(0, 0, 0), hips_z=0, hips_rot=(0, 0, 0),
             arms_side=(0, 0)):
        self.armL.rotation_euler = (math.radians(arms[0]), math.radians(-arms_side[0]), 0)
        self.armR.rotation_euler = (math.radians(arms[1]), math.radians(arms_side[1]), 0)
        self.legL.rotation_euler = (math.radians(legs[0]), 0, 0)
        self.legR.rotation_euler = (math.radians(legs[1]), 0, 0)
        self.head.rotation_euler = [math.radians(a) for a in head]
        self.hips.location.z = self.hips_z0 + hips_z
        self.hips.rotation_euler = [math.radians(a) for a in hips_rot]
        for o in (self.armL, self.armR, self.legL, self.legR, self.head, self.hips):
            o.keyframe_insert("rotation_euler", frame=frame)
        self.hips.keyframe_insert("location", frame=frame)

    def idle(self, f0, f1, amp=1.0):
        for f in range(f0, f1 + 1, 3):
            t = f / FPS
            self.pose(f, arms=(3 * math.sin(t * 2), -3 * math.sin(t * 2)),
                      head=(2 * math.sin(t * 1.3) * amp, 0, 3 * math.sin(t * 0.9) * amp),
                      hips_z=0.015 * math.sin(t * 2.5))

    def chill(self, f0, f1):
        """Balancement relax, tête qui dodeline."""
        for f in range(f0, f1 + 1, 2):
            t = f / FPS
            s = math.sin(t * 3.2)
            self.pose(f, arms=(8 * s, -8 * s), arms_side=(12, 12), head=(4, 0, 10 * s),
                      hips_z=0.03 * abs(s), hips_rot=(0, 0, 6 * s))

    def dance(self, f0, f1, bpm=96, big=1.0):
        for f in range(f0, f1 + 1, 2):
            t = f / FPS
            b = t * bpm / 60 * 2 * math.pi
            s, c = math.sin(b), math.sin(b / 2)
            self.pose(f, arms=(-60 * big + 40 * c, -60 * big - 40 * c), arms_side=(30 + 25 * s, 30 - 25 * s),
                      legs=(10 * s, -10 * s), head=(8 * s, 0, 12 * c),
                      hips_z=-0.08 * abs(s) * big, hips_rot=(0, 10 * c, 8 * c))

    def stress(self, f0, f1, k=1.0):
        """Tremblement croissant."""
        for f in range(f0, f1 + 1, 2):
            u = (f - f0) / max(1, f1 - f0) * k
            j = math.sin(f * 2.7) * 4 * u
            self.pose(f, arms=(-20 * u + j, -20 * u - j), arms_side=(10, 10), head=(j, j, j * 1.5),
                      hips_z=0.01 * math.sin(f * 3.1) * u)

    def walk(self, f0, f1, start, end):
        n = f1 - f0
        for f in range(f0, f1 + 1, 2):
            u = (f - f0) / n
            t = f / FPS
            s = math.sin(t * 9)
            self.root.location = Vector(start).lerp(Vector(end), u)
            self.root.keyframe_insert("location", frame=f)
            self.pose(f, arms=(25 * s, -25 * s), legs=(-25 * s, 25 * s), hips_z=0.03 * abs(s))

    def wave_hand(self, f0, f1, side="R"):
        arm = self.armR if side == "R" else self.armL
        for f in range(f0, f1 + 1, 2):
            t = f / FPS
            arm.rotation_euler = (math.radians(-170), math.radians(20 * math.sin(t * 10)), 0)
            arm.keyframe_insert("rotation_euler", frame=f)


def face_mat(name):
    key = "face_" + name
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    return image_mat(os.path.join(FACES, name + ".png"), key)


def image_box_mat(path):
    """Texture projetée en box (pour chemise hawaïenne)."""
    key = "tex_" + os.path.basename(path)
    if key in bpy.data.materials:
        return bpy.data.materials[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.6, 1.6, 1.6)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path, check_existing=True)
    tex.projection = "BOX"
    tex.projection_blend = 0.2
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.8
    return m


def add_hair(ch, style, color, c):
    x, y, z = c
    P = ch.head
    n = ch.name
    if style in ("short", "side"):
        box(n + "_hair", (0.84, 0.8, 0.22), (x, y + 0.02, z + 0.38), color, bevel=0.06, parent=P)
        box(n + "_hairback", (0.84, 0.2, 0.55), (x, y + 0.33, z + 0.15), color, bevel=0.05, parent=P)
        for s in (-1, 1):
            box(n + "_side", (0.1, 0.5, 0.35), (x + s * 0.41, y + 0.1, z + 0.18), color, bevel=0.03, parent=P)
    elif style == "bun":
        box(n + "_hair", (0.82, 0.78, 0.2), (x, y + 0.02, z + 0.38), color, bevel=0.06, parent=P)
        box(n + "_hairback", (0.82, 0.2, 0.6), (x, y + 0.33, z + 0.12), color, bevel=0.05, parent=P)
        sphere(n + "_bun", 0.22, (x, y + 0.15, z + 0.6), color, parent=P)
    elif style == "curly":
        random.seed(hash(n) % 1000)
        for i in range(14):
            a = i / 14 * 2 * math.pi
            box(n + "_curl", (0.26, 0.26, 0.26),
                (x + 0.34 * math.cos(a), y + 0.1 + 0.3 * math.sin(a), z + 0.36 + random.uniform(0, 0.08)),
                color, bevel=0.06, parent=P)
        box(n + "_curltop", (0.6, 0.6, 0.25), (x, y + 0.1, z + 0.48), color, bevel=0.08, parent=P)
    elif style == "spiky":
        for i, dx in enumerate((-0.28, -0.09, 0.1, 0.29)):
            box(n + "_spike", (0.24, 0.6, 0.34), (x + dx, y + 0.08, z + 0.44 + 0.06 * (i % 2)), color,
                bevel=0.07, parent=P, rot=(math.radians(-20), 0, math.radians(8 * (i - 1.5))))
    elif style == "grey_bun":
        box(n + "_hair", (0.84, 0.8, 0.24), (x, y + 0.02, z + 0.38), color, bevel=0.08, parent=P)
        sphere(n + "_bun", 0.26, (x, y + 0.05, z + 0.62), color, parent=P)
    elif style == "cap":
        box(n + "_cap", (0.86, 0.82, 0.22), (x, y + 0.02, z + 0.42), color, bevel=0.06, parent=P)
        box(n + "_visor", (0.7, 0.4, 0.05), (x, y - 0.5, z + 0.33), color, bevel=0.02, parent=P)
    elif style == "rasta":
        # bonnet tricoté rouge / jaune / vert, gros volume à l'arrière
        cyl(n + "_band_g", 0.45, 0.14, (x, y + 0.02, z + 0.3), "#2e9e44", verts=20, parent=P)
        cyl(n + "_band_y", 0.48, 0.14, (x, y + 0.05, z + 0.43), "#f6c900", verts=20, parent=P)
        sphere(n + "_tam", 0.56, (x, y + 0.2, z + 0.6), "#d62828", parent=P, scale=(1.0, 1.12, 0.62))
        box(n + "_hairback", (0.8, 0.2, 0.4), (x, y + 0.33, z + 0.05), color, bevel=0.05, parent=P)
        # dreads qui sortent du bonnet (côtés + arrière, le visage reste dégagé)
        rnd = random.Random(hash(n) % 997)
        for i in range(13):
            a = math.radians(-10 + i * 200 / 12)          # de la tempe droite à la tempe gauche par l'arrière
            dx, dy = 0.47 * math.cos(a), 0.12 + 0.36 * math.sin(a)
            ln = rnd.uniform(0.6, 0.8)
            box(n + "_dread", (0.1, 0.1, ln), (x + dx, y + dy, z + 0.22 - ln / 2), color, bevel=0.035, parent=P,
                rot=(math.radians(-10 * math.sin(a)), math.radians(-12 * math.cos(a)), 0))
    elif style == "quiff":
        # côtés très courts (dégradé) + dessus plaqué avec houppe relevée à l'avant
        fade = "#5a3c28"
        for sgn in (-1, 1):
            box(n + "_fade", (0.06, 0.62, 0.34), (x + sgn * 0.405, y + 0.08, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_fadeback", (0.8, 0.08, 0.36), (x, y + 0.385, z + 0.18), fade, bevel=0.02, parent=P)
        box(n + "_top", (0.74, 0.7, 0.14), (x, y + 0.04, z + 0.41), color, bevel=0.05, parent=P)
        box(n + "_quiff", (0.66, 0.3, 0.3), (x, y - 0.2, z + 0.53), color, bevel=0.1, parent=P,
            rot=(math.radians(-22), 0, 0))
        # boucle d'oreille diamant
        sphere(n + "_stud", 0.045, (x - 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
        sphere(n + "_stud", 0.045, (x + 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
    elif style == "spiky_up":
        # côtés courts + dessus volumineux en mèches relevées vers l'arrière (gel)
        fade = "#2a1c14"
        for sgn in (-1, 1):
            box(n + "_fade", (0.06, 0.62, 0.36), (x + sgn * 0.405, y + 0.08, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_fadeback", (0.8, 0.08, 0.4), (x, y + 0.385, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_top", (0.8, 0.76, 0.16), (x, y + 0.02, z + 0.42), color, bevel=0.05, parent=P)
        rnd = random.Random(7)
        for i, dx in enumerate((-0.3, -0.15, 0.0, 0.15, 0.3)):
            for j, dy in enumerate((-0.28, -0.05, 0.18)):
                h = 0.34 - 0.07 * j + rnd.uniform(-0.03, 0.04) - 0.06 * abs(dx) / 0.3
                box(n + "_spk", (0.17, 0.3, h), (x + dx, y + dy, z + 0.45 + h / 2), color, bevel=0.05, parent=P,
                    rot=(math.radians(-38 + 8 * j), math.radians(-10 * dx / 0.3), 0))
        sphere(n + "_stud", 0.045, (x - 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
        sphere(n + "_stud", 0.045, (x + 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
    elif style == "side_swept":
        # côtés très courts + raie à droite, dessus volumineux rabattu en mèche vers la gauche (gel)
        fade = "#3a281c"
        for sgn in (-1, 1):
            box(n + "_fade", (0.06, 0.62, 0.36), (x + sgn * 0.405, y + 0.08, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_fadeback", (0.8, 0.08, 0.4), (x, y + 0.385, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_top", (0.66, 0.74, 0.16), (x - 0.04, y + 0.03, z + 0.42), color, bevel=0.05, parent=P)
        # grosses mèches qui partent de la raie (droite) et retombent vers la gauche
        for i, dy in enumerate((-0.3, -0.12, 0.06, 0.24)):
            h = 0.26 - 0.04 * i
            box(n + "_mesh", (0.72, 0.2, h), (x - 0.06, y + dy, z + 0.5 + h / 2 - 0.02 * i), color, bevel=0.07,
                parent=P, rot=(math.radians(-12), math.radians(16), math.radians(-6)))
        # mèche avant qui tombe sur le côté gauche du front
        box(n + "_frange", (0.34, 0.16, 0.3), (x - 0.28, y - 0.36, z + 0.42), color, bevel=0.07, parent=P,
            rot=(0, math.radians(32), 0))
        sphere(n + "_stud", 0.045, (x - 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
        sphere(n + "_stud", 0.045, (x + 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
    elif style == "slick_back":
        # côtés dégradés courts + dessus gominé plaqué vers l'arrière, avec volume à l'avant
        fade = "#3a281c"
        for sgn in (-1, 1):
            box(n + "_fade", (0.06, 0.62, 0.36), (x + sgn * 0.405, y + 0.08, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_fadeback", (0.8, 0.08, 0.4), (x, y + 0.385, z + 0.2), fade, bevel=0.02, parent=P)
        box(n + "_top", (0.72, 0.76, 0.16), (x, y + 0.02, z + 0.42), color, bevel=0.05, parent=P)
        # couches qui partent du front (plus hautes) et filent vers la nuque
        for i, (dy, h) in enumerate(((-0.3, 0.3), (-0.12, 0.25), (0.06, 0.19), (0.24, 0.13))):
            box(n + "_slick", (0.7 - 0.03 * i, 0.24, h), (x, y + dy, z + 0.48 + h / 2), color, bevel=0.07,
                parent=P, rot=(math.radians(-24), 0, 0))
        sphere(n + "_stud", 0.045, (x - 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
        sphere(n + "_stud", 0.045, (x + 0.41, y + 0.02, z - 0.08), "#eaf6ff", parent=P, emit=0.6, seg=8)
    elif style == "twists":
        # vanilles / petites dreads ondulées, mi-longues, en bataille (dessus et côtés)
        box(n + "_cap", (0.82, 0.78, 0.12), (x, y + 0.01, z + 0.41), color, bevel=0.05, parent=P)
        box(n + "_back", (0.82, 0.1, 0.5), (x, y + 0.38, z + 0.16), color, bevel=0.04, parent=P)
        for sgn in (-1, 1):
            box(n + "_side", (0.06, 0.62, 0.34), (x + sgn * 0.41, y + 0.06, z + 0.24), color, bevel=0.03, parent=P)
        rnd = random.Random(11)
        spots = [(dx, dy) for dx in (-0.32, -0.16, 0.0, 0.16, 0.32) for dy in (-0.3, -0.1, 0.1, 0.3)]
        for dx, dy in spots:
            L_ = rnd.uniform(0.26, 0.42)
            tx = math.radians(rnd.uniform(-25, 25) + (35 if dy > 0.2 else (-28 if dy < -0.25 else 0)))
            ty = math.radians(rnd.uniform(-15, 15) + dx / 0.32 * 40)
            for k in range(3):  # 3 segments décalés = effet ondulé
                off = 0.025 * (1 if k % 2 else -1)
                box(n + "_tw", (0.085, 0.085, L_ / 3 + 0.02),
                    (x + dx + off + math.sin(ty) * L_ * (k + 0.5) / 3, y + dy - math.sin(tx) * L_ * (k + 0.5) / 3,
                     z + 0.45 + math.cos(tx) * L_ * (k + 0.5) / 3), color, bevel=0.025, parent=P,
                    rot=(tx, ty, 0))
        # quelques mèches qui tombent sur les côtés / la nuque
        for dx, dy, z0 in ((-0.43, -0.05, 0.15), (0.43, 0.0, 0.12), (-0.43, 0.2, 0.1), (0.43, 0.22, 0.14),
                           (-0.2, 0.42, 0.05), (0.15, 0.42, 0.02)):
            box(n + "_tw", (0.085, 0.085, 0.3), (x + dx, y + dy, z + z0), color, bevel=0.025, parent=P,
                rot=(math.radians(rnd.uniform(-10, 10)), math.radians(rnd.uniform(-10, 10)), 0))
    elif style == "waves":
        # cheveux très courts, ondulés (« waves »), ligne nette sur le front
        box(n + "_cap", (0.8, 0.77, 0.1), (x, y + 0.01, z + 0.4), color, bevel=0.04, parent=P)
        box(n + "_back", (0.8, 0.08, 0.42), (x, y + 0.38, z + 0.2), color, bevel=0.03, parent=P)
        for sgn in (-1, 1):
            box(n + "_side", (0.05, 0.6, 0.3), (x + sgn * 0.4, y + 0.08, z + 0.24), color, bevel=0.02, parent=P)
        box(n + "_line", (0.66, 0.05, 0.06), (x, y - 0.37, z + 0.36), color, bevel=0.01, parent=P)
        # raie rasée sur le côté gauche (trait de tondeuse)
        box(n + "_part", (0.035, 0.5, 0.02), (x - 0.22, y - 0.02, z + 0.456), "#5b3a29", parent=P,
            rot=(0, 0, math.radians(8)))
        for i in range(4):  # ondulations
            box(n + "_wave", (0.7 - 0.06 * i, 0.06, 0.03), (x, y - 0.25 + i * 0.17, z + 0.46), "#2b2b2b",
                bevel=0.01, parent=P)
    elif style == "chef":
        box(n + "_band", (0.84, 0.8, 0.18), (x, y, z + 0.42), "#ffffff", bevel=0.04, parent=P)
        sphere(n + "_toque", 0.42, (x, y, z + 0.7), "#ffffff", parent=P, scale=(1, 1, 0.75))


# --------------------------------------------------------------- décors
def ground(color="#9ccf5e", size=200):
    plane("ground", (size, size), (0, 0, 0), color=color)


def mountains(y=-20, n=9, spread=60, color="#9db4cf"):
    random.seed(4)
    for i in range(n):
        x = -spread / 2 + i * spread / (n - 1) + random.uniform(-3, 3)
        h = random.uniform(14, 24)
        m = cone("mtn", h * 0.7, h, (x, y, h / 2 - 1), color, verts=4, rot=(0, 0, math.radians(45)))
        cone("snow", h * 0.7 * 0.28, h * 0.28, (x, y, h - 1 - h * 0.14), "#f4f7fb", verts=4,
             rot=(0, 0, math.radians(45)))


def lamp(x, y, h=4.2):
    cyl("pole", 0.07, h, (x, y, h / 2), "#1d1d22", verts=8)
    sphere("globe", 0.35, (x, y, h + 0.25), "#fff8e8", emit=0.8)


def house_row(side, road_half, y_start, y_end, seed=1):
    """Rangée de maisons le long de l'axe Y, façades tournées vers la rue (axe X)."""
    random.seed(seed)
    yy = y_start
    while yy < y_end:
        w = random.choice([3.0, 3.4, 3.8])
        h = random.choice([5.0, 6.0, 7.0])
        col = random.choice(PALETTE_HOUSES)
        x = side * (road_half + 2.0)
        _house_x(x, yy + w / 2, w, h, col, facing=-side)
        yy += w + 0.04


def _house_x(x, y, w, h, color, facing):
    d = 4.0
    box("house", (d, w, h), (x, y, h / 2), color, bevel=0.02)
    bpy.ops.mesh.primitive_cylinder_add(vertices=3, radius=d * 0.6, depth=w + 0.08,
                                        location=(x, y, h + d * 0.28), rotation=(math.radians(90), 0, 0))
    r = bpy.context.active_object
    r.rotation_euler = (math.radians(90), math.radians(30), 0)
    r.data.materials.append(mat("#222228"))
    fx = x + facing * (d / 2 + 0.02)
    for row in range(int((h - 1.4) // 1.5)):
        for col in (-0.7, 0.7):
            if w < 3.2 and col > 0:
                continue
            box("win", (0.06, 0.7, 0.9), (fx, y + col, 2.0 + row * 1.5), "#ffffff", bevel=0.0)
            box("glass", (0.08, 0.52, 0.72), (fx, y + col, 2.0 + row * 1.5), "#9fb6cf", bevel=0.0)
    box("door", (0.08, 0.8, 1.4), (fx, y, 0.7), "#ffffff", bevel=0)
    box("doorin", (0.1, 0.64, 1.28), (fx, y, 0.66), "#2c6b3e" if color != "#3f9e5a" else "#8a2a22", bevel=0)


def city_street(length=70, road_w=7, side_w=3.2, y0=-10, seed=3, lamps=True):
    ground()
    plane("road", (road_w, length), (0, y0 + length / 2, 0.01), color="#4a4d57")
    for i in range(int(length / 4)):
        plane("dash", (0.18, 1.6), (0, y0 + 2 + i * 4, 0.02), color="#f5f5f5")
    for s in (-1, 1):
        box("sidewalk", (side_w, length, 0.16), (s * (road_w / 2 + side_w / 2), y0 + length / 2, 0.08),
            "#d9d6cf", bevel=0)
        house_row(s, road_w / 2 + side_w, y0, y0 + length, seed=seed + s)
        if lamps:
            for i in range(int(length / 8)):
                lamp(s * (road_w / 2 + 0.45), y0 + 3 + i * 8)


def tree(x, y, s=1.0):
    cyl("trunk", 0.18 * s, 1.6 * s, (x, y, 0.8 * s), "#7a4b2a", verts=6)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.1 * s, location=(x, y, 2.2 * s))
    o = bpy.context.active_object
    o.data.materials.append(mat("#4caf50"))


def bunting(p0, p1, n=12, z=4.0):
    cols = ["#e53935", "#fdd835", "#1e88e5", "#43a047", "#fb8c00", "#8e24aa"]
    for i in range(n):
        u = (i + 0.5) / n
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u
        zz = z - 0.5 * math.sin(u * math.pi)
        cone("flag", 0.28, 0.5, (x, y, zz - 0.25), cols[i % len(cols)], verts=3,
             rot=(math.radians(180), 0, math.radians(90)))


# ------------------------------------------------------------- caméra
def camera(loc, look, lens=35, name="Cam"):
    d = bpy.data.cameras.new(name)
    d.lens = lens
    d.clip_end = 400
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    point_at(o, look)
    bpy.context.scene.camera = o
    return o


def point_at(o, target):
    dvec = Vector(target) - o.location
    o.rotation_euler = dvec.to_track_quat("-Z", "Y").to_euler()


def cam_move(cam, f0, f1, loc0, loc1, look0, look1, ease=True, step=1):
    for f in range(f0, f1 + 1, step):
        u = (f - f0) / max(1, f1 - f0)
        if ease:
            u = u * u * (3 - 2 * u)
        cam.location = Vector(loc0).lerp(Vector(loc1), u)
        point_at(cam, Vector(look0).lerp(Vector(look1), u))
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)


def shake(cam, f0, f1, amp=0.05):
    for f in range(f0, f1 + 1):
        cam.location.x += amp * math.sin(f * 7.1)
        cam.location.z += amp * math.sin(f * 5.3)
        cam.keyframe_insert("location", frame=f)
