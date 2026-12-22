"""Raccourcit les silences internes de la narration (>0.14 s -> 0.14 s) et recale les mots."""
import subprocess, json, re, numpy as np, wave
SR = 48000; KEEP = 0.16
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", "narr_raw.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
x = np.frombuffer(raw, np.float32)
log = subprocess.run(["ffmpeg", "-hide_banner", "-i", "narr_raw.mp3", "-af", "silencedetect=n=-40dB:d=0.16", "-f", "null", "-"], capture_output=True, text=True).stderr
st = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", log)]
en = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", log)]
cuts = []  # (start, end) of removed audio
for a, b in zip(st, en):
    if b - a > KEEP:
        m = (a + b) / 2
        cuts.append((m - (b - a - KEEP) / 2, m + (b - a - KEEP) / 2))
keep = []; prev = 0.0
for a, b in cuts:
    keep.append((prev, a)); prev = b
keep.append((prev, len(x) / SR))
parts = []
fade = int(0.004 * SR)
for a, b in keep:
    p = x[int(a * SR):int(b * SR)].copy()
    if len(p) > 2 * fade:
        p[:fade] *= np.linspace(0, 1, fade); p[-fade:] *= np.linspace(1, 0, fade)
    parts.append(p)
y = np.concatenate(parts)
with wave.open("narr.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
def m(t):
    s = 0.0
    for a, b in cuts:
        if t >= b: s += b - a
        elif t > a: s += t - a
    return round(t - s, 3)
segs = json.load(open("narr_segments.json"))
for seg in segs:
    for w in seg: w["start"] = m(w["start"]); w["end"] = m(w["end"])
json.dump(segs, open("narr_segments_c.json", "w"), ensure_ascii=False, indent=0)
print("avant", round(len(x) / SR, 2), "après", round(len(y) / SR, 2), "coupes", len(cuts))
