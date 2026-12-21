#!/bin/bash
# Rend une image fixe (milieu de plan) pour chaque plan v5 listé (ou tous)
cd "$(dirname "$0")"
shots="$@"
[ -z "$shots" ] && shots=$(python3 -c "import re;print(' '.join(re.findall(r'\(\"(v\d\d_\w+)\", \d', open('shots_v5.py').read())))")
echo $shots | tr ' ' '\n' | xargs -P 4 -I{} sh -c 'f=$(python3 -c "
import re;s=open(\"shots_v5.py\").read();m=re.search(r\"\(\\\"{}\\\", ([\d.]+), ([\d.]+)\)\",s);print(int((float(m.group(2))-float(m.group(1)))*24*0.6)+1)");
xvfb-run -a -s "-screen 0 1280x1024x24" blender -b -P shots_v5.py -- {} stills_v5/ $f > stills_v5/{}.log 2>&1; echo {} $?; grep -m2 -i "error\|traceback" stills_v5/{}.log'
