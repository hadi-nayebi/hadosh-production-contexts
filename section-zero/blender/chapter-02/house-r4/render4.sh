#!/bin/bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PAINT_THREADS=2
mkdir -p rev/windows delivery
export out=rev/windows
render_span(){
 first=$1
 last=$2
 if [ ! -s "$out/$first.json" ]; then
  blender -b -t 1 --factory-startup --disable-autoexec rev/Chapter-2.blend --python-exit-code 1 -P r3/project.py -- --range "$first" "$last" --film "$out/$first.mp4" --receipt "$out/$first.json" >"$out/$first.log" 2>&1 || { tail -10 "$out/$first.log"; exit 1; }
 fi
}
build_track(){
 while [[ $# -gt 0 ]]; do render_span "$1" "$2";shift 2;done
}
build_track 5501 5900 4261 4670 &
one=$!
build_track 5901 6320 4671 5070 &
two=$!
build_track 6321 6720 5071 5500 &
three=$!
build_track 6721 7110 7507 7806 &
four=$!
build_track 7111 7506 7807 8106 &
five=$!
for pid in "$one" "$two" "$three" "$four" "$five";do wait "$pid";done
python join4.py
