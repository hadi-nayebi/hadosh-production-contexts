#!/bin/bash
# proofs.sh <scene.blend> <tag> f1 f2 ... : one-frame proofs via film.py over the cached backdrops (-t 1), PNG out.
set -e
U=~/workspace/projects/section-zero-blender/unit3-ravi-v3
S=$1; T=$2; shift 2
mkdir -p $U/v4/proofs
cd $U/work/project
for f in "$@"; do
  rm -f $U/work/resume-cache/u3/p-$T-$f.mp4
  CACHE=$U/work/resume-cache LO=$f HI=$f OUT=p-$T-$f.mp4 ~/workspace/tools/blender-4.3.2/blender --factory-startup -b -Y -t 1 $S --python-exit-code 1 -P opening/film.py > $U/v4/proofs/$T-$f.log 2>&1
  ffmpeg -nostdin -v error -y -i $U/work/resume-cache/u3/p-$T-$f.mp4 -frames:v 1 $U/v4/proofs/$T-$f.png
  rm -f $U/work/resume-cache/u3/p-$T-$f.mp4
  echo "OK $T-$f $(date +%T)"
done
