#!/usr/bin/env bash
# Full rebuild: voices (your recordings in vo/<lang>/ or placeholders) -> frames -> mp4s
set -euo pipefail
cd "$(dirname "$0")"
LANGS="${*:-en ar}"
python3 build_audio.py $LANGS
python3 render_all.py $LANGS
for l in $LANGS; do
  ffmpeg -y -loglevel error -framerate 24 -i _frames/$l/%05d.jpg -i mix_$l.wav \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest \
    -movflags +faststart lebanese_proverb_$l.mp4
  echo "wrote lebanese_proverb_$l.mp4"
done
