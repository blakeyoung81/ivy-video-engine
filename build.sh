#!/bin/bash
# Full build: timeline -> audio -> parallel video render -> mux.  Usage: bash build.sh [workers]
set -e
cd "$(dirname "$0")"
PY=.venv/bin/python; N=${1:-6}
$PY render.py --timeline
$PY music.py
TOTAL=$($PY -c "import json;print(json.load(open('out/timeline.json'))['total'])")
mkdir -p out/parts; rm -f out/parts/*.mp4 out/parts/list.txt
for i in $(seq 0 $((N-1))); do
  A=$($PY -c "print(round($TOTAL*$i/$N*60)/60)"); B=$($PY -c "print(round($TOTAL*($i+1)/$N*60)/60)")
  $PY render.py --range $A $B --out out/parts/p$i.mp4 > out/parts/p$i.log 2>&1 &
  echo "file 'p$i.mp4'" >> out/parts/list.txt
done
wait
grep -l "Traceback" out/parts/*.log && { echo "RENDER ERROR"; exit 1; } || true
ffmpeg -y -loglevel error -f concat -safe 0 -i out/parts/list.txt -i out/audio.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart "out/Stevenson-Step1-Pass-Plan-Review.mp4"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "out/Stevenson-Step1-Pass-Plan-Review.mp4"
