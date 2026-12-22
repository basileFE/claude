#!/usr/bin/env python3
"""Montage 9:16 : voix + visuels + script.md -> video_finale.mp4

Usage : ~/.cache/tiktok-asr/venv/bin/python outils/monter.py videos/noel-01 [--essai]
--essai : accepte une voix de moins de 62 s (brouillon, à ne pas publier).
"""
import argparse, bisect, difflib, json, os, re, subprocess, sys, tempfile, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

L, H, FPS, MIN_S, MAX_S = 1080, 1920, 30, 62, 80
MODELE = Path.home() / ".cache/tiktok-asr/sherpa-onnx-streaming-zipformer-fr-2023-04-14"
RETARD = 0.35  # le modèle date les mots environ 0,35 s trop tard
IMAGES, VIDEOS = {".jpg", ".jpeg", ".png", ".webp"}, {".mp4", ".mov", ".webm"}


def run(*cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True)
    if r.returncode:
        sys.exit(f"Échec : {cmd[0]}\n{r.stderr.decode(errors='replace')[-2000:]}")
    return r.stdout


def infos(f):
    return json.loads(run("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", f))


def lire_script(f):
    blocs = []
    for partie in re.split(r"^## ", f.read_text("utf-8"), flags=re.M)[1:]:
        voix = re.search(r"^Voix\s*:\s*(.+)$", partie, re.M)
        ecran = re.search(r"^Écran\s*:\s*(.+)$", partie, re.M)
        if voix:
            blocs.append({"voix": voix[1].strip(), "ecran": ecran[1].strip() if ecran else ""})
    if not blocs:
        sys.exit("Aucune ligne « Voix : » dans script.md")
    return blocs


def lettres(t):
    t = unicodedata.normalize("NFD", t.lower().replace("œ", "oe"))
    return "".join(c for c in t if c.isascii() and c.isalnum())


def transcrire(voix):
    """Liste de (lettre, temps) entendues dans la voix."""
    import numpy as np, sherpa_onnx
    pcm = run("ffmpeg", "-v", "error", "-i", voix, "-ac", 1, "-ar", 16000, "-f", "f32le", "-")
    m = lambda n: str(MODELE / f"{n}-epoch-29-avg-9-with-averaged-model{'' if n == 'decoder' else '.int8'}.onnx")
    asr = sherpa_onnx.OnlineRecognizer.from_transducer(
        tokens=str(MODELE / "tokens.txt"), encoder=m("encoder"), decoder=m("decoder"),
        joiner=m("joiner"), num_threads=min(4, os.cpu_count() or 1))
    flux = asr.create_stream()
    flux.accept_waveform(16000, np.frombuffer(pcm, dtype=np.float32))
    flux.accept_waveform(16000, np.zeros(16000, dtype=np.float32))
    flux.input_finished()
    while asr.is_ready(flux):
        asr.decode_stream(flux)
    r = asr.get_result_all(flux)
    return [(c, max(0.0, t - RETARD)) for tok, t in zip(r.tokens, r.timestamps) for c in lettres(tok)]


def caler(blocs, entendu, duree):
    """Donne un temps de début à chaque mot du script (texte du script, temps de la voix)."""
    mots, debut, ref = [], [], ""
    for i, b in enumerate(blocs):
        for m in b["voix"].split():
            l = lettres(m)
            if not l and mots:          # ponctuation isolée : collée au mot précédent
                mots[-1]["txt"] += "\u00a0" + m
                continue
            mots.append({"txt": m, "bloc": i})
            debut.append(len(ref))
            ref += l
    sm = difflib.SequenceMatcher(None, ref, "".join(c for c, _ in entendu), autojunk=False)
    pts = [(a + k, entendu[b + k][1]) for a, b, n in sm.get_matching_blocks() if n >= 3 for k in range(n)]
    taux = len(pts) / len(ref)
    if taux < 0.5:
        sys.exit(f"La voix ne correspond pas au script ({taux:.0%} reconnu). Vérifie voix.* et script.md.")
    xs = [p[0] for p in pts] + [len(ref)]
    ts = [p[1] for p in pts] + [duree]
    if xs[0] > 0:
        xs.insert(0, 0); ts.insert(0, 0.0)
    for m, x in zip(mots, debut):
        j = bisect.bisect_right(xs, x) - 1
        if xs[j] == x or j + 1 == len(xs):
            m["t"] = ts[j]
        else:
            m["t"] = ts[j] + (ts[j + 1] - ts[j]) * (x - xs[j]) / (xs[j + 1] - xs[j])
    return mots, taux


def sous_titres(mots, duree, par_ligne=24):
    """Cartons de 2 lignes maximum : une phrase n'en chevauche jamais une autre, longueurs équilibrées."""
    def lignes(ms):
        out = [""]
        for m in ms:
            if out[-1] and len(out[-1]) + 1 + len(m["txt"]) > par_ligne:
                out.append("")
            out[-1] = (out[-1] + " " + m["txt"]).strip()
        if len(out) == 2:       # équilibre les deux lignes
            t = [m["txt"] for m in ms]
            out = min(([" ".join(t[:k]), " ".join(t[k:])] for k in range(1, len(t))), key=lambda l: max(map(len, l)))
        return out

    def couper(ph):
        """Découpage optimal : le moins de cartons, puis les plus réguliers, de préférence après une virgule."""
        n = len(ph)
        best = [(0, 0, 0)] + [None] * n
        for j in range(1, n + 1):
            for i in range(j):
                li = lignes(ph[i:j])
                if len(li) > 2 and j - i > 1:
                    continue
                cout = (2 * par_ligne - sum(map(len, li))) ** 2
                if j < n:
                    if re.search(r"[,:;]$", ph[j - 1]["txt"]):
                        cout -= 300
                    elif len(lettres(ph[j - 1]["txt"])) <= 3 or ph[j]["txt"][0].isupper():
                        cout += 400     # évite de finir sur « de », « la » ou de couper un nom propre
                c = (best[i][0] + 1, best[i][1] + cout, i)
                if best[j] is None or c < best[j]:
                    best[j] = c
        res, j = [], n
        while j:
            res.insert(0, ph[best[j][2]:j]); j = best[j][2]
        return res

    phrases = [[]]
    for m in mots:
        p = phrases[-1]
        if p and (m["bloc"] != p[-1]["bloc"] or re.search(r"[.?!]$", p[-1]["txt"])
                  and not re.fullmatch(r"(\w\.)+", p[-1]["txt"])):
            phrases.append([])
        phrases[-1].append(m)
    cartons = [c for p in phrases for c in couper(p)]
    res = []
    for i, c in enumerate(cartons):
        fin = cartons[i + 1][0]["t"] if i + 1 < len(cartons) else duree
        res.append((c[0]["t"], min(fin, c[-1]["t"] + 1.6), "\\N".join(lignes(c))))
    return res


def ecrire_ass(f, blocs, bornes, cartons, filigrane=""):
    h = lambda s: f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
    propre = lambda t: t.replace("{", "(").replace("}", ")")
    # Écran : « | » = saut de ligne, « [rouge:18 M$] » et « [vert:477 M$] » = montants en couleur
    coul = {"rouge": "&H3539E5&", "vert": "&H47A043&"}
    ecran = lambda t: re.sub(r"\[(rouge|vert):([^\]]+)\]", lambda m: f"{{\\1c{coul[m[1]]}}}{m[2]}{{\\1c&HFFFFFF&}}",
                             propre(t)).replace("|", "\\N")
    s = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {L}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Voix,Inter,68,&H00FFFFFF,&H00000000,&H00000000,1,1,6,0,2,130,130,480
Style: Titre,Inter,88,&H00FFFFFF,&H00000000,&H00000000,1,1,7,0,8,110,110,270

[Events]
Format: Layer, Start, End, Style, Text
"""
    if filigrane:
        s += f"Dialogue: 2,{h(0)},{h(bornes[-1])},Voix,{{\\an8\\fs44\\pos({L // 2},150)}}{propre(filigrane)}\n"
    for i, b in enumerate(blocs):
        if b["ecran"]:
            a, z = bornes[i], bornes[i + 1]
            if 0 < i < len(blocs) - 1:
                z = min(z, a + 5)
            s += f"Dialogue: 1,{h(a)},{h(z)},Titre,{{\\fad(150,150)}}{ecran(b['ecran'])}\n"
    for a, z, t in cartons:
        s += f"Dialogue: 0,{h(a)},{h(z)},Voix,{propre(t)}\n"
    f.write_text(s, "utf-8")


def plan(src, images, sortie, rang):
    cadre = lambda k: f"scale={L*k}:{H*k}:force_original_aspect_ratio=increase,crop={L*k}:{H*k}"
    if src.suffix.lower() in IMAGES:
        p = f"on/{max(images - 1, 1)}"
        z = f"1+0.10*{p}" if rang % 2 == 0 else f"1.10-0.10*{p}"
        vf = f"{cadre(2)},zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={images}:s={L}x{H}:fps={FPS}"
        entree = ["-i", src]
    else:
        vf, entree = f"{cadre(1)},fps={FPS}", ["-stream_loop", "-1", "-i", src]
    run("ffmpeg", "-v", "error", "-y", *entree, "-an", "-vf", vf + ",setsar=1,format=yuv420p",
        "-frames:v", images, "-c:v", "libx264", "-preset", "ultrafast", "-crf", 14, "-threads", 2, sortie)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dossier", type=Path)
    ap.add_argument("--essai", action="store_true")
    ap.add_argument("--filigrane", default="", help="texte affiché en permanence (maquettes)")
    a = ap.parse_args()
    d = a.dossier
    blocs = lire_script(d / "script.md")

    voix = next((d / f"voix{e}" for e in (".m4a", ".wav", ".mp3", ".aac") if (d / f"voix{e}").exists()), None)
    if not voix:
        sys.exit(f"Il manque la voix : {d}/voix.m4a (ou .wav)")
    plans = []
    for i in range(1, len(blocs) + 1):
        fs = sorted(f for f in (d / "visuels").iterdir()
                    if re.fullmatch(rf"{i:02d}[a-z]?", f.stem) and f.suffix.lower() in IMAGES | VIDEOS)
        if not fs:
            sys.exit(f"Il manque le visuel {i:02d} dans {d}/visuels")
        plans.append(fs)

    duree = float(infos(voix)["format"]["duration"])
    print(f"Voix : {duree:.1f} s")
    if duree < MIN_S and not a.essai:
        sys.exit(f"Trop court : il faut au moins {MIN_S} s. Réenregistre plus posément ou allonge le script.")
    if duree > MAX_S:
        print(f"Attention : plus de {MAX_S} s.")

    mots, taux = caler(blocs, transcrire(voix), duree)
    print(f"Voix calée sur le script : {taux:.0%} reconnu")
    bornes = [0.0] + [max(0, next(m["t"] for m in mots if m["bloc"] == i) - 0.15)
                      for i in range(1, len(blocs))] + [duree]

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        ecrire_ass(tmp / "t.ass", blocs, bornes, sous_titres(mots, duree), a.filigrane)
        coupes = [(f, bornes[i] + (bornes[i + 1] - bornes[i]) * k / len(fs))
                  for i, fs in enumerate(plans) for k, f in enumerate(fs)]
        im = [round(t * FPS) for _, t in coupes] + [int(-(-duree * FPS // 1))]
        with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as ex:
            list(ex.map(lambda k: plan(coupes[k][0], im[k + 1] - im[k], tmp / f"{k:02d}.mp4", k), range(len(coupes))))
        (tmp / "l.txt").write_text("".join(f"file '{k:02d}.mp4'\n" for k in range(len(coupes))))

        entrees = ["-f", "concat", "-i", tmp / "l.txt", "-i", voix]
        son = "[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000"
        musique = d / "musique.mp3"
        if musique.exists():
            entrees += ["-stream_loop", "-1", "-i", musique]
            # musique ramenée au même niveau que la voix, puis baissée de 20 dB
            son += (f"[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,volume=-20dB,"
                    f"afade=t=out:st={duree - 1.5:.2f}:d=1.5[m];[v][m]amix=inputs=2:duration=first:normalize=0")
        final = d / "video_finale.mp4"
        run("ffmpeg", "-v", "error", "-y", *entrees, "-filter_complex",
            f"[0:v]ass={tmp / 't.ass'}[vo];{son}[ao]", "-map", "[vo]", "-map", "[ao]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", 19, "-pix_fmt", "yuv420p", "-r", FPS,
            "-c:a", "aac", "-b:a", "192k", "-t", f"{duree:.3f}", "-movflags", "+faststart", final)

    i = infos(final)
    v = next(s for s in i["streams"] if s["codec_type"] == "video")
    s = next((s for s in i["streams"] if s["codec_type"] == "audio"), None)
    t = float(i["format"]["duration"])
    tests = {f"Durée ≥ {MIN_S} s ({t:.1f} s)": t >= MIN_S,
             f"1080x1920 ({v['width']}x{v['height']})": (v["width"], v["height"]) == (L, H),
             "30 i/s, H.264": v["r_frame_rate"] == "30/1" and v["codec_name"] == "h264",
             "Son AAC": bool(s) and s["codec_name"] == "aac"}
    for n, ok in tests.items():
        print("[x]" if ok else "[ ]", n)
    print(final)
    if not all(tests.values()) and not a.essai:
        sys.exit(1)


if __name__ == "__main__":
    main()
