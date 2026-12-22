"""Timeline v7 : narration en une prise (audio_v7/narr.wav, silences resserrés), découpée aux pauses.
Entrée : (id, type, fichier, src_in, src_out, gap_avant[, tempo]).
vo = voix ElevenLabs (tempo propre à chaque entrée : début plus lent) ; sfx = sons de la fille / effet, vitesse 1.
Les bruitages ponctuels (whistle, ding, thud, fx) sont posés par CUES et n'occupent pas de temps.
"""
import json
T_OPEN, T_MAIN = 1.06, 1.16           # début plus posé, puis rythme normal
A5 = "../audio_v5/"; A7 = "../audio_v7/"; X = "../extraits/"
NARR = A7 + "narr.wav"
SEG = json.load(open(A7 + "narr_segments_r.json"))
A8 = "../audio_v8/"; NARR8 = A8 + "narr8.wav"; T8 = 1.05
SEG8 = json.load(open(A8 + "segments.json")); CUT8 = json.load(open(A8 + "cuts.json"))
for _k in range(10, 35): SEG[_k - 1] = SEG8[f"N{_k:02d}"]
R = (X + "refrain_chill_chill_just_vibin_B_naturel.wav", 0.0, 1.62)
FX = X + "effet_transition_4.wav"

def S(i, gap=0.15, tempo=None):
    s = SEG[i - 1]
    return (f"N{i:02d}", "vo", NARR, round(s[0]["start"] - 0.03, 3), round(s[-1]["end"] + 0.07, 3), gap,
            tempo or (T_OPEN if i <= 10 else T_MAIN))

SEQ = [
 S(1, 0.0), S(2, 0.4), S(3, 0.4), S(4, 0.4),
 S(5, 0.45), S(6, 0.2),
 ("G", "sfx", X + "facile_a_grasp_large.wav", 0.0, 3.52, 0.1),
 S(7, 0.25),
 ("R1", "sfx", *R, 0.05),                       # la Brigade danse autour du stressé
 S(8, 0.2), S(9, 0.2),
 ("R2", "sfx", *R, 0.05),                       # haut-parleurs du camp
]
# --- à partir du Camp Zen : une seule prise (audio_v8), d'affilée, coupée uniquement dans ses respirations
ORDER = ["N10", "N11", "N12", "N13", "N14", "N15", "N16", "N17", "N18", "N19", "LE1", "N20", "K1", "N21", "N22",
         "LE2", "N23", "K2", "N24", "N25", "N26", "N27", "N28", "N29", "N30", "N31", "J1", "N32", "N33", "N34"]
INS = {"LE1": ("vo", A5 + "lea.mp3", 0.14, 1.76, 1.0), "K1": ("vo", A7 + "kevin7.mp3", 0.18, 3.15, 1.0),
       "LE2": ("vo", A5 + "lea.mp3", 2.44, 3.62, 1.0), "K2": ("vo", A7 + "kevin7.mp3", 4.62, 6.1, 1.0)}
NIDS = [i for i in ORDER if i not in INS]
def cut(a, b): return CUT8[a + "|" + b]
for n, i in enumerate(ORDER):
    if i in INS:
        typ, f, a, b, tp = INS[i]; SEQ.append((i, typ, f, a, b, 0.05, tp)); continue
    k = NIDS.index(i)
    a = SEG8[i][0]["start"] - 0.08 if k == 0 else cut(NIDS[k - 1], i)
    b = cut(i, NIDS[k + 1]) if k + 1 < len(NIDS) else SEG8[i][-1]["end"] + 0.1
    prev = ORDER[n - 1] if n else None
    gap = 0.1 if k == 0 else (0.05 if prev in INS else 0.0)
    SEQ.append((i, "vo", NARR8, round(a, 3), round(b, 3), gap, T8))
SEQ += [("R3", "sfx", *R, 0.15), ("END", "pad", None, 0, 0.6, 0.0, 1.0)]

t = 0.0; out = []; pos = {}
for row in SEQ:
    i, typ, f, a, b, gap = row[:6]
    tempo = row[6] if len(row) > 6 else 1.0
    t += gap
    d = (b - a) / tempo
    out.append(dict(id=i, type=typ, file=f, src_in=a, src_out=b, at=round(t, 3), dur=round(d, 3), tempo=tempo))
    pos[i] = out[-1]
    t += d
TOTAL = round(t, 3)

def W(seg, k, which="start"):
    e = pos[f"N{seg:02d}"]; w = SEG[seg - 1][k]
    return round(e["at"] + (w[which] - e["src_in"]) / e["tempo"], 3)
def P(i): return pos[i]["at"]
def E(i): return pos[i]["at"] + pos[i]["dur"]

CUES = [
 ("thud", P("N19") - 0.2),              # Jour J
 ("ding", W(22, 3)),                    # barrières
]
for k, tt in CUES:
    out.append(dict(id=k, type=k, at=round(tt, 3), dur=0.0))

CUTS = [
 ("v01_ville", 0.0), ("v02_bloc", P("N02")), ("v03_bloc_pouce", W(2, 5)), ("v04_four", P("N03")),
 ("v05_chamallow", W(3, 4)), ("v06_cockpit", P("N04")), ("v07_hamac", W(4, 4)),
 ("v08_cafe", P("N05")), ("w_regle", P("N06")), ("w_brigade_danse", P("N07")),
 ("w_camp_arrivee", P("N08")), ("v13_camp_yoga", P("N09")), ("v12_camp_hp", W(9, 5)),
 ("v14_camp_barbu", P("N10")),
 ("v15_julien", P("N11")), ("w_demande", P("N12")), ("v17_av1", W(12, 19, "end") - 0.3),
 ("w_lit", P("N13") + 0.6), ("v20_av2", W(14, 7, "end") - 0.3),
 ("v21_gros_plan", P("N15") + 0.75), ("v22_tableau", P("N16")), ("w_meditation", P("N17")),
 ("w_calendrier", P("N18")),
 ("v27_jourj", P("N19")), ("v28_kevin", P("N20")), ("v29_kevin_gp", P("K1")),
 ("v31_velo", P("N21")), ("v32_passage", P("N22")), ("w_barrieres", W(22, 3) - 0.1),
 ("v33_train", W(22, 7)), ("w_julien_rouge", P("LE2")), ("w_kevin_relax", P("K2")),
 ("w_julien_calme", P("N24")), ("v38_barrieres", P("N25")),
 ("v39_bebe", P("N26")), ("w_cri", P("N28")), ("v41_porte", P("N31")),
 ("v42_pmf", P("J1")), ("w_durite", P("N32")), ("w_av3", P("N33")),
 ("w_campzen_fin", W(33, 8)),
]
EDIT = [(k, round(a, 3), round(CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL, 3)) for i, (k, a) in enumerate(CUTS)]
START = {k: a for k, a, b in EDIT}
def rel(shot, t): return round(t - START[shot], 3)
MARKS = {
 "w_regle": dict(face=rel("w_regle", W(6, 1)), av1=rel("w_regle", W(6, 4)),
                 c1=rel("w_regle", P("G") + 0.6), c2=rel("w_regle", P("G") + 1.1), c3=rel("w_regle", P("G") + 1.6),
                 zen=rel("w_regle", P("G") + 2.3)),
 "w_demande": dict(genou=rel("w_demande", W(12, 6)), glisse=rel("w_demande", W(12, 11)),
                   rebond=rel("w_demande", W(12, 12)), egout=rel("w_demande", W(12, 17))),
 "w_lit": dict(vis=rel("w_lit", W(13, 14)), debout=rel("w_lit", W(13, 17)), pose=rel("w_lit", P("N14")),
               crac=rel("w_lit", W(14, 5))),
 "w_calendrier": dict(stress=rel("w_calendrier", W(18, 7))),
 "w_brigade_danse": dict(intervient=rel("w_brigade_danse", W(7, 3))),
 "w_julien_calme": dict(respire=rel("w_julien_calme", W(24, 1)), calme=rel("w_julien_calme", W(24, 5))),
 "w_cri": dict(pleure=rel("w_cri", W(28, 6)), rouge=rel("w_cri", W(29, 3)), tomate=rel("w_cri", W(30, 2))),
}

if __name__ == "__main__":
    for k, a, b in EDIT: assert b - a > 0.3, (k, a, b)
    json.dump(dict(total=TOTAL, events=out, edit=EDIT, marks=MARKS), open("timeline.json", "w"), indent=1,
              ensure_ascii=False)
    print("total", TOTAL)
