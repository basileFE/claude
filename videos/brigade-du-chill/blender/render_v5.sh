#!/bin/bash
# Rend tous les plans v5 (3 en parallèle) dans renders_v5/<plan>/f_####.png
cd "$(dirname "$0")"
shots="$@"
[ -z "$shots" ] && shots=$(python3 -c "import re;print(' '.join(re.findall(r'\(\"(v\d\d_\w+)\", \d', open('shots_v5.py').read())))")
mkdir -p renders_v5
echo $shots | tr ' ' '\n' | xargs -P 2 -I{} sh -c '[ -f renders_v5/{}/.done ] && exit 0; mkdir -p renders_v5/{}; t=$(date +%s); LP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots_v5.py -- {} renders_v5/{}/ > renders_v5/{}.log 2>&1; touch renders_v5/{}/.done; echo "{} $(ls renders_v5/{} | wc -l) img $(( $(date +%s)-t ))s" >> renders_v5/progress.log'
echo ALL DONE >> renders_v5/progress.log
