#!/bin/bash
# render every missing segment 0..25, P at a time, retrying crashed ones
for pass in 1 2 3; do
  miss=$(for i in $(seq 0 25); do [ -f /home/claude/work/final/s$(printf %02d $i).mp4 ] || echo $i; done)
  [ -z "$miss" ] && break
  rm -f /home/claude/work/final/*.part.mp4
  echo "pass $pass: $miss"
  echo "$miss" | xargs -P ${P:-3} -I{} /home/claude/q3d/seg.sh {}
done
