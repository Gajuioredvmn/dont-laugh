#!/bin/bash
# phs.sh 輸出 寬 高 query...
o=$1;w=$2;h=$3;shift 3;n=0;rm -f /tmp/ph/y*.jpg
for q in "$@"; do n=$((n+1)); python3 /home/claude/game/tools/snap.py /tmp/ph/y$n.jpg $w $h "build/photo.html?shot=$q"; done
python3 -c "
from PIL import Image;import glob
f=[f'/tmp/ph/y{i+1}.jpg' for i in range($n)]; ims=[Image.open(x) for x in f]; k=min(1,2200/sum(i.width for i in ims)); ims=[i.resize((int(i.width*k),int(i.height*k))) for i in ims]; o=Image.new('RGB',(sum(i.width for i in ims),ims[0].height)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('$o',quality=90)"
