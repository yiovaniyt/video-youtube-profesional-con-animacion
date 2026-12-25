#!/bin/bash
# usage: build.sh <projdir> <outname>
set -e
cd "$1"
(cd segs && ls seg*.mp4 | sort | sed "s/^/file '/; s/$/'/" > list.txt)
ffmpeg -y -loglevel error -i audio/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 -c:a aac -b:a 192k audio/mix.m4a
ffmpeg -y -loglevel error -f concat -safe 0 -i segs/list.txt -i audio/mix.m4a -map 0:v -map 1:a \
  -c:v libx264 -preset medium -b:v 12M -maxrate 16M -bufsize 24M -pix_fmt yuv420p -c:a copy -shortest -movflags +faststart "$2"
ls -la "$2"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$2"
