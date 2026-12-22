"""Assemble la voix : narration ElevenLabs coupée dans ses silences + SIUUU / WOUF réels insérés.
Pas de chevauchement, fondus de 8 ms à chaque coupe, tout en float32 48 kHz -> pas de clic.
Sorties : voice.wav, timeline_audio.json (mots recalés + inserts)."""
import json, subprocess, numpy as np

SR = 48000
REF = "../sons_ref/"


def load(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def fade(x, a=0.008, b=0.008):
    na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x


def active_rms(x):
    f = x[: len(x) // 480 * 480].reshape(-1, 480)
    r = np.sqrt((f ** 2).mean(1))
    return np.sqrt((r[r > r.max() * 0.2] ** 2).mean())


narr = load("narr.wav")
W = json.load(open("words.json"))
env = np.sqrt(np.convolve(narr ** 2, np.ones(480) / 480, "same"))[::480]  # 10 ms
envs = np.convolve(env, np.ones(3) / 3, "same")


def idx(word, nth=1):
    k = 0
    for i, w in enumerate(W):
        if w["w"] == word:
            k += 1
            if k == nth: return i
    raise KeyError(word)


def cut_after(i):
    a = W[i]["end"] - 0.3
    b = (W[i + 1]["start"] + 0.12) if i + 1 < len(W) else len(narr) / SR
    fa, fb = int(a * 100), int(b * 100)
    return (fa + int(np.argmin(envs[fa:fb]))) / 100


# (mot après lequel on insère, type, fichier)
S1, S2 = "siuu_maire.wav", "siuu_boulanger.wav"
INS = [
    (idx("faire…"), "siuu", S1), (idx("baguette…"), "siuu", S2), (idx("route…"), "siuu", S2),
    (idx("rot…"), "siuu", S2), (idx("police…"), "siuu", S1), (idx("glace…"), "siuu", S2),
    (idx("poteau…"), "siuu", S2), (idx("aboyait."), "wouf", "wouf_double.wav"),
    (idx("parfaite…"), "siuu", S1), (idx("maire.", 2), "pause", None),
    (idx("boulanger…"), "wouf", "wouf_1.wav"), (idx("mamie…"), "wouf", "wouf_2.wav"),
    (idx("police…", 2), "wouf", "wouf_1.wav"), (len(W) - 1, "wouf", "wouf_double.wav"),
]
v_rms = active_rms(narr)
GAP_B, GAP_A = 0.06, 0.12
out, t, src0, events, shift = [], 0.0, 0.0, [], []
for i, typ, f in INS:
    c = cut_after(i) if i < len(W) - 1 else len(narr) / SR
    seg = fade(narr[int(src0 * SR): int(c * SR)].copy())
    shift.append((src0, c, t - src0))
    out.append(seg); t += len(seg) / SR
    if typ == "pause":
        out.append(np.zeros(int(0.35 * SR), np.float32)); t += 0.35
        events.append({"type": "pause", "after": W[i]["w"], "at": round(t - 0.35, 3)})
    else:
        x = load(REF + f)
        x = fade(x * (v_rms * 1.12 / active_rms(x)), 0.006, 0.03)
        out.append(np.zeros(int(GAP_B * SR), np.float32)); t += GAP_B
        events.append({"type": typ, "file": f, "after": W[i]["w"], "i": i, "at": round(t, 3), "dur": round(len(x) / SR, 3)})
        out.append(x); t += len(x) / SR
        out.append(np.zeros(int(GAP_A * SR), np.float32)); t += GAP_A
    src0 = c
if src0 < len(narr) / SR - 0.05:
    seg = fade(narr[int(src0 * SR):].copy()); shift.append((src0, len(narr) / SR, t - src0))
    out.append(seg); t += len(seg) / SR
y = np.concatenate(out)
y = np.concatenate([y, np.zeros(int(0.5 * SR), np.float32)])
pk = np.abs(y).max()
if pk > 0.89: y *= 0.89 / pk
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "voice.wav"],
               input=y.astype(np.float32).tobytes(), check=True)


def remap(s):
    for a, b, d in shift:
        if a - 1e-6 <= s <= b + 1e-6: return round(s + d, 3)
    return round(s + shift[-1][2], 3)


WF = [{"w": w["w"], "start": remap(w["start"]), "end": remap(min(w["end"], next((b for a, b, d in shift if a <= w["start"] <= b), w["end"])))} for w in W]
json.dump({"words": WF, "events": events, "total": round(len(y) / SR, 3)}, open("timeline_audio.json", "w"),
          ensure_ascii=False, indent=1)
print("total", round(len(y) / SR, 2), "s;", [(e["after"], e["at"]) for e in events])
