#!/bin/bash
# usage: still_v6.sh "shot:frame shot:frame ..."
cd "$(dirname "$0")"
for sf in $1; do echo "$sf"; done | xargs -P 2 -I{} bash -c 's={}; LP_NUM_THREADS=2 xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots_v7.py -- ${s%%:*} stills_v7/ ${s##*:} > stills_v7/${s%%:*}_${s##*:}.log 2>&1; mv stills_v7/still_${s%%:*}.png stills_v7/${s%%:*}_${s##*:}.png 2>/dev/null; echo done $s'
