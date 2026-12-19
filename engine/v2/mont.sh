#!/bin/bash
# ./mont.sh t1 t2 ... -> previews + pv/m.png (tiled, 4 per row)
rm -f pv/*.png; python3 reel.py preview "$@" > /dev/null || exit 1
n=$#; cols=4; [ $n -lt 4 ] && cols=$n; rows=$(( (n + cols - 1) / cols ))
ffmpeg -y -loglevel error -pattern_type glob -i 'pv/0*.png' -vf "scale=360:-1,tile=${cols}x${rows}:padding=4" -frames:v 1 pv/m.png
