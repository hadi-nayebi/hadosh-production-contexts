#!/bin/bash
# U5-APPLY: one Blender apply session, memory-gated (no loops)
cd /home/hatch/workspace/projects/section-zero-blender
av=$(free -m | awk '/Mem:/{print $7}')
echo "$(date +%T) avail ${av} MB inside lock"
if [ "$av" -lt 5600 ]; then echo "MEMGATE FAIL avail $av < 5600"; exit 3; fi
timeout 2400 ~/workspace/tools/blender-4.3.2/blender -b unit5-ravi-v2/project/Direction-05-Ravi-v8.blend -t 2 --python unit5-ravi-v2/fix-v8/apply_u5.py
