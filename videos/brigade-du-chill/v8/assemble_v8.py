#!/usr/bin/env python3
"""Monte la vidéo v8 : plans Blender + mix audio + sous-titres + habillage.

python3 assemble_v8.py            -> out/brigade_du_chill_v8.mp4 (+ kit de montage)
Pré-requis : blender/renders_v8/<plan>/f_####.png, v5/mix.wav (mix.py), v5/timeline.json.
"""
import json, os, subprocess, sys, shutil, csv

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILL = os.path.join(ROOT, "..", "..", ".claude", "skills", "tiktok-histoire-blocs")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "blender"))
import make_captions as MC  # noqa
FONTS = os.path.join(SKILL, "assets", "fonts")
R = os.path.join(ROOT, "blender", "renders_v8")
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(OUT, "tmp_v8")
KIT = os.path.join(OUT, "kit_montage_v8")
os.makedirs(TMP, exist_ok=True)
FPS = 24

TL = json.load(open(os.path.join(HERE, "timeline.json")))
EDIT = [tuple(e) for e in TL["edit"]]
EV = TL["events"]
END = TL["total"]
sys.path.insert(0, HERE)
from timeline import W, P as PT, E as ET  # noqa
P = {e["id"]: e for e in EV}
SEG = json.load(open(os.path.join(ROOT, "audio_v7", "narr_segments_r.json"), encoding="utf-8"))
SEG8 = json.load(open(os.path.join(ROOT, "audio_v8", "segments.json"), encoding="utf-8"))
for _k in range(10, 35): SEG[_k - 1] = SEG8[f"N{_k:02d}"]
K7 = json.load(open(os.path.join(ROOT, "audio_v7", "kevin7_words.json"), encoding="utf-8"))
T5 = json.load(open(os.path.join(ROOT, "audio_v5", "timings.json"), encoding="utf-8"))
REFRAINS = [e for e in EV if e["id"].startswith("R")]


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
SPEAKER = {"lea": "autre", "kevin7": "autre", "julien_pmf": "autre"}
NO_CAPTION = {"N34"}  # la question finale est affichée en grand


def captions():
    segs = []
    for e in EV:
        if e["type"] != "vo" or e["id"] in NO_CAPTION:
            continue
        if e["id"] in SEG8:
            src_words, key = SEG8[e["id"]], "narr"
        elif e["id"].startswith("N"):
            src_words, key = SEG[int(e["id"][1:]) - 1], "narr"
        else:
            key = os.path.basename(e["file"])[:-4]; src_words = K7 if key == "kevin7" else T5[key]
        tp = e["tempo"]
        ws = [dict(w=w["w"], start=e["at"] + (w["start"] - e["src_in"]) / tp,
                   end=e["at"] + (w["end"] - e["src_in"]) / tp)
              for w in src_words if e["src_in"] - 0.05 <= w["start"] < e["src_out"]]
        segs.append({"speaker": SPEAKER.get(key, "narrateur"), "words": ws})
    ov = []
    a = lambda i: P[i]["at"]
    chapters = [("ZONE CHILL", 0, a("N06")), ("LA RÈGLE", a("N06"), a("N08")), ("CAMP ZEN", a("N08"), a("N11")),
                ("JULIEN", a("N11"), a("N16")), ("LE PLAN", a("N16"), a("N19")), ("JOUR J", a("N19"), a("N26")),
                ("MATERNITÉ", a("N26"), W(33, 8)), ("CAMP ZEN", W(33, 8), END)]
    for t, x, y in chapters:
        ov.append({"type": "chapter", "text": t, "start": x, "end": y})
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
    s = ev(a, b, f"{{\\an5\\pos(540,520)\\fnPoppins Black\\fs118\\bord9\\shad4\\1c&H{YEL}&\\3c&H{DARK}&"
                  f"\\fscx160\\fscy160\\t(0,110,\\fscx100\\fscy100)\\frz4}}♪ {text} ♪", 8)
    return s


def word_tag(a, b, text, y=520, fs=110):
    return ev(a, b, f"{{\\an5\\pos(540,{y})\\fnPoppins Black\\fs{fs}\\bord9\\shad4\\1c&H{YEL}&\\3c&H{DARK}&"
                    f"\\fscx150\\fscy150\\t(0,110,\\fscx100\\fscy100)}}{text}", 8)


def hud(a, b, k, zen=False):
    """Compteur d'avertissements : 3 cases, k cartons rouges (+ « = CAMP ZEN » quand il y en a 3)."""
    x0, y0 = 300, 1390
    s = rect(x0 - 30, y0 - 20, 500 if not zen else 690, 150, DARK, alpha="40", a=a, b=b, extra="\\fad(100,150)")
    for i in range(3):
        on = i < k
        s += rect(x0 + i * 110, y0, 84, 112, "2E2EE0" if on else "FFFFFF", alpha="00" if on else "B0", a=a, b=b,
                  extra="\\fad(100,150)" + ("\\fscx300\\fscy300\\t(0,160,\\fscx100\\fscy100)" if i == k - 1 else ""))
    lab = "= CAMP ZEN" if zen else f"{k}/3"
    s += ev(a, b, f"{{\\an4\\pos({x0 + 340},{y0 + 56})\\fnPoppins Black\\fs{58 if zen else 64}\\bord5\\shad0"
                  f"\\1c&H{YEL}&\\3c&H{DARK}&\\fad(100,150)}}{lab}", 6)
    return s


def calendar(a, b, label):
    x, y = 780, 170
    s = rect(x, y, 240, 190, WHITE, a=a, b=b, extra="\\fad(100,100)")
    s += rect(x, y, 240, 56, "2E2EE0", a=a, b=b, extra="\\fad(100,100)")
    s += ev(a, b, f"{{\\an5\\pos({x + 120},{y + 28})\\fnPoppins ExtraBold\\fs34\\bord0\\shad0\\1c&H{WHITE}&\\fad(100,100)}}CALENDRIER", 6)
    s += ev(a, b, f"{{\\an5\\pos({x + 120},{y + 122})\\fnPoppins Black\\fs{60 if len(label) < 8 else 52}\\bord0\\shad0"
                  f"\\1c&H{DARK}&\\fscx140\\fscy140\\t(0,140,\\fscx100\\fscy100)\\fad(100,100)}}{label}", 6)
    return s


def extras():
    a = lambda i: P[i]["at"]
    e_ = lambda i: P[i]["at"] + P[i]["dur"]
    s = ""
    for r in REFRAINS:
        s += refrain_tag(r["at"], r["at"] + r["dur"])
    s += word_tag(a("G") + 0.3, e_("G"), "FACILE\\NÀ GRASP", y=300)
    pass  # literally retiré
    s += word_tag(a("K2"), e_("K2") + 0.5, "#RELAXMAN", fs=120)
    s += ev(W(7, 3), a("R1"), f"{{\\an5\\pos(540,560)\\fnPoppins Black\\fs130\\bord10\\shad4\\1c&H1A7AFF&\\3c&H{DARK}&"
                              f"\\fscx150\\fscy150\\t(0,120,\\fscx100\\fscy100)}}BRIGADE\\NDU CHILL", 7)
    s += lower_third(a("N11") + 0.1, W(11, 5), "JULIEN", "futur papa")
    s += hud(W(11, 8), e_("N11") + 0.3, 2)
    s += lower_third(W(20, 4), e_("K1"), "KÉVIN", "chef de la Brigade")
    s += stamp(W(12, 19, "end") - 0.25, a("N13") + 0.6, "AVERTISSEMENT 1")
    s += hud(W(12, 19, "end") - 0.25, a("N13") + 0.6, 1)
    s += stamp(W(14, 7, "end") - 0.25, a("N15") + 0.75, "AVERTISSEMENT 2")
    s += hud(W(14, 7, "end") - 0.25, e_("N15"), 2)
    s += stamp(W(32, 4), a("N33") + 0.8, "AVERTISSEMENT 3")
    s += hud(W(32, 4), a("N33") + 0.8, 3)
    s += hud(a("N33") + 0.8, W(33, 8), 3, zen=True)
    s += calendar(W(16, 5), a("N17"), "9 MOIS")
    s += calendar(a("N17"), a("N18"), "MOIS 1")
    d18 = (a("N19") - a("N18")) / 7
    for k in range(2, 9):
        s += calendar(a("N18") + (k - 2) * d18, a("N18") + (k - 1) * d18, f"MOIS {k}")
    s += calendar(a("N19"), a("N20"), "JOUR J")
    q0 = a("N34")
    s += rect(60, 1180, 960, 330, DARK, alpha="30", a=q0, b=END, extra="\\fad(150,0)")
    s += ev(q0, END, f"{{\\an5\\pos(540,1275)\\fnPoppins Black\\fs78\\bord0\\shad0\\1c&H{WHITE}&"
                     f"\\fad(150,0)}}Et toi…\\Nt'aurais craqué ?", 9)
    s += ev(q0 + 0.5, END, f"{{\\an5\\pos(540,1440)\\fnPoppins Black\\fs70\\bord0\\shad0\\1c&H{YEL}&"
                           f"\\fscx140\\fscy140\\t(0,150,\\fscx100\\fscy100)}}OUI ou NON ?", 9)
    return s


# ------------------------------------------------------------------ final
def final(ass, name="brigade_du_chill_v8.mp4", burn=True):
    out = os.path.join(OUT, name)
    vf = "scale=1080:1920"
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
        for e in EV:
            if e["type"] == "pad" or e["dur"] == 0:
                continue
            w.writerow(["audio_" + e["type"], e["id"], e["at"], round(e["at"] + e["dur"], 3),
                        os.path.basename(e.get("file") or "thud"), e.get("src_in", 0), e.get("src_out", 0.5)])
    print("kit ->", KIT)


if __name__ == "__main__":
    video()
    ass = captions()
    final(ass)
    final(ass, "brigade_du_chill_v8_sans_texte.mp4", burn=False)
    kit(ass)
