#!/bin/bash
# U5-APPLY v2: partial load (no baked grids/dashes), constraint/parent method. One Blender, no loops.
cd /home/hatch/workspace/projects/section-zero-blender
av=$(free -m | awk '/Mem:/{print $7}')
echo "$(date +%T) avail ${av} MB inside lock"
if [ "$av" -lt 1800 ]; then echo "MEMGATE FAIL avail $av < 1800"; exit 3; fi
timeout 1200 ~/workspace/tools/blender-4.3.2/blender -b --factory-startup -t 2 --python-exit-code 1 --python unit5-ravi-v2/fix-v8/apply_u5_v2.py 2>&1 | grep -v "^Read\|^Info"
echo "EXIT ${PIPESTATUS[0]}"
