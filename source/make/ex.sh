#!/bin/bash
# ex.sh 輸出 誰 'ex1' 'ex2' ...
o=$1;w=$2;shift 2;U=();for e in "$@";do U+=("build/cast.html?who=$w&nx=1&fov=${FOV:-17}&yaw=${YAW:-.25}&ex=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$e")");done
python3 /home/claude/game/tools/snap.py $o ${WH:-420 460} "${U[@]}"
