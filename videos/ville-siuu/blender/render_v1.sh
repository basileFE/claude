#!/bin/bash
# Rend tous les plans v1 (2-3 en parallèle), un dossier par plan, marqueur .done
cd "$(dirname "$0")"
mkdir -p renders_v1
LIST=$(python3 -c "
import re;s=open('shots_v1.py').read();print(' '.join(dict.fromkeys(re.findall(r'\(\"(s\d\d_[a-z_0-9]+)\",',s))))")
for s in $LIST; do echo $s; done | xargs -P ${P:-3} -I{} sh -c '
  [ -f renders_v1/{}.done ] && exit 0
  mkdir -p renders_v1/{}
  LP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots_v1.py -- {} renders_v1/{}/ > renders_v1/{}.log 2>&1 \
    && ! grep -q Traceback renders_v1/{}.log && touch renders_v1/{}.done && echo "$(date +%T) {} ok" >> renders_v1/progress.log \
    || echo "$(date +%T) {} ERREUR" >> renders_v1/progress.log'
