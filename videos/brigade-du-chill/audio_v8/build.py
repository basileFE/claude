"""Découpe la prise v8 (N10..N34 + J1) en segments, recale les débuts de mots sur la voix."""
import json, numpy as np, subprocess
old = json.load(open('../audio_v7/narr_segments_r.json'))
ws = json.load(open('words.json'))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'narr8.wav', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(float) / 32768
env = np.sqrt(np.convolve(x ** 2, np.ones(160) / 160, 'same')[::160])
thr = 0.12 * np.percentile(env, 90)
# recalage : pause >= 0.1 s juste après le début annoncé d'un mot
for i, w in enumerate(ws[1:], 1):
    s0 = int(w['start'] * 100); q = env[s0:min(int(w['end'] * 100), s0 + 80)] < thr
    best = None; j = 0
    while j < len(q):
        if q[j]:
            e = j
            while e < len(q) and q[e]: e += 1
            if e - j >= 10 and e < len(q): best = (j, e)
            j = e
        else: j += 1
    if best:
        ws[i - 1]['end'] = min(ws[i - 1]['end'], (s0 + best[0]) / 100); w['start'] = (s0 + best[1]) / 100
# segments : mêmes textes que v7 (N10..N34), plus J1 = « Pas. Ma. Fille. »
plan = [(f"N{k:02d}", [o['w'] for o in old[k - 1]]) for k in range(10, 32)] + [("J1", ["Pas.", "Ma.", "Fille."])] + \
       [(f"N{k:02d}", [o['w'] for o in old[k - 1]]) for k in range(32, 35)]
segs = {}; p = 0
for sid, words in plan:
    got = ws[p:p + len(words)]
    assert [g['w'] for g in got] == words, (sid, [g['w'] for g in got], words)
    segs[sid] = got; p += len(words)
assert p == len(ws)
json.dump(segs, open('segments.json', 'w'), ensure_ascii=False, indent=0)
# point de coupe entre deux segments : le milieu du silence (énergie minimale) entre fin et début
ids = [s for s, _ in plan]
cuts = {}
for a, b in zip(ids, ids[1:]):
    t0, t1 = segs[a][-1]['end'] - 0.15, segs[b][0]['start']
    i0, i1 = int(t0 * 100), int(t1 * 100)
    k = i0 + int(np.argmin(env[i0:i1])) if i1 > i0 else i1
    cuts[a + "|" + b] = round(k / 100, 3)
json.dump(cuts, open('cuts.json', 'w'), indent=0)
print(cuts)
