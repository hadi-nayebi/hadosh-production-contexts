#!/bin/bash
# Unit 2 GEN two-pass render (Hadi 05:16): pass A odd frames, pass B even frames, same folder.
cd /home/hatch/workspace/projects/section-zero-blender/unit2-build
B=/home/hatch/workspace/tools/blender-4.3.2/blender
exec 9>/home/hatch/workspace/projects/section-zero-blender/render-slot/blender.lock
flock -n 9 || { echo "SLOT BUSY"; exit 3; }
echo "PASS A START $(date '+%F %T %Z')"
$B -b Picture-02-GEN.blend -t 2 -P render/render_settings.py -s 1 -e 2748 -j 2 -a; rcA=$?
echo "PASS A END rc=$rcA $(date '+%F %T %Z')"
[ $rcA -eq 0 ] || exit $rcA
echo "PASS B START $(date '+%F %T %Z')"
$B -b Picture-02-GEN.blend -t 2 -P render/render_settings.py -s 2 -e 2748 -j 2 -a; rcB=$?
echo "PASS B END rc=$rcB $(date '+%F %T %Z')"
exit $rcB
