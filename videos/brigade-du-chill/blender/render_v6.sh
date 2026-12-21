#!/bin/bash
# Rend tous les plans v6 (3 en parallèle) dans renders_v6/<plan>/f_####.png
cd "$(dirname "$0")"
shots="$@"
[ -z "$shots" ] && shots=$(python3 -c "import json;print(' '.join(e[0] for e in json.load(open('../v6/timeline.json'))['edit']))")
mkdir -p renders_v6
echo $shots | tr ' ' '\n' | xargs -P 2 -I{} sh -c '[ -f renders_v6/{}/.done ] && exit 0; mkdir -p renders_v6/{}; t=$(date +%s); LP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots_v6.py -- {} renders_v6/{}/ > renders_v6/{}.log 2>&1; touch renders_v6/{}/.done; echo "{} $(ls renders_v6/{} | wc -l) img $(( $(date +%s)-t ))s" >> renders_v6/progress.log'
echo ALL DONE >> renders_v6/progress.log
