#!/bin/bash
# wait for both parts, concat, overlay the thumbnail on the first 0.5 s, mux the mix, encode once
while [ $(ps aux | grep "reel.py range" | grep -v grep | wc -l) -gt 0 ]; do sleep 15; done
printf "file 'part0.mp4'\nfile 'part1.mp4'\n" > parts.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i parts.txt -i mix_lim.wav -loop 1 -framerate 30 -t 0.5 -i Momin_Gaze_Thumbnail.png \
  -filter_complex "[2:v]format=rgba,fade=t=out:st=0.2:d=0.3:alpha=1,setpts=PTS-STARTPTS[th];[0:v][th]overlay=eof_action=pass,format=yuv420p[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 23 -maxrate 2M -bufsize 4M -c:a aac -b:a 192k -movflags +faststart -shortest Momin_Gaze_Urdu_Reel.mp4
ls -la Momin_Gaze_Urdu_Reel.mp4
