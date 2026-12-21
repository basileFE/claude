# Pipeline de production

```
script validé ──► VO (TTS, timings mot à mot) ──► découpage plan par plan calé sur la VO
      │                                                     │
      └──► liste des assets (persos, décors, overlays)      ▼
                                       rendu 3D des plans (1080×1920, 30 fps)
                                                            │
   sous-titres + overlays (ASS) ◄── make_captions.py        ▼
                    └──────────────► montage ffmpeg + mixage (VO, gimmick, SFX) ──► export
```

## 1. Voix off

- **Narrateur** = le héros : voix masculine/féminine française naturelle, ton complice et
  pince-sans-rire, débit soutenu (~155–160 mots/min), pauses courtes (0,2–0,4 s) entre phrases.
  Stabilité moyenne, un peu d'expressivité ; pas de voix « pub ».
- **Personnages secondaires** : une voix distincte par perso (rival = voix jeune et frimeuse,
  animateur = voix de DJ forte, recruteur = voix lasse…).
- Avec le connecteur **ElevenLabs** : `creative_list_voices` → choisir une voix FR,
  `creative_generate_speech` phrase par phrase (une génération par réplique = re-prise facile).
  Récupérer les timings mot à mot (transcription `creative_transcribe_audio` du rendu si la TTS ne
  les fournit pas). ⚠ Chaque génération consomme des crédits : ne pas relancer à l'aveugle.
- Écrire les nombres en lettres et ajouter des « … » pour forcer les silences
  (« presque… presque. »).

## 2. Audio

- **Gimmick musical** : boucle courte (8–15 s) d'une chanson **libre de droits ou créée pour
  la vidéo** (jamais un titre protégé). Elle entre en cut sec quand un perso craque, sort en cut sec.
- Sous la VO hors gimmick : quasi silence + ambiance légère (rue, foule) à −30 dB.
- **SFX** systématiques : whoosh sur les zooms punch, « ding » sur les overlays qui apparaissent,
  tampon (thud) sur PERDU/RECALÉ, tic-tac sur les chronos, explosion + acouphène, caisse
  enregistreuse/pluie de pièces sur la victoire, disque rayé sur les réactions.
- Ducking : la musique descend de −8 dB sous la VO.
- Master : −14 à −16 LUFS intégrés, crête −1 dBTP (`loudnorm=I=-15:TP=-1`).

## 3. Visuels 3D — options

| Option | Comment | + | − |
|---|---|---|---|
| **A. Blender scripté ici** (`apt-get install blender`, rendu Eevee/Workbench headless) | Bibliothèque Python de personnages-blocs paramétrables (couleurs, coiffure, accessoires, textures de visage) + décors modulaires (rue, place, salon) ; animations par keyframes (marche, danse, effort, joie) | Entièrement automatisable, cohérent d'une vidéo à l'autre | Rendu CPU lent (~1–3 s/image en 1080p Eevee), animation simple |
| **B. Three.js + Playwright** | Même bibliothèque en JS, capture image par image dans Chromium headless | Rapide à itérer, rendu toon propre | Ombres/lumières moins belles que Blender |
| **C. Outil de l'utilisateur** (Blender, Roblox Studio, Unity…) | Claude fournit script, découpage, VO, sous-titres, overlays, montage ; l'utilisateur fournit les plans rendus | Meilleure qualité d'animation | Travail manuel côté utilisateur |
| **D. Générateur vidéo IA** | Prompts par plan avec la charte | Rapide | Cohérence des persos difficile |

Par défaut proposer **A** et demander à l'utilisateur.

## 4. Montage / export (ffmpeg)

1. Concaténer les plans (`concat` demuxer) selon le découpage calé sur les timings VO.
2. Push-in : `zoompan` ou `scale+crop` animé par plan ; secousse : `crop` avec offset `sin(t*60)*8`.
3. Overlays graphiques non textuels (chrono, calendrier, tampons, jauges) : PNG/rendus séparés
   superposés avec `overlay=enable='between(t,a,b)'`, ou générés en ASS (dessins `\p1`).
4. Brûler sous-titres + tags : `ass=captions.ass:fontsdir=assets/fonts`.
5. Mixage : `amix` VO + gimmick (avec `sidechaincompress` pour le ducking) + SFX.
6. Export TikTok :
   `-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart`,
   1080×1920.

## 5. Outils de ce skill

- `scripts/make_captions.py` : JSON de timings → `.ass` (VO blanc, autres persos jaune, tag chanson,
  tag de chapitre, mots d'impact). Exemple d'entrée dans la docstring.
- `assets/fonts/` : Poppins ExtraBold et Black (licence OFL).
- `templates/script.md` : gabarit de découpage à remplir pour chaque histoire.
