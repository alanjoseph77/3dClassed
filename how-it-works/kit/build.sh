#!/usr/bin/env bash
# Build the film. Needs: python3 with pycairo numpy pillow, kokoro-onnx (only for step 1), ffmpeg, the Inter font installed.
#   kit/build.sh <episode> [scale]      scale 1 = 1920x1080 master (default), 0.5 = 960x540 workprint
# Step 1 (narration) runs only if <episode>/build/timeline.json is missing:
#   python3 kit/tts.py <episode> <kokoro model.onnx> <voices.bin>
set -euo pipefail
KIT=$(cd "$(dirname "$0")" && pwd); EP=$(cd "$1" && pwd); shift; cd "$EP"
SCALE=${1:-1}; J=${J:-$(nproc)}
[ -f build/timeline.json ] || { echo "run tts.py first (see README)"; exit 1; }
ffmpeg -v error -y -i build/narration.wav -ar 48000 build/narration48.wav
python3 "$KIT/score.py" "$EP"
DUR=$(python3 -c "import json;print(json.load(open('build/timeline.json'))['duration'])")
N=$(python3 -c "print(round($DUR*30))"); STEP=$(( (N + J - 1) / J ))
rm -f build/seg_*.mp4 build/segs.txt
for ((k=0; k<J; k++)); do
  a=$((k*STEP)); b=$(( (k+1)*STEP )); [ $a -ge $N ] && break
  python3 "$KIT/render.py" "$EP" --scale "$SCALE" --frames $a:$b --out build/seg_$k.mp4 &
  echo "file 'seg_$k.mp4'" >> build/segs.txt
done
wait
ffmpeg -v error -y -f concat -safe 0 -i build/segs.txt -c copy build/picture.mp4
# loudness: two-pass loudnorm to -14 LUFS, true peak -1.5 dB
M=$(ffmpeg -hide_banner -i build/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
AF="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true"
OUT=$(basename "$EP").mp4; [ "$SCALE" = "1" ] || OUT=build/workprint.mp4
ffmpeg -v error -y -i build/picture.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v copy -af "$AF,alimiter=limit=0.79:level=false,aresample=48000,apad" -c:a aac -b:a 192k \
  -t "$DUR" -movflags +faststart "$OUT"
echo "wrote $OUT"
