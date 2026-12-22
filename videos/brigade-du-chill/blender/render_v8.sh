#!/bin/bash
# Rend tous les plans v7 (3 en parallèle) dans renders_v8/<plan>/f_####.png
cd "$(dirname "$0")"
shots="$@"
[ -z "$shots" ] && shots=$(python3 -c "import json;print(' '.join(e[0] for e in json.load(open('../v8/timeline.json'))['edit']))")
mkdir -p renders_v8
echo $shots | tr ' ' '\n' | xargs -P 2 -I{} sh -c '[ -f renders_v8/{}/.done ] && exit 0; mkdir -p renders_v8/{}; t=$(date +%s); LP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots_v8.py -- {} renders_v8/{}/ > renders_v8/{}.log 2>&1; touch renders_v8/{}/.done; echo "{} $(ls renders_v8/{} | wc -l) img $(( $(date +%s)-t ))s" >> renders_v8/progress.log'
echo ALL DONE >> renders_v8/progress.log
