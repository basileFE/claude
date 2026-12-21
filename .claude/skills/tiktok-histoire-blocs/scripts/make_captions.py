#!/usr/bin/env python3
"""Génère des sous-titres ASS « mot à mot » au style de la charte.

Entrée : JSON = liste de segments
  [{"speaker": "narrateur"|"autre", "words": [{"w": "Dans", "start": 0.00, "end": 0.21}, ...]}, ...]
  (timings mot à mot issus de la TTS ElevenLabs « with timestamps » ou d'une transcription).
Optionnel, overlays : {"segments": [...], "overlays": [{"type": "song_tag"|"chapter"|"impact",
  "text": "...", "start": s, "end": s}, ...]}

Sortie : fichier .ass 1080x1920 à brûler avec ffmpeg :
  ffmpeg -i video.mp4 -vf "ass=captions.ass:fontsdir=FONTS_DIR" ...

Groupage : 1 à 3 mots par carton, on coupe sur la ponctuation et dès que le carton dépasse
MAX_CHARS caractères ; un carton reste affiché jusqu'au début du suivant (max +0,6 s de silence).
"""
import json, sys

MAX_WORDS, MAX_CHARS, HOLD = 3, 14, 0.6

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: VO,Poppins ExtraBold,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: Autre,Poppins ExtraBold,82,&H0048E0FC,&H0048E0FC,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,7,3,5,60,60,0,1
Style: SongTag,Poppins Black,64,&H0048E0FC,&H0048E0FC,&H00142030,&H00000000,0,0,0,0,100,100,0,-3,1,6,0,8,40,40,120,1
Style: Chapter,Poppins ExtraBold,46,&H0048E0FC,&H0048E0FC,&H00201818,&H00201818,0,0,0,0,100,100,1,0,3,10,0,7,48,40,70,1
Style: Impact,Poppins Black,150,&H001A7AFF,&H001A7AFF,&H00000000,&H64000000,0,0,0,0,100,100,0,-6,1,10,4,8,40,40,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def ts(t):
    t = max(0.0, t)
    h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"

def chunk(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        text = " ".join(x["w"] for x in cur)
        if len(cur) >= MAX_WORDS or len(text) >= MAX_CHARS or w["w"][-1] in ".,!?:;…":
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

POP = r"{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}"  # pop-in 3 images
Y = 1920 * 0.61

def main(src, dst):
    data = json.load(open(src, encoding="utf-8"))
    segs = data["segments"] if isinstance(data, dict) else data
    overlays = data.get("overlays", []) if isinstance(data, dict) else []
    cards = []
    for seg in segs:
        style = "VO" if seg.get("speaker", "narrateur") == "narrateur" else "Autre"
        for c in chunk(seg["words"]):
            cards.append([c[0]["start"], c[-1]["end"], style, " ".join(x["w"] for x in c)])
    cards.sort()
    for i, c in enumerate(cards):
        nxt = cards[i + 1][0] if i + 1 < len(cards) else c[1] + HOLD
        c[1] = min(nxt, c[1] + HOLD)
    lines = [HEADER]
    for s, e, style, text in cards:
        lines.append(f"Dialogue: 2,{ts(s)},{ts(e)},{style},,0,0,0,,{{\\pos(540,{Y:.0f})}}{POP}{text}\n")
    for o in overlays:
        style = {"song_tag": "SongTag", "chapter": "Chapter", "impact": "Impact"}[o["type"]]
        text = o["text"]
        if style == "SongTag":
            text = r"{\t(0,250,\fscx106\fscy106)\t(250,500,\fscx100\fscy100)}♪ " + text + " ♪"
        if style == "Impact":
            text = r"{\fscx140\fscy140\t(0,120,\fscx100\fscy100)}" + text
            if o.get("color"):
                text = "{\\c&H%s&}" % o["color"] + text
        lines.append(f"Dialogue: 1,{ts(o['start'])},{ts(o['end'])},{style},,0,0,0,,{text}\n")
    open(dst, "w", encoding="utf-8").write("".join(lines))
    print(f"{len(cards)} cartons, {len(overlays)} overlays -> {dst}")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
