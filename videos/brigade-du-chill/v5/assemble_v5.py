#!/usr/bin/env python3
"""Monte la vidéo v5 : plans Blender + mix audio + sous-titres + habillage.

python3 assemble_v5.py            -> out/brigade_du_chill_v5.mp4 (+ kit de montage)
Pré-requis : blender/renders_v5/<plan>/f_####.png, v5/mix.wav (mix.py), v5/timeline.json.
"""
import json, os, subprocess, sys, shutil, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILL = os.path.join(ROOT, "..", "..", ".claude", "skills", "tiktok-histoire-blocs")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "blender"))
import make_captions as MC  # noqa
FONTS = os.path.join(SKILL, "assets", "fonts")
R = os.path.join(ROOT, "blender", "renders_v5")
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(OUT, "tmp_v5")
KIT = os.path.join(OUT, "kit_montage_v5")
os.makedirs(TMP, exist_ok=True)
FPS = 24

# EDIT importé depuis shots_v5 sans lancer Blender
src = open(os.path.join(ROOT, "blender", "shots_v5.py"), encoding="utf-8").read()
EDIT = eval(src[src.index("EDIT = [") + 7: src.index("]\nDUR") + 1])
END = EDIT[-1][2]
TL = json.load(open(os.path.join(HERE, "timeline.json")))
sys.path.insert(0, HERE)
TEMPO = 1.2
T = json.load(open(os.path.join(ROOT, "audio_v5", "timings.json"), encoding="utf-8"))
REFRAINS = [e for e in TL if e["id"].startswith("R")]


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode:
        print(r.stderr.decode()[-2000:]); raise SystemExit(1)


# ------------------------------------------------------------------ vidéo
def video():
    parts = []
    for shot, t0, t1 in EDIT:
        n = round(t1 * FPS) - round(t0 * FPS)
        out = os.path.join(TMP, shot + ".mp4")
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(R, shot, "f_%04d.png"),
             "-frames:v", str(n), "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
             "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-r", str(FPS), out])
        parts.append(out)
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(TMP, "video.mp4")])


# ------------------------------------------------------ sous-titres + habillage
SPEAKER = {"lea": "autre", "kevin": "autre", "julien_pmf": "autre"}


def captions():
    segs = []
    for e in TL:
        if e["type"] != "vo":
            continue
        key = os.path.basename(e["file"])[:-4]
        ws = [dict(w=w["w"], start=e["at"] + (w["start"] - e["src_in"]) / TEMPO,
                   end=e["at"] + (w["end"] - e["src_in"]) / TEMPO)
              for w in T[key] if e["src_in"] - 0.05 <= w["start"] < e["src_out"]]
        segs.append({"speaker": SPEAKER.get(key, "narrateur"), "words": ws})
    ov = []
    chapters = [("ZONE CHILL", 0, 13.2), ("LA RÈGLE", 16.3, 24.1), ("CAMP ZEN", 24.1, 31.15),
                ("JULIEN", 31.15, 49.2), ("LE PLAN", 49.2, 61.05), ("JOUR J", 61.05, 85.2),
                ("MATERNITÉ", 85.2, 91.9), ("CAMP ZEN", 91.9, END)]
    for t, a, b in chapters:
        ov.append({"type": "chapter", "text": t, "start": a, "end": b})
    js = os.path.join(TMP, "captions.json")
    json.dump({"segments": segs, "overlays": ov}, open(js, "w"), ensure_ascii=False)
    ass = os.path.join(TMP, "captions.ass")
    MC.main(js, ass)
    with open(ass, "a", encoding="utf-8") as fh:
        fh.write(extras())
    return ass


ts = MC.ts
YEL, RED, DARK, WHITE = "48E0FC", "3B3BFF", "201818", "FFFFFF"


def ev(a, b, body, layer=5, style="VO"):
    return f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{body}\n"


def rect(x, y, w, h, color, alpha="00", layer=5, a=0, b=0, extra=""):
    return ev(a, b, f"{{\\an7\\pos({x},{y})\\bord0\\shad0\\1c&H{color}&\\1a&H{alpha}&{extra}\\p1}}"
                    f"m 0 0 l {w} 0 {w} {h} 0 {h}{{\\p0}}", layer)


def lower_third(a, b, name, role):
    x, y = 60, 1390
    s = rect(x, y, 560, 104, YEL, a=a, b=b, extra="\\fad(120,150)")
    s += rect(x, y + 104, 560, 64, DARK, a=a, b=b, extra="\\fad(120,150)")
    s += ev(a, b, f"{{\\an7\\pos({x + 26},{y + 6})\\fnPoppins Black\\fs80\\bord0\\shad0\\1c&H{DARK}&\\fad(120,150)}}{name}", 6)
    s += ev(a, b, f"{{\\an7\\pos({x + 26},{y + 110})\\fnPoppins ExtraBold\\fs42\\bord0\\shad0\\1c&H{WHITE}&\\fad(120,150)}}{role}", 6)
    return s


def stamp(a, b, text):
    return ev(a, b, f"{{\\an5\\pos(540,860)\\fnPoppins Black\\fs96\\frz-12\\bord8\\shad0\\1c&H{RED}&\\3c&H{WHITE}&"
                    f"\\fscx260\\fscy260\\t(0,140,\\fscx100\\fscy100)}}{text}", 7)


def cards(a, b, k):
    s = ""
    for i in range(k):
        s += rect(660 + i * 92, 1395, 70, 100, "2E2EE0", a=a + i * 0.25, b=b, extra="\\frz-8\\fad(80,0)")
    return s


def refrain_tag(a, b, text="CHILL CHILL\\NJUST VIBIN"):
    # grand texte jaune qui « pop » + flash blanc
    s = ev(a, a + 0.12, f"{{\\an7\\pos(0,0)\\bord0\\shad0\\1c&HFFFFFF&\\1a&H60&\\p1}}m 0 0 l 1080 0 1080 1920 0 1920{{\\p0}}", 8)
    s += ev(a, b, f"{{\\an5\\pos(540,520)\\fnPoppins Black\\fs118\\bord9\\shad4\\1c&H{YEL}&\\3c&H{DARK}&"
                  f"\\fscx160\\fscy160\\t(0,110,\\fscx100\\fscy100)\\frz4}}♪ {text} ♪", 8)
    return s


def word_tag(a, b, text, y=520, fs=110):
    return ev(a, b, f"{{\\an5\\pos(540,{y})\\fnPoppins Black\\fs{fs}\\bord9\\shad4\\1c&H{YEL}&\\3c&H{DARK}&"
                    f"\\fscx150\\fscy150\\t(0,110,\\fscx100\\fscy100)}}{text}", 8)


def extras():
    s = ""
    for e in REFRAINS:
        s += refrain_tag(e["at"], e["at"] + e["dur"])
    g = next(e for e in TL if e["id"] == "G")
    s += word_tag(g["at"] + 0.3, g["at"] + g["dur"], "FACILE\\NÀ GRASP")
    l = next(e for e in TL if e["id"] == "L")
    s += word_tag(l["at"], l["at"] + l["dur"] + 0.15, "LITERALLY")
    c = next(e for e in TL if e["id"] == "CH")
    s += word_tag(c["at"], c["at"] + 0.9, "CHILL ?", y=520, fs=130)
    s += ev(14.75, 16.3, f"{{\\an5\\pos(540,850)\\fnPoppins Black\\fs140\\bord10\\shad4\\1c&H1A7AFF&\\3c&H{DARK}&"
                         f"\\fscx150\\fscy150\\t(0,120,\\fscx100\\fscy100)}}BRIGADE\\NDU CHILL", 7)
    s += lower_third(31.4, 34.8, "JULIEN", "futur papa")
    s += cards(32.9, 34.8, 2)
    s += lower_third(62.8, 65.05, "KÉVIN", "capitaine de la Brigade")
    s += stamp(37.35, 38.9, "AVERTISSEMENT 1")
    s += stamp(45.15, 46.7, "AVERTISSEMENT 2")
    s += stamp(90.95, 91.9, "AVERTISSEMENT 3")
    s += ev(92.4, END, f"{{\\an5\\pos(540,1320)\\fnPoppins Black\\fs76\\bord7\\shad3\\1c&H{WHITE}&\\3c&H{DARK}&"
                       f"\\fad(150,0)}}Julien a eu raison ?", 9)
    s += ev(92.9, END, f"{{\\an5\\pos(540,1430)\\fnPoppins Black\\fs64\\bord7\\shad3\\1c&H{YEL}&\\3c&H{DARK}&"
                       f"\\fad(150,0)}}#LibérezJulien", 9)
    s += ev(93.3, END, f"{{\\an5\\pos(540,1520)\\fnPoppins ExtraBold\\fs44\\bord5\\shad2\\1c&H{WHITE}&\\3c&H{DARK}&"
                       f"\\fad(150,0)}}dis-le en commentaire", 9)
    return s


# ------------------------------------------------------------------ final
def punch_filter():
    """Zoom « coup de poing » de 8 % pendant 0,3 s au début de chaque refrain."""
    cond = "+".join(f"between(t,{e['at']:.2f},{e['at'] + 0.3:.2f})" for e in REFRAINS)
    z = f"(1+0.08*({cond}))"
    return (f"crop=w='iw/{z}':h='ih/{z}':x='(iw-ow)/2':y='(ih-oh)/2',scale=1080:1920:flags=bicubic")


def final(ass, name="brigade_du_chill_v5.mp4", burn=True):
    out = os.path.join(OUT, name)
    vf = punch_filter()
    if burn:
        vf += f",ass={ass}:fontsdir={FONTS}"
    run(["ffmpeg", "-y", "-i", os.path.join(TMP, "video.mp4"), "-i", os.path.join(HERE, "mix.wav"),
         "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
         "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-shortest",
         "-movflags", "+faststart", out])
    print("->", out)
    return out


def kit(ass):
    os.makedirs(KIT, exist_ok=True)
    os.makedirs(os.path.join(KIT, "plans"), exist_ok=True)
    os.makedirs(os.path.join(KIT, "audio"), exist_ok=True)
    for shot, a, b in EDIT:
        shutil.copy(os.path.join(TMP, shot + ".mp4"), os.path.join(KIT, "plans", shot + ".mp4"))
    for f in ("voix", "sfx"):
        shutil.copy(os.path.join(HERE, "stems", f + ".wav"), os.path.join(KIT, "audio", f"piste_{f}.wav"))
    shutil.copy(os.path.join(HERE, "stems", "fille.wav"), os.path.join(KIT, "audio", "piste_sons_viraux.wav"))
    shutil.copy(os.path.join(HERE, "mix.wav"), os.path.join(KIT, "audio", "mix_complet.wav"))
    shutil.copy(ass, os.path.join(KIT, "sous_titres_habillage.ass"))
    with open(os.path.join(KIT, "montage.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["piste", "element", "debut_s", "fin_s", "source", "src_in", "src_out"])
        for shot, a, b in EDIT:
            w.writerow(["video", shot, a, b, f"plans/{shot}.mp4", 0, round(b - a, 3)])
        for e in TL:
            if e["type"] == "pad":
                continue
            w.writerow(["audio_" + e["type"], e["id"], e["at"], round(e["at"] + e["dur"], 3),
                        os.path.basename(e.get("file") or "thud"), e.get("src_in", 0), e.get("src_out", 0.5)])
    print("kit ->", KIT)


if __name__ == "__main__":
    video()
    ass = captions()
    final(ass)
    final(ass, "brigade_du_chill_v5_sans_texte.mp4", burn=False)
    kit(ass)
