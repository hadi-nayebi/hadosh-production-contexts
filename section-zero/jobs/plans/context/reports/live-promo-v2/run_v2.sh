#!/bin/bash
# rebuild candidate v2 from live bytes: copy live, build_v2.py, music_fill --write, validator
set -e
cd "$(dirname "$0")"
rm -rf cand2; cp -al ../live-promo/live cand2 2>/dev/null || true
find cand2 -type f \( -name '*.json' -o -name '*.js' -o -name '*.md' -o -name '*.py' \) -exec sh -c 'cp --remove-destination "$1" "$1.tmp" && mv "$1.tmp" "$1"' _ {} \;
python3 build_v2.py cand2 > build.out
R=cand2/system/scenes/section-zero-b001-035.final.json
python3 cand2/tools/music_fill.py $R --write > music_write.out
python3 cand2/tools/music_fill.py $R --check | tail -1
python3 cand2/tools/validate_scene.py $R --no-smooth > val_v2.txt 2>&1 || true
grep SUMMARY val_v2.txt
