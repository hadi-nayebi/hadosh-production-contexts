#!/bin/bash
cd /home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/u5-grid
for i in $(seq 1 480); do grep -q "^RC=" g3.times && break; sleep 15; done
if grep -q "^RC=0" g3.times; then bash post_audit.sh > post.times 2>&1; else echo "SKIPPED: g3 not rc0 or 2 h max wait" > post.times; fi
