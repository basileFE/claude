"""Timeline v5 : séquence d'événements audio -> temps globaux.
Chaque entrée : (id, type, fichier, src_in, src_out, gap_avant)
type : vo (voix ElevenLabs, accélérée TEMPO), sfx (extraits de la fille, vitesse 1), thud.
"""
import json, sys
TEMPO = 1.2
A = "../audio_v5/"; X = "../extraits/"
R = (X + "refrain_chill_chill_just_vibin_B_naturel.wav", 0.0, 1.62)
RA = R
SEQ = [
 ("A1", "vo", A+"nA.mp3", 0.06, 2.75, 0.0),
 ("A2", "vo", A+"nA.mp3", 3.00, 5.05, 0.10),
 ("R1", "sfx", *R, 0.05),
 ("A3", "vo", A+"nA.mp3", 5.27, 7.46, 0.15),
 ("R2", "sfx", *RA, 0.05),
 ("A4", "vo", A+"nA.mp3", 7.50, 9.79, 0.15),
 ("R3", "sfx", *R, 0.05),
 ("A5", "vo", A+"nA.mp3", 9.88, 11.16, 0.15),
 ("R4", "sfx", *RA, 0.30),
 ("A6", "vo", A+"nA.mp3", 11.19, 16.22, 0.10),
 ("G", "sfx", X+"facile_a_grasp_large.wav", 0.0, 3.52, 0.05),
 ("R5", "sfx", *R, 0.05),
 ("T1", "thud", None, 0, 0.5, 0.0),
 ("A7", "vo", A+"nA.mp3", 16.70, 20.84, 0.15),
 ("R6", "sfx", *R, 0.10),
 ("T2", "thud", None, 0, 0.5, 0.0),
 ("B1", "vo", A+"nB.mp3", 0.07, 4.30, 0.10),
 ("B2", "vo", A+"nB.mp3", 4.60, 7.08, 0.10),
 ("R7", "sfx", *RA, 0.35),
 ("B3", "vo", A+"nB.mp3", 7.40, 12.05, 0.10),
 ("B4", "vo", A+"nB.mp3", 12.42, 14.60, 0.10),
 ("R8", "sfx", *R, 0.30),
 ("B5", "vo", A+"nB.mp3", 14.95, 17.80, 0.10),
 ("T3", "thud", None, 0, 0.5, 0.0),
 ("C1", "vo", A+"nC.mp3", 1.48, 3.26, 0.10),
 ("L", "sfx", X+"literally.wav", 0.0, 0.91, 0.05),
 ("C2", "vo", A+"nC.mp3", 4.20, 7.10, 0.10),
 ("R9", "sfx", *RA, 0.10),
 ("C3", "vo", A+"nC.mp3", 7.72, 9.90, 0.15),
 ("C4", "vo", A+"nC.mp3", 10.28, 13.95, 0.10),
 ("T4", "thud", None, 0, 0.5, 0.0),
 ("LE1", "vo", A+"lea.mp3", 0.14, 1.76, 0.10),
 ("R10", "sfx", *R, 0.10),
 ("D1", "vo", A+"nD.mp3", 1.36, 2.20, 0.05),
 ("K1", "vo", A+"kevin.mp3", 0.14, 2.30, 0.15),
 ("CH", "sfx", X+"chill_seul_2_long.wav", 0.0, 0.41, 0.0),
 ("D2", "vo", A+"nD.mp3", 4.38, 7.48, 0.15),
 ("R11", "sfx", *RA, 0.05),
 ("D3", "vo", A+"nD.mp3", 8.02, 9.96, 0.10),
 ("LE2", "vo", A+"lea.mp3", 2.44, 3.62, 0.10),
 ("K2", "vo", A+"kevin.mp3", 3.40, 5.25, 0.10),
 ("R12", "sfx", *R, 0.0),
 ("LE3", "vo", A+"lea.mp3", 3.66, 5.25, 0.10),
 ("D5", "vo", A+"nD.mp3", 12.52, 14.82, 0.10),
 ("R13", "sfx", *RA, 0.05),
 ("D6", "vo", A+"nD.mp3", 15.40, 17.95, 0.10),
 ("D7", "vo", A+"nD.mp3", 19.94, 20.62, 0.15),
 ("D8", "vo", A+"nD.mp3", 21.24, 23.92, 0.15),
 ("R14", "sfx", *R, 0.10),
 ("J1", "vo", A+"julien_pmf.mp3", 1.10, 3.32, 0.05),
 ("T5", "thud", None, 0, 0.5, 0.05),
 ("R15", "sfx", *RA, 0.30),
 ("END", "pad", None, 0, 1.1, 0.0),
]
t = 0.0; out = []
for i, typ, f, a, b, gap in SEQ:
    t += gap
    d = (b - a) / TEMPO if typ == "vo" else (b - a)
    if typ == "thud":
        out.append(dict(id=i, type=typ, at=round(t, 3), dur=0.5)); continue  # le thud ne prend pas de temps
    out.append(dict(id=i, type=typ, file=f, src_in=a, src_out=b, at=round(t, 3), dur=round(d, 3)))
    t += d
json.dump(out, open("timeline.json", "w"), indent=1)
rs = [e["at"] for e in out if e["id"].startswith("R")]
gaps = [round(b - a, 2) for a, b in zip(rs, rs[1:])]
print("total", round(t, 2), "refrains", len(rs), "max gap", max(gaps)); print(gaps)

