"""Monte « Ville SIUUU » v1 : plans Blender + voix (narration + SIUUU/WOUF réels) + sous-titres mot à mot.

python3 assemble_v1.py  ->  out/ville_siuuu_v1.mp4 (+ _sans_texte)
Contrôles audio : pas de saturation (limiteur -1,5 dBTP), recherche de clics (sauts d'échantillon isolés).
"""
import json, os, subprocess, sys, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "..", ".claude", "skills", "tiktok-histoire-blocs")
FONTS = os.path.join(SKILL, "assets", "fonts")
sys.path.insert(0, os.path.join(SKILL, "scripts"))
import make_captions as MC  # noqa

AUD = os.path.join(HERE, "audio")
REN = os.path.join(HERE, "blender", "renders_v1")
OUT = os.path.join(HERE, "out")
TMP = os.path.join(OUT, "tmp_v1")
os.makedirs(TMP, exist_ok=True)
FPS = 24
SR = 48000

TA = json.load(open(os.path.join(AUD, "timeline_audio.json")))
WD, EV, TOTAL = TA["words"], TA["events"], TA["total"]


def run(cmd):
    subprocess.run(cmd, check=True)


def load(f, sr=SR):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


# ------------------------------------------------------------ 1. mots recalés sur la voix réelle
voice = load(os.path.join(AUD, "voice.wav"), 16000)
env = np.sqrt(np.convolve(voice ** 2, np.ones(160) / 160, "same"))[::160]  # 10 ms
TH = 0.012


def onset(t, limit):
    """Si la voix est silencieuse juste après t (>= 0,1 s), le mot commence à la reprise."""
    i = int(t * 100)
    if i + 10 < len(env) and env[i:i + 10].max() < TH:
        j = i
        while j < min(len(env), int(limit * 100)) and env[j] < TH:
            j += 1
        return j / 100
    return t


words = []
for k, w in enumerate(WD):
    lim = WD[k + 1]["start"] if k + 1 < len(WD) else w["start"] + 1
    s = onset(w["start"], min(lim, w["start"] + 0.8))
    words.append({"w": w["w"].replace(" :", " :").replace(" ?", " ?"), "start": round(s, 3),
                  "end": round(max(s + 0.12, w["end"]), 3)})
moved = sum(1 for a, b in zip(WD, words) if abs(a["start"] - b["start"]) > 0.05)

# ------------------------------------------------------------ 2. sous-titres
overlays = []
for e in EV:
    if e["type"] == "siuu":
        overlays.append({"type": "impact", "text": "SIUUU !", "start": e["at"] + 0.05, "end": e["at"] + e["dur"]})
    elif e["type"] == "wouf":
        overlays.append({"type": "impact", "text": "WOUF !", "start": e["at"] + 0.02, "end": e["at"] + e["dur"] + 0.25,
                         "color": "FFFFFF"})
# la nouvelle loi, en grand (plan s20)
overlays.append({"type": "impact", "text": r"{\fs96}LOI N°1 : ABOYER", "start": WD[137]["start"], "end": WD[148]["start"]})
cap_json = os.path.join(TMP, "captions.json")
json.dump({"segments": [{"speaker": "narrateur", "words": words}], "overlays": overlays},
          open(cap_json, "w"), ensure_ascii=False)
ass = os.path.join(TMP, "captions.ass")
MC.main(cap_json, ass)

# ------------------------------------------------------------ 3. audio : niveau, limiteur, contrôle clics
mix = os.path.join(TMP, "mix.wav")
# loudnorm 2 passes (linéaire : pas de pompage) puis limiteur doux
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(AUD, "voice.wav"), "-af",
                    "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True)
m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
af = ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
      f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
      f"measured_thresh={m['input_thresh']}:offset={m['target_offset']},"
      "alimiter=limit=0.84:attack=5:release=50:level=false")
run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(AUD, "voice.wav"), "-af", af, "-ar", str(SR), "-ac", "2",
     "-c:a", "pcm_s16le", mix])
y = load(mix)
pk = float(np.abs(y).max())
d = np.abs(np.diff(y))
# clic = saut isolé bien plus grand que le voisinage
loc = np.convolve(d, np.ones(64) / 64, "same")
clicks = np.where((d > 0.25) & (d > 8 * loc + 1e-4))[0]
print(f"audio : crête {20 * np.log10(pk):.2f} dBFS, clics suspects : {len(clicks)}")

# ------------------------------------------------------------ 4. vidéo
src = open(os.path.join(HERE, "blender", "shots_v1.py")).read()
w = lambda i: WD[i]["start"]  # noqa


def ev(after, nth=1):
    k = 0
    for e in EV:
        if e["after"] == after:
            k += 1
            if k == nth:
                return e["at"]


a = src.index("CUTS = ["); b = src.index("]\nEDIT") + 1
exec(src[a:b])
EDIT = [(k, t, (CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL)) for i, (k, t) in enumerate(CUTS)]
parts = []
for k, t0, t1 in EDIT:
    nfr = int(round(t1 * FPS)) - int(round(t0 * FPS))
    have = len([f for f in os.listdir(os.path.join(REN, k)) if f.endswith(".png")])
    assert have >= nfr, f"{k}: {have} < {nfr}"
    p = os.path.join(TMP, k + ".mp4")
    run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(REN, k, "f_%04d.png"),
         "-frames:v", str(nfr), "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p", "-c:v", "libx264",
         "-crf", "16", "-preset", "medium", "-r", str(FPS), p])
    parts.append(p)
lst = os.path.join(TMP, "concat.txt")
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
video = os.path.join(TMP, "video.mp4")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", video])

final = os.path.join(OUT, "ville_siuuu_v1.mp4")
plain = os.path.join(OUT, "ville_siuuu_v1_sans_texte.mp4")
for dst, vf in ((final, f"ass={ass}:fontsdir={FONTS}"), (plain, "null")):
    run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", mix, "-vf", vf, "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-ar", str(SR), "-shortest", "-movflags", "+faststart", dst])
print("mots recalés :", moved, "->", final)
