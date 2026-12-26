#!/usr/bin/env bash
# Build the Units 1-6 watch-all film from versions.json. One encode, CRF 18, phone-friendly.
# Takes the render slot (it is an encode pipeline). Exits 75 if the slot is busy: rerun later, never loop.
set -euo pipefail
# Joined film Unit 1..N (Hadi Dec 23 22:49): bash assemble.sh --upto 4  (stream copy, no render slot)
if [ "${1:-}" = "--upto" ]; then exec python3 "$(cd "$(dirname "$0")" && pwd)/upto.py" "${2:?usage: assemble.sh --upto N}"; fi
HERE="$(cd "$(dirname "$0")" && pwd)"
LOCK=/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
cd "$HERE"
python3 verify.py --plan            # dry-run checks, chapters, out/plan.json, out/filter.txt
python3 - <<'PY' > out/inputs.txt
import json; p=json.load(open("out/plan.json"))
print("\n".join(p["inputs"])); 
PY
OUT=$(python3 -c 'import json;print(json.load(open("out/plan.json"))["output"])')
CRF=$(python3 -c 'import json;print(json.load(open("out/plan.json"))["crf"])')
ARGS=(); while IFS= read -r f; do ARGS+=(-i "$f"); done < out/inputs.txt
N=${#ARGS[@]}; N=$((N/2))
mkdir -p "$(dirname "$OUT")"
exec 9>"$LOCK"
if ! flock -w 60 9; then echo "render slot busy; rerun assemble.sh when it is free"; exit 75; fi
START=$(date +%s)
nice -n 5 ffmpeg -y -v error -stats "${ARGS[@]}" -f ffmetadata -i chapters.ffmeta \
  -/filter_complex out/filter.txt -map "[v]" -map "[a]" -map_chapters "$N" -map_metadata "$N" \
  -c:v libx264 -preset medium -crf "$CRF" -pix_fmt yuv420p -r 30 -threads 2 \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart "$OUT.part.mp4"
mv "$OUT.part.mp4" "$OUT"
echo "encode done in $(( $(date +%s) - START )) s -> $OUT"
flock -u 9
python3 verify.py --full
