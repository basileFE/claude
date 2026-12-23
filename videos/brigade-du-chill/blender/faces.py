"""Génère les textures de visage (PNG transparents 512x512) avec PIL.

Usage : python3 faces.py OUT_DIR
Une texture = expression (+ options : lunettes rondes, lunettes noires, moustache).
"""
import os, sys
from PIL import Image, ImageDraw

S = 512
INK = (25, 22, 30, 255)
BLUSH = (255, 120, 140, 150)
SWEAT = (90, 180, 255, 255)
WHITE = (255, 255, 255, 255)


def eyes_dots(d, y=220, dx=95, r=26):
    for x in (S // 2 - dx, S // 2 + dx):
        d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=INK)
        d.ellipse([x - r * 0.25 + 6, y - r * 0.8, x + r * 0.35 + 6, y - r * 0.1], fill=WHITE)


def eyes_closed_happy(d, y=225, dx=95):
    for x in (S // 2 - dx, S // 2 + dx):
        d.arc([x - 34, y - 20, x + 34, y + 36], 200, 340, fill=INK, width=14)


def eyes_squeeze(d, y=220, dx=95):  # >  <
    for x, s in ((S // 2 - dx, 1), (S // 2 + dx, -1)):
        d.line([x - 30 * s, y - 28, x + 28 * s, y], fill=INK, width=14)
        d.line([x + 28 * s, y, x - 30 * s, y + 28], fill=INK, width=14)


def eyes_wide(d, y=215, dx=95):
    for x in (S // 2 - dx, S // 2 + dx):
        d.ellipse([x - 40, y - 44, x + 40, y + 44], fill=WHITE, outline=INK, width=10)
        d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=INK)


def brows(d, kind, y=150, dx=95):
    for x, s in ((S // 2 - dx, 1), (S // 2 + dx, -1)):
        if kind == "angry":
            d.line([x - 40 * s, y - 10, x + 35 * s, y + 18], fill=INK, width=14)
        elif kind == "worried":
            d.line([x - 40 * s, y + 15, x + 35 * s, y - 10], fill=INK, width=12)
        elif kind == "flat":
            d.line([x - 38, y, x + 38, y], fill=INK, width=12)


def mouth(d, kind, y=350):
    c = S // 2
    if kind == "smile":
        d.arc([c - 70, y - 60, c + 70, y + 30], 20, 160, fill=INK, width=14)
    elif kind == "open":
        d.chord([c - 70, y - 40, c + 70, y + 60], 0, 180, fill=INK)
        d.chord([c - 40, y + 15, c + 40, y + 58], 0, 180, fill=(240, 90, 110, 255))
    elif kind == "smirk":
        d.arc([c - 40, y - 50, c + 80, y + 20], 20, 150, fill=INK, width=13)
    elif kind == "wavy":
        pts = [(c - 70 + i * 14, y + (12 if i % 2 else -12)) for i in range(11)]
        d.line(pts, fill=INK, width=12, joint="curve")
    elif kind == "teeth":
        d.rounded_rectangle([c - 80, y - 30, c + 80, y + 35], 14, fill=WHITE, outline=INK, width=10)
        for i in range(1, 4):
            d.line([c - 80 + i * 40, y - 30, c - 80 + i * 40, y + 35], fill=INK, width=6)
        d.line([c - 80, y + 2, c + 80, y + 2], fill=INK, width=6)
    elif kind == "grin":  # grand sourire dents blanches
        d.chord([c - 95, y - 55, c + 95, y + 55], 0, 180, fill=INK)
        d.chord([c - 82, y - 45, c + 82, y + 22], 0, 180, fill=WHITE)
        d.rectangle([c - 82, y - 2, c + 82, y + 6], fill=WHITE)
        for i in range(1, 6):
            d.line([c - 82 + i * 27, y - 2, c - 82 + i * 27, y + 16], fill=(200, 200, 210, 255), width=3)
    elif kind == "shout":  # grande bouche ouverte « SIUUU »
        d.ellipse([c - 55, y - 50, c + 55, y + 70], fill=INK)
        d.chord([c - 35, y + 20, c + 35, y + 66], 0, 180, fill=(240, 90, 110, 255))
        d.rectangle([c - 40, y - 46, c + 40, y - 32], fill=WHITE)
    elif kind == "bark":  # bouche grande ouverte, langue
        d.chord([c - 85, y - 55, c + 85, y + 85], 0, 180, fill=INK)
        d.rectangle([c - 85, y - 55, c + 85, y + 15], fill=INK)
        d.rectangle([c - 62, y - 50, c + 62, y - 34], fill=WHITE)
        d.ellipse([c - 40, y + 20, c + 40, y + 80], fill=(240, 90, 110, 255))
    elif kind == "o":
        d.ellipse([c - 30, y - 30, c + 30, y + 40], fill=INK)
    elif kind == "flat":
        d.line([c - 50, y, c + 50, y], fill=INK, width=12)
    elif kind == "frown":
        d.arc([c - 60, y, c + 60, y + 80], 200, 340, fill=INK, width=13)


def extras(d, opts):
    c = S // 2
    if "blush" in opts:
        for x in (c - 150, c + 150):
            d.ellipse([x - 40, 270, x + 40, 305], fill=BLUSH)
    if "round_glasses" in opts:
        for x in (c - 95, c + 95):
            d.ellipse([x - 62, 158, x + 62, 282], outline=INK, width=12)
        d.line([c - 33, 215, c + 33, 215], fill=INK, width=10)
    if "sunglasses" in opts:
        d.rounded_rectangle([c - 175, 170, c - 15, 265], 22, fill=INK)
        d.rounded_rectangle([c + 15, 170, c + 175, 265], 22, fill=INK)
        d.rectangle([c - 20, 190, c + 20, 205], fill=INK)
        d.line([c - 150, 190, c - 110, 190], fill=(255, 255, 255, 140), width=8)
        d.line([c + 40, 190, c + 80, 190], fill=(255, 255, 255, 140), width=8)
    if "mustache" in opts:
        d.chord([c - 70, 285, c + 70, 345], 180, 360, fill=(90, 55, 30, 255))
    if "confident" in opts:  # sourcils hauts et fins, très sûr de lui
        for x, sgn in ((c - 95, 1), (c + 95, -1)):
            d.polygon([(x - 48 * sgn, 172), (x + 42 * sgn, 140), (x + 44 * sgn, 156), (x - 46 * sgn, 186)],
                      fill=(40, 24, 14, 255))
    if "stubble" in opts:  # barbe de trois jours très légère
        d.chord([c - 160, 290, c + 160, 480], 0, 180, fill=(90, 55, 35, 45))
    if "sparkle" in opts:  # éclat sur les dents
        x, y = c + 70, 330
        d.polygon([(x, y - 34), (x + 9, y - 9), (x + 34, y), (x + 9, y + 9), (x, y + 34), (x - 9, y + 9),
                   (x - 34, y), (x - 9, y - 9)], fill=WHITE, outline=INK)
    if "thin_mustache" in opts:
        d.line([c - 55, 300, c + 55, 300], fill=(20, 12, 8, 200), width=9)
    if "goatee" in opts:
        d.polygon([(c - 26, 478), (c + 26, 478), (c + 12, 505), (c - 12, 505)], fill=(20, 12, 8, 210))
    if "hype_brows" in opts:
        for x, sgn in ((c - 95, 1), (c + 95, -1)):
            d.line([x - 40 * sgn, 140, x + 36 * sgn, 118], fill=INK, width=14)
    if "sweat" in opts:
        x, y = c + 190, 110
        d.polygon([(x, y - 45), (x - 26, y + 5), (x + 26, y + 5)], fill=SWEAT)
        d.ellipse([x - 27, y - 22, x + 27, y + 32], fill=SWEAT)
    if "red_eyes" in opts:
        for x in (c - 95, c + 95):
            d.ellipse([x - 45, 175, x + 45, 265], fill=(255, 40, 60, 255))


EXPR = {
    "neutral": ("dots", None, "flat"),
    "smile": ("dots", None, "smile"),
    "happy": ("happy", None, "open"),
    "stress": ("wide", "worried", "wavy"),
    "effort": ("squeeze", "angry", "teeth"),
    "shock": ("wide", "worried", "o"),
    "cool": ("none", None, "smirk"),
    "angry": ("dots", "angry", "frown"),
    "sleep": ("happy", None, "flat"),
    "snore": ("happy", None, "o"),
    "cry": ("squeeze", "worried", "open"),
    "yell": ("squeeze", "angry", "open"),
    "smug": ("dots", "flat", "smirk"),
    "grin": ("dots", None, "grin"),
    "siuu": ("squeeze", None, "shout"),
    "wink_grin": ("happy", None, "grin"),
    "hype": ("wide", None, "bark"),
    "bark": ("squeeze", None, "bark"),
    "meeting": ("squeeze", "angry", "shout"),
}


def make_face(expr, opts=(), path=None):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    eyes, br, mo = EXPR[expr]
    if "sunglasses" in opts:
        eyes = "none"
    {"dots": eyes_dots, "happy": eyes_closed_happy, "squeeze": eyes_squeeze,
     "wide": eyes_wide, "none": lambda d: None}[eyes](d)
    if br:
        brows(d, br)
    mouth(d, mo)
    extras(d, opts)
    if path:
        img.save(path)
    return img


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    presets = {
        # Julien : lunettes rondes
        "julien_neutral": ("neutral", ["round_glasses"]),
        "julien_smile": ("smile", ["round_glasses", "blush"]),
        "julien_stress": ("stress", ["round_glasses", "sweat"]),
        "julien_effort": ("effort", ["round_glasses", "sweat"]),
        "julien_happy": ("happy", ["round_glasses", "blush"]),
        # Brigade / Kévin : lunettes noires
        "cool": ("cool", ["sunglasses"]),
        "cool_happy": ("happy", ["sunglasses", "blush"]),
        "kevin_angry": ("angry", ["sweat"]),
        # Génériques
        "smile": ("smile", ["blush"]),
        "neutral": ("neutral", []),
        "stress": ("stress", ["sweat"]),
        "shock": ("shock", ["sweat"]),
        "happy": ("happy", ["blush"]),
        "relaxed": ("sleep", ["blush"]),
        "mamie": ("smile", ["round_glasses", "blush"]),
        "mustache_smile": ("smile", ["mustache", "blush"]),
        "student_cool": ("cool", ["sunglasses"]),
        "julien_cool": ("smile", ["sunglasses"]),
        "julien_snore": ("snore", ["round_glasses"]),
        "julien_shock": ("shock", ["round_glasses", "sweat"]),
        "julien_angry": ("effort", ["round_glasses"]),
        "julien_cry": ("happy", ["round_glasses", "blush"]),
        "lea_smile": ("smile", ["blush"]),
        "lea_yell": ("yell", []),
        "lea_angry": ("angry", []),
        "lea_cool": ("happy", ["sunglasses", "blush"]),
        "kevin_cool": ("cool", ["sunglasses", "mustache"]),
        "kevin_smug": ("smug", ["mustache"]),
        "kevin_shock": ("shock", ["mustache", "sweat"]),
        "kevin_yell": ("yell", ["mustache"]),
        "baby_happy": ("happy", ["blush"]),
        "baby_cry": ("cry", []),
        "barbu_zen": ("sleep", []),
        "shock_red": ("shock", ["sweat"]),
        "chill_red_eyes": ("cool", ["sunglasses"]),
        # Ronaldo (caricature) : sourire éclatant, sourcils sûrs d'eux
        "rona_grin": ("grin", ["confident", "stubble", "sparkle"]),
        "rona_wink": ("wink_grin", ["confident", "stubble", "sparkle"]),
        "rona_siuu": ("siuu", ["stubble"]),
        "rona_cool": ("grin", ["sunglasses", "stubble"]),
        # IShowSpeed (caricature) : énorme énergie, moustache fine
        "speed_grin": ("grin", ["thin_mustache", "hype_brows", "goatee"]),
        "speed_hype": ("hype", ["thin_mustache", "hype_brows", "goatee"]),
        "speed_bark": ("bark", ["thin_mustache", "goatee"]),
        "speed_shock": ("shock", ["thin_mustache", "goatee"]),
        "rona_bark": ("bark", ["stubble"]),
        "rona_sad": ("cry", ["stubble"]),
        "rona_shock": ("shock", ["stubble"]),
        "gen_siuu": ("siuu", ["blush"]),
        "gen_bark": ("bark", []),
        "mustache_siuu": ("siuu", ["mustache"]),
        "mustache_bark": ("bark", ["mustache"]),
        "mamie_siuu": ("siuu", ["round_glasses"]),
        "mamie_bark": ("bark", ["round_glasses"]),
        "cop": ("smile", ["mustache"]),
        "cop_siuu": ("siuu", ["mustache"]),
        "cop_bark": ("bark", ["mustache"]),
        "cop_angry": ("angry", ["mustache"]),
        "baby_siuu": ("siuu", ["blush"]),
        "pres_yell": ("meeting", ["blush"]),
    }
    for name, (e, o) in presets.items():
        make_face(e, o, os.path.join(out, name + ".png"))
    print(len(presets), "visages ->", out)
