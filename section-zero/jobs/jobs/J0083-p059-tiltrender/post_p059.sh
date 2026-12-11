#!/bin/bash
# J0083 (P059): after the render driver finishes, crop + rect + webp all finals, run the plan checks, append the result
# to HANDOFF-P060.md and close the JOBS/AGENT_LOG rows. Runs unattended (nohup), CPU nice 19.
cd ~/workspace/section-zero/polish/plans/jobs/J0083-p059-tiltrender
POL=~/workspace/section-zero/polish
until grep -q "PHASE boats DONE" work/holds.log; do sleep 30; done
S=$(TZ=America/New_York date +%T); nice -n 19 python3 crop_p059.py boats; E=$(TZ=America/New_York date +%T)
echo "| 12-11 $S–$E | IMG-C | J0083 P059 crop+rect+webp boat views 14-40 + shadows | – | ravi-sub P059 | plans/jobs/J0083-p059-tiltrender/out/boats/ |" >> $POL/TIMINGS.md
echo "- $(TZ=America/New_York date +%H:%M) boat views 14–40 (+ shadows) final, cropped: out/boats/, rects out/rects.json[boats]." >> HANDOFF-P060.md
until grep -q "PHASE tray DONE" work/holds.log; do sleep 30; done
S=$(TZ=America/New_York date +%T); nice -n 19 python3 crop_p059.py tray; E=$(TZ=America/New_York date +%T)
echo "| 12-11 $S–$E | IMG-C | J0083 P059 crop+rect+webp tray finals 00-40 | – | ravi-sub P059 | plans/jobs/J0083-p059-tiltrender/out/tray/ |" >> $POL/TIMINGS.md
C=$(nice -n 19 python3 check_p059.py | python3 -c "import json,sys;d=json.load(sys.stdin);print('; '.join(f\"{k}: n={v['n']} max step {v['max_step']} {v.get('verdict','')} multi-object {v['multi_object']}\" for k,v in d.items()))")
N=$(ls raw/tray-*.png 2>/dev/null | wc -l); NE=$(TZ=America/New_York date '+%Y-%m-%d %H:%M:%S')
echo "- $(TZ=America/New_York date +%H:%M) ALL FINALS DONE: tray 00–40 in out/tray/ (swap *-px → finals for E6). Checks: $C" >> HANDOFF-P060.md
echo "| $NE | ravi-sub P059 | end J0083 renders done (driver/post unattended); checks: $C |" >> $POL/tldr/AGENT_LOG.md
python3 - "$NE" <<'EOF'
import sys,re
p='/home/hatch/workspace/section-zero/polish/plans/JOBS.md'; L=open(p).read().split('\n')
for i,l in enumerate(L):
    if l.startswith('| J0083 |'):
        c=l.split('|'); c[8]=f' {sys.argv[1]} '; c[10]=' done '; c[11]=' see HANDOFF-P060 checks '; L[i]='|'.join(c)
open(p,'w').write('\n'.join(L))
EOF
echo POST DONE >> work/holds.log
