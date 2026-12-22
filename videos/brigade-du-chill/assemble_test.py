#!/usr/bin/env python3
"""Monte le test (≈28 s) : plans rendus + VO + chant + sous-titres + overlays.

python3 assemble_test.py  ->  out/test_chill.mp4
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "..", ".claude", "skills", "tiktok-histoire-blocs")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import make_captions as MC  # noqa: E402

FONTS = os.path.join(SKILL, "assets", "fonts")
R = os.path.join(HERE, "blender", "renders")
A = os.path.join(HERE, "audio")
OUT = os.path.join(HERE, "out")
TMP = os.path.join(OUT, "tmp")
os.makedirs(TMP, exist_ok=True)
FPS = 30

# (plan, début, fin) en secondes sur la timeline finale
EDIT = [("s1_aerien", 0.00, 4.20), ("s2_boulanger", 4.20, 6.95), ("s3_pilote", 6.95, 9.80),
        ("s4_eleve", 9.80, 12.45), ("s5_mamie", 12.45, 14.26), ("s6_chien", 14.26, 16.05),
        ("s7_cafe", 16.05, 18.10), ("s8_brigade_arrive", 18.10, 19.95), ("s9_chant", 19.95, 25.20),
        ("s10_transat", 25.20, 28.20)]
END = EDIT[-1][2]

# (fichier, début source, fin source, position timeline)
AUDIO = [("narr_A.mp3", 0.0, 19.95, 0.0), ("chant.mp3", 0.0, 5.25, 19.95), ("narr_A.mp3", 20.40, 22.95, 25.20)]


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


# ------------------------------------------------------------------ vidéo
def video():
    parts = []
    for shot, t0, t1 in EDIT:
        n = round((t1 - t0) * FPS)
        out = os.path.join(TMP, shot + ".mp4")
        run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(R, shot, "f_%04d.png"),
             "-frames:v", str(n), "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
             "-c:v", "libx264", "-crf", "16", "-preset", "fast", out])
        parts.append(out)
    lst = os.path.join(TMP, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", os.path.join(TMP, "video.mp4")])


# ------------------------------------------------------------------- audio
def audio():
    inputs, filt = [], []
    for i, (f, s0, s1, pos) in enumerate(AUDIO):
        inputs += ["-i", os.path.join(A, f)]
        vol = "0.9" if f.startswith("chant") else "1.0"
        filt.append(f"[{i}:a]atrim={s0}:{s1},asetpts=PTS-STARTPTS,volume={vol},"
                    f"adelay={int(pos * 1000)}|{int(pos * 1000)}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(AUDIO)))
    filt.append(f"{mix}amix=inputs={len(AUDIO)}:normalize=0,apad,atrim=0:{END},"
                f"loudnorm=I=-15:TP=-1.5:LRA=11[out]")
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]",
         "-ar", "48000", "-ac", "2", os.path.join(TMP, "audio.wav")])


# --------------------------------------------------------- sous-titres ASS
def captions():
    T = json.load(open(os.path.join(A, "timings.json"), encoding="utf-8"))
    segs = []
    for f, s0, s1, pos in AUDIO:
        key = f[:-4]
        if key == "chant":
            continue
        words = [dict(w, start=w["start"] - s0 + pos, end=w["end"] - s0 + pos)
                 for w in T[key] if s0 - 0.05 <= w["start"] < s1]
        segs.append({"speaker": "narrateur", "words": words})
    overlays = [
        {"type": "song_tag", "text": "CHILL CHILL, JUST VIBING", "start": 19.95, "end": 25.2},
        {"type": "impact", "text": "BRIGADE DU CHILL", "start": 18.6, "end": 19.95, "color": "48E0FC"},
        {"type": "chapter", "text": "ZONE CHILL", "start": 0.0, "end": 4.2},
    ]
    src = os.path.join(TMP, "captions.json")
    json.dump({"segments": segs, "overlays": overlays}, open(src, "w"), ensure_ascii=False)
    ass = os.path.join(TMP, "captions.ass")
    MC.main(src, ass)
    with open(ass, "a", encoding="utf-8") as fh:
        fh.write(gauge_events())
    return ass


# -------------------------------------------------- stressomètre (overlay)
GAUGE = [  # (t, valeur %) — interpolation linéaire
    (4.2, 0), (16.05, 0), (16.6, 0), (17.0, 35), (17.6, 70), (18.1, 90), (19.95, 96),
    (22.2, 99), (23.6, 40), (24.6, 0), (28.2, 0)]


def gauge_value(t):
    for (a, va), (b, vb) in zip(GAUGE, GAUGE[1:]):
        if a <= t <= b:
            return va + (vb - va) * (t - a) / (b - a) if b > a else vb
    return 0


def color_for(v):
    # vert -> jaune -> rouge (BGR pour ASS)
    if v < 40:
        return "6BE32B"
    if v < 75:
        return "2FC8FF"
    return "3B3BFF"


def gauge_events():
    x0, y0, w, h = 240, 1430, 600, 56
    ts = MC.ts
    lines = []
    t, step = 4.2, 0.1
    while t < END - 1e-6:
        v = gauge_value(t + step / 2)
        fill = max(0.0, min(1.0, v / 100)) * (w - 8)
        a, b = ts(t), ts(t + step)
        lines.append(f"Dialogue: 3,{a},{b},VO,,0,0,0,,{{\\an7\\pos({x0},{y0 - 72})\\bord0\\shad0"
                     f"\\fs50\\c&HFFFFFF&\\3c&H000000&\\bord4}}STRESSOMÈTRE  {int(round(v))} %\n")
        lines.append(f"Dialogue: 3,{a},{b},VO,,0,0,0,,{{\\an7\\pos({x0},{y0})\\bord4\\3c&HFFFFFF&"
                     f"\\1c&H201818&\\shad0\\p1}}m 0 0 l {w} 0 {w} {h} 0 {h}{{\\p0}}\n")
        if fill > 1:
            lines.append(f"Dialogue: 4,{a},{b},VO,,0,0,0,,{{\\an7\\pos({x0 + 4},{y0 + 4})\\bord0\\shad0"
                         f"\\1c&H{color_for(v)}&\\p1}}m 0 0 l {fill:.0f} 0 {fill:.0f} {h - 8} 0 {h - 8}{{\\p0}}\n")
        t += step
    return "".join(lines)


def final(ass):
    out = os.path.join(OUT, "test_chill.mp4")
    run(["ffmpeg", "-y", "-i", os.path.join(TMP, "video.mp4"), "-i", os.path.join(TMP, "audio.wav"),
         "-vf", f"ass={ass}:fontsdir={FONTS}", "-c:v", "libx264", "-preset", "slow", "-crf", "18",
         "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-shortest",
         "-movflags", "+faststart", out])
    print("->", out)


if __name__ == "__main__":
    video()
    audio()
    final(captions())
