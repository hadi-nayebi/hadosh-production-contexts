#!/bin/bash
# Isolation renders for check_grid.py: no grid, one line family at a time, grid only. Before = v3 copy + real opening/fast.
set -e
B=~/workspace/tools/blender-4.3.2/blender; P=/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep-u4; C=/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/render-v2/seg/direction_55t36ap5/direction_6psdgvpr
r(){ env FASTDIR=$1 CACHE=$C OUTDIR=$P/iso/$3 FRAMES=176,491 DROP="$4" KEEP="${5:-}" $B -b $P/$2 -t 2 --python-exit-code 1 -P $P/proof_frames.py > $P/iso-$3.log 2>&1; echo $3 ok; }
r $P/fastpkg scratch-v4-fade.blend nogrid 'B037 \| Parallel to |Principal measure'
for v in before:/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening:scratch-v3-copy.blend after:$P/fastpkg:scratch-v4-fade.blend; do IFS=: read n fd bl <<< "$v"
 r $fd $bl $n-hist 'B037 \| Parallel to size|Principal measure'
 r $fd $bl $n-size 'B037 \| Parallel to history|Principal measure'
 r $fd $bl $n-prin 'B037 \| Parallel to '
 r $fd $bl $n-gridonly '' 'B037 \| Parallel to |Principal measure'
done
