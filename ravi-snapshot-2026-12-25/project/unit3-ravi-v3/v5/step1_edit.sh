#!/bin/bash
# Step 1: dump v3 values (read-only) + edit v4 -> v5, one lock hold. Exit 75 if slot busy.
set -e
U=~/workspace/projects/section-zero-blender/unit3-ravi-v3; P=$U/work/project/opening; B=~/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -w 60 9 || { echo "SLOT BUSY $(date +%T)"; exit 75; }
echo "LOCK $(date +%T)"
$B --factory-startup -b -Y -t 1 $P/Picture-03-Ravi-v3.blend --python-exit-code 1 -P $U/v5/dump_v3.py -- $U/v5/v3-pulse-keys.json > $U/v5/dump.log 2>&1
$B --factory-startup -b -Y -t 1 $P/Picture-03-Ravi-v4.blend --python-exit-code 1 -P $U/v5/edit_v5.py -- $U/v5/v3-pulse-keys.json $P/Picture-03-Ravi-v5.blend $U/v5/edit_v5.log.json > $U/v5/edit.log 2>&1
grep -E 'IDENT|SAVED|W4b' $U/v5/edit.log
echo "DONE $(date +%T)"
