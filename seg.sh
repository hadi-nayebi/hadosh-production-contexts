#!/bin/bash
# render film segments [i] of SEG seconds into /home/claude/work/final/sNN.mp4, two at a time; skip finished ones
cd /home/claude/q3d; SEG=6; DUR=154.42; OUT=/home/claude/work/final; mkdir -p $OUT
for i in "$@"; do
  s=$(python3 -c "print(round($i*$SEG,4))"); e=$(python3 -c "print(round(min(($i+1)*$SEG,$DUR),4))")
  f=$OUT/s$(printf %02d $i).mp4; [ -f $f ] && continue
  node render.mjs film.json video $f $s $e > $OUT/s$(printf %02d $i).log 2>&1 &
done; wait; ls $OUT/*.mp4 2>/dev/null | wc -l
