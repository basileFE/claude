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
from chars import *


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
