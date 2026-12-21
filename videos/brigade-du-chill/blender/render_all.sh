#!/bin/bash
# Rend tous les plans listés dans des dossiers renders/<plan>/
cd "$(dirname "$0")"
for sh in "$@"; do
  mkdir -p renders/$sh; t=$(date +%s)
  xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots.py -- $sh renders/$sh/ > renders/$sh.log 2>&1
  echo "$sh $(ls renders/$sh | wc -l) images $(( $(date +%s)-t ))s"
done
