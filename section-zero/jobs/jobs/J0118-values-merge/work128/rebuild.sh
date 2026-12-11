#!/bin/bash
# J0128 deterministic rebuild of the values/directions merge on a fresh live-synced worktree.
# usage: rebuild.sh WT   (WT = sz_job worktree already synced to live; must be clean)
set -euo pipefail
H=~/workspace/section-zero/polish/plans/jobs
J=$H/J0118-values-merge; W=$J/work128; WT=$(readlink -f "$1"); SC=$W/sc_rb
rm -rf "$SC"; cp -r "$WT/system/scenes" "$SC"
python3 - "$SC" <<'PY'
import json,glob,sys            # canonical layout (time_insert refuses non-canonical files; content unchanged)
for f in [sys.argv[1]+'/section-zero-b001-035.final.json']+glob.glob(sys.argv[1]+'/section-zero/*.json'):
    t=open(f).read(); c=json.dumps(json.loads(t),ensure_ascii=False,indent=1)+'\n'
    if t!=c: open(f,'w').write(c); print('canonicalised',f.split('/')[-1])
PY
python3 $W/presplit.py "$SC" v-B042,v-B043
nice python3 $H/J0069-values/retime.py "$SC" > $W/retime_rb.log 2>&1 || { tail -3 $W/retime_rb.log; exit 1; }; tail -3 $W/retime_rb.log
python3 $W/shift_spaces.py "$SC" "$(python3 -c "import json;print(','.join(f'{x['at']}:{x['delta']}' for x in json.load(open('$H/J0069-values/retime_report.json'))['inserts']))")"
mkdir -p "$SC/assets/voice/lines/placeholder-ravi"; cp $J/ravi_wavs/* "$SC/assets/voice/lines/placeholder-ravi/"
python3 $W/variants128.py "$SC" $J/ravi_wavs/VARIANTS.json
cp "$SC/section-zero/b021-025.json" $W/b021-025.rb.json          # keep live b021-025 (P091-R) + retime + voice-variant clips only
nice python3 $H/J0069-values/p054bc/apply_p054bc.py "$SC" > $W/p054bc_rb.out 2>&1 || { tail -5 $W/p054bc_rb.out; exit 1; }
cp $W/b021-025.rb.json "$SC/section-zero/b021-025.json"          # EXCLUDE the P054c b021-025 dims (P054x)
rsync -a "$SC/" "$WT/system/scenes/"
echo rebuilt into $WT
