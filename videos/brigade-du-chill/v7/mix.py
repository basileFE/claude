"""Mixe l'audio v7 selon timeline.json -> mix.wav (+ stems pour le kit de montage).
Bruitages synthétisés ici : sifflet de cocotte (visage rouge + fumée), sonnerie du passage à niveau, bruit sourd."""
import json, subprocess, numpy as np, wave, os
SR = 48000
from timeline import FX
TL = json.load(open("timeline.json"))
tl, TOTAL = TL["events"], TL["total"]
rng = np.random.default_rng(3)

def dec(f, a, b, tempo=1.0):
    af = f"atrim={a}:{b},asetpts=N/SR/TB"
    if tempo != 1.0: af += f",atempo={tempo}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-af", af, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    n = int(0.008 * SR); r = np.linspace(0, 1, n)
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
    s += rng.normal(0, 1, len(t)) * np.exp(-t * 60) * 0.25
    return (s / np.abs(s).max() * 0.9).astype(np.float32)

def whistle(d=1.0):
    """Sifflet strident de cocotte-minute : note qui monte + vibrato + souffle de vapeur."""
    t = np.arange(int(d * SR)) / SR
    f = 2300 + 900 * (1 - np.exp(-t * 5)) + 40 * np.sin(2 * np.pi * 7 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.25 * np.sin(2 * ph)
    env = np.minimum(t / 0.12, 1) * np.minimum((d - t) / 0.18, 1)
    hiss = rng.normal(0, 1, len(t))
    hiss = np.convolve(hiss, np.ones(3) / 3, "same") - np.convolve(hiss, np.ones(40) / 40, "same")  # passe-haut
    s = tone * env * (0.7 + 0.3 * rng.random(len(t))) + hiss * env * 0.35
    return (s / np.abs(s).max() * 0.8).astype(np.float32)

def ding(n=6, period=0.42):
    """Sonnerie du passage à niveau."""
    out = np.zeros(int((n * period + 0.6) * SR), np.float32)
    t = np.arange(int(0.6 * SR)) / SR
    one = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1320, 1), (2650, 0.45), (3960, 0.2))) * np.exp(-t * 7)
    for k in range(n):
        i = int(k * period * SR); out[i:i + len(one)] += one[:len(out) - i]
    return out / np.abs(out).max() * 0.8

stems = {k: np.zeros(int((TOTAL + 0.5) * SR), np.float32) for k in ("voix", "fille", "sfx")}
TARGET = {"vo": -17.0, "sfx": -16.0}
GAIN = {"thud": 0.9, "whistle": 0.2, "ding": 0.22}
for e in tl:
    typ = e["type"]
    if typ == "pad": continue
    if typ == "fx":
        x = dec(FX, 0, 10); x *= 10 ** ((-17.0 - level(x)) / 20); st = "sfx"
    elif typ in GAIN:
        x = {"thud": thud, "whistle": whistle, "ding": ding}[typ]() * GAIN[typ]; st = "sfx"
    else:
        x = dec(e["file"], e["src_in"], e["src_out"], e["tempo"] if typ == "vo" else 1.0)
        x *= 10 ** ((TARGET[typ] - level(x)) / 20)
        st = "voix" if typ == "vo" else "fille"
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
print("mix.wav", TOTAL, "s")
