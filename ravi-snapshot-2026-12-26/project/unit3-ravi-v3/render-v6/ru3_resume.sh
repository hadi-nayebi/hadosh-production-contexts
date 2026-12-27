#!/bin/bash
# RU3-resume: finish backdrop poses, render film windows, concat to picture-1251-4084.mp4.
# One bounded flock wait per window; segments kept; existing verified segments skipped.
set -uo pipefail
R=/home/hatch/workspace/projects/section-zero-blender
OUT=$R/unit3-ravi-v3/render-v6
CACHE=$OUT/direction_fgdnk7yk/direction_n1lmuivt
PROJ=$R/unit3-ravi-v3/work/project
export PATH=$HOME/workspace/tools/blender-4.3.2:$PATH
unset GRID_EDGE_FADE
LOG=$OUT/ru3-resume.log
exec >>"$LOG" 2>&1
echo "=== RU3-resume start $(date '+%F %T %Z') ==="

run_window() {  # name, then command... ; runs under one bounded flock
  local name=$1; shift
  local q t rc
  q=$(date +%s); echo "WINDOW $name QUEUE_START $(date '+%T')"
  flock -w 3600 "$R/render-slot/blender.lock" bash -c '
    echo "SLOT_ACQUIRED $(date "+%T")"
    "$@"
  ' _ "$@"
  rc=$?
  t=$(date +%s)
  echo "WINDOW $name rc=$rc total_s=$((t-q)) (queue+work; see SLOT_ACQUIRED above)"
  return $rc
}

# 1. backdrop poses cam1381-1385 (skip any already present)
missing=""
for f in 1381 1382 1383 1384 1385; do
  [ -f "$CACHE/u3/cam$f.png" ] || missing="${missing:+$missing,}$f"
done
if [ -n "$missing" ]; then
  run_window "backdrop-$missing" env CACHE="$CACHE" UNIT=3 VIEWS="$missing" \
    PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 \
    blender --factory-startup -b -Y -t 2 "$PROJ/unit-01/Atelier.blend" \
    --python-exit-code 1 -P "$PROJ/backdrop.py" || exit 1
else
  echo "WINDOW backdrop already complete"
fi
for f in 1381 1382 1383 1384 1385; do
  [ -f "$CACHE/u3/cam$f.png" ] || { echo "MISSING cam$f.png"; exit 1; }
done
echo "BACKDROPS complete: $(ls "$CACHE/u3" | wc -l) poses"

# 2. film windows
for w in "1251 1392" "1393 2100" "2101 2800" "2801 3500" "3501 4084"; do
  set -- $w; lo=$1; hi=$2
  seg=$OUT/seg-$lo-$hi.mp4
  want=$((hi-lo+1))
  if [ -f "$seg" ]; then
    got=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$seg" 2>/dev/null)
    if [ "$got" = "$want" ]; then echo "WINDOW film-$lo-$hi already done ($got frames)"; continue; fi
    echo "WINDOW film-$lo-$hi existing segment has $got frames, want $want; re-rendering to seg-$lo-$hi-r2.mp4"
    seg=$OUT/seg-$lo-$hi-r2.mp4
    [ -f "$seg" ] && { echo "REFUSE overwrite $seg"; exit 1; }
  fi
  run_window "film-$lo-$hi" env LO=$lo HI=$hi CACHE="$CACHE" OUT="$seg" \
    PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 \
    blender --factory-startup -b -Y -t 2 "$PROJ/opening/Picture-03-Ravi-v6.blend" \
    --python-exit-code 1 -P "$PROJ/opening/film.py" || exit 1
  got=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$seg")
  echo "SEGMENT $seg frames=$got want=$want"
  [ "$got" = "$want" ] || { echo "SEGMENT FRAME COUNT WRONG"; exit 1; }
done

# 3. concat segments (stream copy) into picture-1251-4084.mp4
clip=$OUT/picture-1251-4084.mp4
if [ -f "$clip" ]; then
  echo "CLIP already exists, not overwriting: $clip"
else
  list=$OUT/concat-list.txt
  : > "$list"
  for w in "1251 1392" "1393 2100" "2101 2800" "2801 3500" "3501 4084"; do
    set -- $w
    seg=$OUT/seg-$1-$2.mp4
    [ -f "$OUT/seg-$1-$2-r2.mp4" ] && seg=$OUT/seg-$1-$2-r2.mp4
    echo "file '$seg'" >> "$list"
  done
  ffmpeg -nostdin -v error -f concat -safe 0 -i "$list" -c copy -movflags +faststart "$clip" || exit 1
  echo "CLIP built $clip"
fi
got=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 "$clip")
echo "CLIP probe $got (want 2834 frames 1280x720 30/1)"
echo "=== RU3-resume render done $(date '+%F %T %Z') ==="
