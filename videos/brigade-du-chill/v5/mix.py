"""Mixe l'audio v5 selon timeline.json -> mix.wav (+ stems pour le kit de montage)."""
import json, subprocess, numpy as np, wave, os
SR = 48000
from timeline import TEMPO
tl = json.load(open("timeline.json"))

def dec(f, a, b, tempo=1.0):
    af = f"atrim={a}:{b},asetpts=N/SR/TB"
    if tempo != 1.0: af += f",atempo={tempo}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    n = int(0.01 * SR); r = np.linspace(0, 1, n)
    if len(x) > 2 * n: x[:n] *= r; x[-n:] *= r[::-1]
    return x

def level(x):
    fr = x[:len(x) // 480 * 480].reshape(-1, 480)
    e = np.sqrt((fr ** 2).mean(1)); e = e[e > 0]
    act = np.sort(e)[len(e) // 2:]
    return 20 * np.log10(act.mean() + 1e-9)

def thud():
    t = np.arange(int(0.5 * SR)) / SR
    f = 70 * np.exp(-t * 6) + 38
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    s += np.random.default_rng(1).normal(0, 1, len(t)) * np.exp(-t * 60) * 0.25
    return (s / np.abs(s).max() * 0.9).astype(np.float32)

total = max(e["at"] + e["dur"] for e in tl) + 0.3
stems = {k: np.zeros(int(total * SR), np.float32) for k in ("voix", "fille", "sfx")}
TARGET = {"vo": -17.0, "sfx": -16.0}
for e in tl:
    if e["type"] == "pad": continue
    if e["type"] == "thud":
        x = thud() * 0.9; st = "sfx"
    else:
        x = dec(e["file"], e["src_in"], e["src_out"], TEMPO if e["type"] == "vo" else 1.0)
        x *= 10 ** ((TARGET[e["type"]] - level(x)) / 20)
        st = "voix" if e["type"] == "vo" else "fille"
    i = int(e["at"] * SR)
    stems[st][i:i + len(x)] += x[:len(stems[st]) - i]
os.makedirs("stems", exist_ok=True)
def w(path, x):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x * 32767).astype("<i2").tobytes())
for k, v in stems.items(): w(f"stems/{k}.wav", v)
mix = stems["voix"] + stems["fille"] + stems["sfx"]
w("stems/_mix_raw.wav", mix * 0.7)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "stems/_mix_raw.wav", "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", "48000", "mix.wav"], check=True)
print("mix.wav", round(total, 2), "s")
