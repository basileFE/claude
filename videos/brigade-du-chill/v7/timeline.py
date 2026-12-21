"""Timeline v7 : narration en une prise (audio_v7/narr.wav, silences resserrés), découpée aux pauses.
Entrée : (id, type, fichier, src_in, src_out, gap_avant[, tempo]).
vo = voix ElevenLabs (tempo propre à chaque entrée : début plus lent) ; sfx = sons de la fille / effet, vitesse 1.
Les bruitages ponctuels (whistle, ding, thud, fx) sont posés par CUES et n'occupent pas de temps.
"""
import json
T_OPEN, T_MAIN = 1.06, 1.16           # début plus posé, puis rythme normal
A5 = "../audio_v5/"; A7 = "../audio_v7/"; X = "../extraits/"
NARR = A7 + "narr.wav"
SEG = json.load(open(A7 + "narr_segments_c.json"))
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
 S(10, 0.1),
 S(11, 0.4), S(12, 0.2),
 S(13, 1.1),                                    # pause après l'avertissement 1
 S(14, 0.2),
 S(15, 1.0),                                    # pause après l'avertissement 2
 S(16, 0.3),
 ("L", "sfx", X + "literally.wav", 0.0, 0.91, 0.05),
 S(17, 0.25), S(18, 0.3),
 S(19, 0.45),
 ("LE1", "vo", A5 + "lea.mp3", 0.14, 1.76, 0.25, T_MAIN),
 S(20, 0.35),
 ("K1", "vo", A7 + "kevin7.mp3", 0.18, 3.15, 0.25, 1.0),
 S(21, 0.3), S(22, 0.3),
 ("LE2", "vo", A5 + "lea.mp3", 2.44, 3.62, 0.3, T_MAIN),
 S(23, 0.2),
 ("K2", "vo", A7 + "kevin7.mp3", 4.62, 6.1, 0.3, 1.0),
 S(24, 0.3), S(25, 0.35),
 S(26, 0.45), S(27, 0.4),
 S(28, 0.8),                                    # pause marquée
 S(29, 0.55), S(30, 0.5),
 S(31, 0.7),                                    # pause marquée
 ("J1", "vo", A5 + "julien_pmf.mp3", 1.10, 3.32, 0.35, T_MAIN),
 S(32, 0.25),
 S(33, 0.9),                                    # pause après l'avertissement 3
 ("R3", "sfx", *R, 0.1),
 S(34, 0.3),
 ("END", "pad", None, 0, 1.0, 0.0, 1.0),
]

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
 ("whistle", W(5, 5)),                  # « stresser… »
 ("whistle", W(12, 19)),                # l'égout
 ("fx", W(12, 19, "end") + 0.15),       # bruit strident : avertissement 1
 ("whistle", W(14, 5)),                 # crac
 ("fx", W(14, 7, "end") + 0.15),        # avertissement 2
 ("thud", P("N19") - 0.2),              # Jour J
 ("ding", W(22, 3)),                    # barrières
 ("whistle", W(23, 3)),                 # le rouge qui monte
 ("whistle", W(29, 3)),                 # bébé rouge
 ("whistle", W(30, 1)),                 # rouge tomate
 ("whistle", W(32, 1)),                 # pété une durite
 ("whistle", W(32, 4)),
 ("fx", W(32, 4, "end") + 0.1),         # avertissement 3
]
for k, tt in CUES:
    out.append(dict(id=k, type=k, at=round(tt, 3), dur=0.0))

CUTS = [
 ("v01_ville", 0.0), ("v02_bloc", P("N02")), ("v03_bloc_pouce", W(2, 5)), ("v04_four", P("N03")),
 ("v05_chamallow", W(3, 4)), ("v06_cockpit", P("N04")), ("v07_hamac", W(4, 4)),
 ("v08_cafe", P("N05")), ("w_regle", P("N06")), ("w_brigade_danse", P("N07")),
 ("w_camp_arrivee", P("N08")), ("v13_camp_yoga", P("N09")), ("v12_camp_hp", W(9, 5)),
 ("v14_camp_barbu", P("N10")),
 ("v15_julien", P("N11")), ("w_demande", P("N12")), ("v17_av1", W(12, 19, "end") + 0.2),
 ("w_lit", P("N13")), ("v20_av2", W(14, 7, "end") + 0.1),
 ("v21_gros_plan", P("N15")), ("v22_tableau", P("N16")), ("w_meditation", P("N17")),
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
 "w_cri": dict(pleure=rel("w_cri", W(28, 6)), rouge=rel("w_cri", W(29, 3)), tomate=rel("w_cri", W(30, 1))),
}

if __name__ == "__main__":
    for k, a, b in EDIT: assert b - a > 0.3, (k, a, b)
    json.dump(dict(total=TOTAL, events=out, edit=EDIT, marks=MARKS), open("timeline.json", "w"), indent=1,
              ensure_ascii=False)
    print("total", TOTAL)
