#!/bin/sh
# Render Fluffy: frames (pycairo, 4 processes) + synthesised score -> MP4.  sh build.sh [width] [fps] [out.mp4]
set -e
W=${1:-1080}; FPS=${2:-30}; OUT=${3:-fluffy.mp4}; TMP=${TMPDIR:-/tmp}/fluffy_frames_$W
rm -rf "$TMP"; python3 film.py frames "$TMP" "$W" "$FPS"
python3 score.py "$TMP/score.wav"
ffmpeg -v error -y -framerate "$FPS" -i "$TMP/%05d.png" -i "$TMP/score.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -t 16 -movflags +faststart "$OUT"
echo "-> $OUT"
