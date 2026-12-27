#!/bin/bash
# Wait until the Unit 5 as-is frame count grows past $1 (render actually back), then report.
# Frame count, not process matching: the waiting flock's cmdline contains the blender path.
cd /home/hatch/workspace/projects/section-zero-blender
for i in $(seq 1 80); do n=$(ls work/u5-asis/frames | wc -l); [ "$n" -gt "${1:-374}" ] && break; sleep 15; done
date +%T; ls work/u5-asis/frames | wc -l
