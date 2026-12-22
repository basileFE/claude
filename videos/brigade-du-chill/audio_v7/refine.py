"""Recale le début des mots sur la voix réelle : si une pause (>= MINP s) se trouve
juste après le début annoncé d'un mot, le mot commence en fait après cette pause."""
import json, numpy as np, subprocess
MINP = 0.10
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narr.wav', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float) / 32768
env = np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, 'same')[::160])  # 10 ms
segs = json.load(open('narr_segments_c.json'))
log = []
for k, ws in enumerate(segs):
    a, b = int(ws[0]['start'] * 100), int(ws[-1]['end'] * 100) + 30
    thr = 0.12 * np.percentile(env[a:b], 90)
    for i, w in enumerate(ws):
        if i == 0: continue
        s0 = int(w['start'] * 100); lim = min(int(w['end'] * 100), s0 + 80)
        q = env[s0:lim] < thr
        # plus longue pause qui commence dans la fenêtre
        best = None; j = 0
        while j < len(q):
            if q[j]:
                e = j
                while e < len(q) and q[e]: e += 1
                if (e - j) >= MINP * 100 and e < len(q): best = (j, e)
                j = e
            else: j += 1
        if best:
            ns = (s0 + best[1]) / 100
            log.append(f"N{k+1:02d} {w['w']:14s} {w['start']:.2f} -> {ns:.2f}")
            ws[i - 1]['end'] = min(ws[i - 1]['end'], (s0 + best[0]) / 100)
            w['start'] = ns
json.dump(segs, open('narr_segments_r.json', 'w'), ensure_ascii=False, indent=0)
print('\n'.join(log))
