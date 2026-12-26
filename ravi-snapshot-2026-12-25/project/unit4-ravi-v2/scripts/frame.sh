#!/bin/bash
# usage: frame.sh SCENE.blend FRAME OUTPNG (one frame via render.py, under the shared Blender slot)
OUTP=$(realpath -m "$3")
cd ~/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project
export PATH=~/workspace/tools/blender-4.3.2:$PATH
T=$(mktemp -u /home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/scratch-speed/u4f_XXXX).mp4
flock -w 60 /home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock timeout 900 python3 render.py 4 $T --start $2 --end $2 --scene $1 > /home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/scratch-speed/u4frame.log 2>&1 || { tail -20 /home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/scratch-speed/u4frame.log; exit 1; }
ffmpeg -v error -y -i $T -frames:v 1 "$OUTP" && rm -f $T
