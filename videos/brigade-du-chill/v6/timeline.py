"""Timeline v6 : narration en UNE prise (audio_v6/narr_raw.mp3), découpée aux pauses.
Entrée : (id, type, fichier, src_in, src_out, gap_avant). type vo = accéléré TEMPO ; sfx = vitesse 1.
Les sons « whistle » / « ding » / « thud » sont posés à un temps relatif à un mot (cf. CUES), sans prendre de place.
"""
import json
TEMPO = 1.18
A5 = "../audio_v5/"; A6 = "../audio_v6/"; X = "../extraits/"
NARR = A6 + "narr.wav"
SEG = json.load(open(A6 + "narr_segments_c.json"))
R = (X + "refrain_chill_chill_just_vibin_B_naturel.wav", 0.0, 1.62)

def S(i, gap=0.12):
    s = SEG[i - 1]
    return (f"N{i:02d}", "vo", NARR, round(s[0]["start"] - 0.03, 3), round(s[-1]["end"] + 0.07, 3), gap)

SEQ = [
 S(1, 0.0), S(2, 0.25), S(3), S(4),
 ("R1", "sfx", *R, 0.12),                       # l'hymne de la ville
 S(5, 0.15), S(6, 0.2),
 ("G", "sfx", X + "facile_a_grasp_large.wav", 0.0, 3.52, 0.08),
 S(7, 0.15),
 ("R2", "sfx", *R, 0.05),                       # « cette chanson, en boucle » -> haut-parleurs du camp
 S(8, 0.3), S(9, 0.2), S(10, 0.85), S(11, 0.6), S(12, 0.2),
 ("L", "sfx", X + "literally.wav", 0.0, 0.91, 0.05),
 S(13, 0.15), S(14, 0.12), S(15, 0.25),
 ("LE1", "vo", A5 + "lea.mp3", 0.14, 1.76, 0.12),
 S(16, 0.2),
 ("K1", "vo", A5 + "kevin.mp3", 0.14, 2.30, 0.12),
 ("CH", "sfx", X + "chill_seul_2_long.wav", 0.0, 0.41, 0.0),
 S(17, 0.25), S(18, 0.12),
 ("LE2", "vo", A5 + "lea.mp3", 2.44, 3.62, 0.12),
 ("LE3", "vo", A5 + "lea.mp3", 3.66, 5.25, 0.35),
 S(19, 0.12), S(20, 0.12), S(21, 0.25), S(22, 0.15),
 ("J1", "vo", A5 + "julien_pmf.mp3", 1.10, 3.32, 0.12),
 S(23, 0.15), S(24, 0.12),
 ("R3", "sfx", *R, 0.05),
 S(25, 0.15),
 ("END", "pad", None, 0, 0.9, 0.0),
]

t = 0.0; out = []; pos = {}
for i, typ, f, a, b, gap in SEQ:
    t += gap
    d = (b - a) / TEMPO if typ == "vo" else (b - a)
    out.append(dict(id=i, type=typ, file=f, src_in=a, src_out=b, at=round(t, 3), dur=round(d, 3)))
    pos[i] = out[-1]
    t += d
TOTAL = round(t, 3)

def at_word(seg, word_idx, which="start"):
    """temps global d'un mot de la narration"""
    e = pos[f"N{seg:02d}"]; w = SEG[seg - 1][word_idx]
    return round(e["at"] + (w[which] - e["src_in"]) / TEMPO, 3)

def at_of(i, off=0.0):
    return round(pos[i]["at"] + off, 3)

# Sons posés (n'occupent pas de temps) : sifflet de cocotte quand un visage vire au rouge, dings du passage à niveau…
CUES = [
 ("whistle", at_word(5, 3)),          # « stresses… »
 ("whistle", at_word(9, 19)),          # la bague tombe dans l'égout  (« l'égout »)
 ("whistle", at_word(10, 20)),         # « crac »
 ("whistle", at_word(13, 0) + 0.6),    # cauchemar mois 1
 ("thud", at_word(15, 0) - 0.15),      # Jour J
 ("ding", at_word(18, 4)),             # les barrières se baissent
 ("whistle", at_of("LE2", 0.2)),       # Julien rouge (« JULIEEEN »)
 ("whistle", at_word(19, 5)),          # Kévin vire au rouge
 ("whistle", at_word(22, 5)),          # bébé tout rouge
 ("whistle", at_of("J1", 0.3)),        # Julien « Pas. Ma. Fille. »
 ("thud", at_word(23, 0) - 0.1),       # troisième avertissement
]
for k, tt in CUES:
    out.append(dict(id=k, type=k, at=round(tt, 3), dur=0.0))

W = at_word
def P(i): return pos[i]["at"]
CUTS = [
 ("v01_ville", 0.0), ("v02_bloc", P("N02")), ("v03_bloc_pouce", W(2, 5)), ("v04_four", P("N03")),
 ("v05_chamallow", W(3, 4)), ("v06_cockpit", P("N04")), ("v07_hamac", W(4, 4)), ("w_hymne", P("R1")),
 ("v08_cafe", P("N05")), ("v09_brigade", W(5, 12)), ("w_regle", P("N06")), ("v10_panneau", P("G")),
 ("v13_camp_yoga", P("N07")), ("v12_camp_hp", W(7, 8)), ("v14_camp_barbu", P("R2") + 0.5),
 ("v15_julien", P("N08")), ("w_demande", P("N09")), ("v17_av1", W(9, 19, "end") + 0.25),
 ("v18_vis", P("N10")), ("v19_lit", W(10, 20) - 0.45), ("v20_av2", W(10, 24, "end") - 0.1),
 ("v21_gros_plan", P("N11") + 0.3), ("v22_tableau", P("N12")), ("w_calendrier", W(12, 5)),
 ("v23_cauchemar", P("N13")), ("v25_hamac_salon", P("N14")), ("v26_pointe", W(14, 7)),
 ("v27_jourj", P("N15")), ("v28_kevin", P("N16")), ("v29_kevin_gp", P("K1")), ("v30_voiture", P("N17")),
 ("v31_velo", W(17, 3)), ("v32_passage", P("N18")), ("w_barrieres", W(18, 3)), ("v33_train", W(18, 7)),
 ("w_julien_rouge", P("LE2")), ("v35_lea", P("LE3")), ("v36_kevin_rouge", P("N19")),
 ("v37_kevin_transat", W(19, 8)), ("v38_barrieres", P("N20")), ("v39_bebe", P("N21")),
 ("v40_cri", P("N22")), ("v41_porte", W(22, 6)), ("v42_pmf", P("J1")), ("w_av3", P("N23")),
 ("v43_campzen_fin", P("N24")),
]
EDIT = [(k, round(a, 3), round(CUTS[i + 1][1] if i + 1 < len(CUTS) else TOTAL, 3)) for i, (k, a) in enumerate(CUTS)]
# repères (temps relatifs au début du plan) utiles aux plans animés
def rel(shot, t): return round(t - dict((k, a) for k, a, b in EDIT)[shot], 3)
MARKS = {
 "w_regle": dict(face=rel("w_regle", W(6, 2)), av1=rel("w_regle", W(6, 5)), c1=rel("w_regle", W(6, 7)),
                 c2=rel("w_regle", W(6, 8)), c3=rel("w_regle", W(6, 8)) + 0.35, zen=rel("w_regle", W(6, 9))),
 "w_demande": dict(genou=rel("w_demande", W(9, 6)), glisse=rel("w_demande", W(9, 11)),
                   rebond=rel("w_demande", W(9, 12)), egout=rel("w_demande", W(9, 17))),
 "w_calendrier": dict(stress=rel("w_calendrier", W(12, 7))),
}

if __name__ == "__main__":
    for k, a, b in EDIT: assert b - a > 0.3, (k, a, b)
    json.dump(dict(total=TOTAL, events=out, edit=EDIT, marks=MARKS), open("timeline.json", "w"), indent=1, ensure_ascii=False)
    print("total", TOTAL)
    for e in out:
        print(f'{e["id"]:8s} {e["at"]:7.2f} {e["dur"]:5.2f}')
