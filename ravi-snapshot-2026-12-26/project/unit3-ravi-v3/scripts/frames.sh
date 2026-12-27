#!/bin/bash
# frames.sh <scene-blend-rel> <tag> f1 f2 ... -> unit3-ravi-v3/work/frames/<tag>-<f>.png (one frame each, -t 2)
set -e; S=$1; T=$2; shift 2
P=~/workspace/projects/section-zero-blender/unit3-ravi-v3/work; mkdir -p $P/frames $P/frames/mp4
cd $P/project; export PATH=~/workspace/tools/blender-4.3.2:$PATH
for f in "$@"; do
  o=$P/frames/mp4/$T-$f-$RANDOM.mp4
  python3 render.py 3 $o --start $f --end $f --scene $S > $P/frames/mp4/$T-$f.log 2>&1 || { echo "FAIL $f"; tail -5 $P/frames/mp4/$T-$f.log; continue; }
  ffmpeg -v error -y -i $o -frames:v 1 $P/frames/$T-$f.png && echo "OK $T-$f"
done
