#!/bin/bash
# Waits for the Unit 5 as-is run (40-min render cap) to exit, then restarts the render detached (skips existing frames).
cd /home/hatch/workspace/projects/section-zero-blender
for i in $(seq 1 240); do kill -0 12773 2>/dev/null || break; sleep 15; done
echo "run exited $(date +%T) frames=$(ls work/u5-asis/frames|wc -l)"; tail -2 work/u5-asis/run.log
find work/u5-asis/frames -size 0 -delete
setsid nohup bash -c 'flock -w 3600 render-slot/blender.lock timeout 7200 /home/hatch/workspace/tools/blender-4.3.2/blender -b work/u5-asis/asis.blend -t 2 -P work/asis-loop/render_asis.py -- work/u5-asis/frames 1 3380 > work/u5-asis/render2.log 2>&1' >/dev/null 2>&1 &
echo "render restarted $(date +%T)"
