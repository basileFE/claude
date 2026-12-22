---
name: tiktok-histoire-blocs
description: Écrire et produire des vidéos TikTok verticales (9:16, 1–2 min) de mini-histoires comiques racontées en voix off, en animation 3D « personnages en blocs » colorés, avec sous-titres mot à mot, chronos/compteurs à l'écran et une chanson-gimmick récurrente. Utiliser quand l'utilisateur envoie une histoire, un pitch ou un thème à transformer en vidéo TikTok « dans le même style », ou demande un script, un découpage, une voix off, des sous-titres ou le montage pour ce format.
---

# TikTok « histoire en blocs » — skill

Format analysé à partir d'une vidéo de référence (130 s, « Allô Doudou » : une ville où tout le monde
danse dès qu'une chanson passe, un comptable relève le défi « 30 s sans danser = 1 M€ »).
Le détail plan par plan est dans `references/analyse-reference.md`.

## L'ADN du format en 8 règles

1. **Un monde avec UNE règle absurde**, posée dans la toute première phrase
   (« Dans cette ville, quand X passe, tout le monde danse. »). Tout le reste en découle.
2. **Un défi impossible + un enjeu énorme + une preuve que tout le monde échoue**
   (panneau « 1 000 000 € », chrono qui s'arrête à 1,90 s avec tampon « PERDU »).
3. **Un héros banal à la 1re personne** (« Moi, c'est Bernard. Comptable. ») dont le défaut
   est exactement ce que le défi interdit.
4. **Règle de trois** pour chaque séquence comique (3 humiliations passées, chacune
   finie par une réplique sèche d'un personnage secondaire).
5. **Montage d'entraînement chiffré** (Jour 1 → 10 → 20 → 29, chrono à l'écran), puis
   un revers (« Mais personne n'a vu. »).
6. **Un rival cool et tricheur** (lunettes noires, trophée, animal) qui fait monter la pression
   à chaque palier du climax.
7. **Climax minuté** : un palier toutes les ~3–4 s, chrono rouge permanent, « presque… presque. »,
   un événement absurde qui sauve le héros, victoire **pile** à la limite (00:30.00 vert).
8. **Chute ironique + boucle** : réaction du rival (« C'est truqué ! »), puis aveu final qui
   retourne tout (« J'adore cette chanson. ») → le héros craque → retour sur l'image d'ouverture
   (toute la ville danse) → carton noir avec le titre en minuscules.

## Workflow quand l'utilisateur envoie une histoire

1. **Lire `references/ecriture-script.md`** et réécrire l'histoire dans la structure en 10 temps
   (durée cible 100–130 s, ~150–160 mots/min, phrases de 1 à 6 mots).
2. Livrer le **script découpé** avec le gabarit `templates/script.md` : chaque ligne = plan,
   texte VO, réplique (jaune) éventuelle, overlay, SFX/musique, durée.
   Faire valider le script avant de produire (c'est là que se joue 80 % de la qualité).
3. **Voix off** : voir `references/production.md` § Voix (ElevenLabs si connecté).
   Une voix narrateur (le héros) + une voix par personnage secondaire qui parle.
4. **Timings mot à mot** de la VO → génération des sous-titres ASS
   (`scripts/make_captions.py`, polices dans `assets/fonts/`).
5. **Visuels** : appliquer la charte `references/charte-visuelle.md`
   (pipeline 3D décrit dans `references/production.md`).
6. **Overlays + mixage + export** 1080×1920, 30 fps, H.264, AAC, −14 à −16 LUFS.
7. Contrôle : relire `Checklist` ci-dessous sur l'export.

## Checklist finale

- [ ] La règle du monde est dite **dans les 3 premières secondes**, avec l'image qui la prouve.
- [ ] Le hook visuel (plan large animé + tag musique) démarre à t=0, pas de logo/intro.
- [ ] Coupe toutes les **1,5–2,5 s** en moyenne ; jamais un plan fixe > 4 s sans mouvement caméra.
- [ ] Sous-titres : 1–3 mots, centrés à ~61 % de la hauteur, blanc contour noir ; répliques
      des autres personnages en **jaune**.
- [ ] Chaque séquence a son **tag de chapitre** en haut à gauche (L'ENTRETIEN, LE PERMIS…).
- [ ] Au moins un **compteur** visible (chrono, jour, volume) qui crée l'urgence.
- [ ] Musique-gimmick **uniquement** sur les moments où l'on danse (+ tag « ♪ TITRE ♪ ») ;
      la VO est sinon sur un fond quasi silencieux + SFX.
- [ ] La dernière image rejoint la première (boucle) puis carton noir titre en minuscules.
- [ ] Pas de filigrane ni de nom d'un autre créateur ; pas de logo TikTok intégré (TikTok l'ajoute).
- [ ] Zones sûres : rien d'important dans les 12 % du bas ni la colonne droite (icônes TikTok).
