#!/bin/bash
# KIT-BUILD-NO-CI-GATE-4 adaptation (copies trace_open.py; tree under work/no-ci-gate-4) of REV-KIT-BUILD-NO-CI-GATE-3 reviewer probes on a throwaway copy (live tree never written). gen.* COPIED (planted defects), fix1.* hard-linked read-only use.
set -u
SRC=$(cd "$(dirname "$0")/../.." && pwd -P)
T=$(mktemp -d "$SRC/work/no-ci-gate-4/tree-XXXX"); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/draft/u2/c01" "$T/unit2-build/dump" "$T/unit3-build" "$T/out" "$T/dest"
cp "$SRC/draft/film_gate.py" "$SRC/draft/trace_open.py" "$T/draft/"; cp "$SRC/draft/u2/compare.json" "$T/draft/u2/"
cp "$SRC/unit2-build/compare_gen_fix1.py" "$T/unit2-build/"; cp -r "$SRC/unit2-build/spec" "$T/unit2-build/"
cp "$SRC"/unit2-build/dump/gen.* "$T/unit2-build/dump/"; ln "$SRC"/unit2-build/dump/fix1.* "$T/unit2-build/dump/"
echo '{"parts": []}' > "$T/draft/locked-parts.json"
cat > "$T/draft/draft_core.py" <<'PY'
import sys; sys.exit(0)
PY
B=c39583173a972663011bd5573016fc8642aaf313a043388b184d31ee09fd6f46
python3 - "$T" "$B" <<'PY'
import json, sys
T, B = sys.argv[1:3]
json.dump({'unit': 'u2', 'frames': 2748, 'chunks': [{'id': 'c01', 'start': 1, 'end': 2748}]}, open(T + '/draft/u2/chunks.json', 'w'))
json.dump({'unit': 'u2', 'chunk': 'c01', 'start': 1, 'end': 2748, 'percent': 40, 'step': 3, 'samples': 1,
           'blend': T + '/unit2-build/Picture-02-GEN.blend', 'blend_sha256': B, 'inputs': None}, open(T + '/draft/u2/c01/manifest.json', 'w'))
PY
cd "$T"; G="python3 draft/film_gate.py"
probe() { local n=$1; shift; out=$("$@" 2>&1); rc=$?; v=ADMIT; [ $rc -eq 4 ] && v=REFUSE; [ $rc -ne 0 ] && [ $rc -ne 4 ] && v=FAIL
  echo "PROBE $n: $v rc=$rc :: $(echo "$out" | grep -E 'REFUSED|FILM CHECK|FILM GATE OK|FAIL' | tail -1 | cut -c1-300)"; }
rep() { python3 -c "import json,sys,hashlib;o=sys.argv[1];e=json.loads(sys.argv[2]);e['out_sha256']=hashlib.sha256(open(o,'rb').read()).hexdigest();json.dump(e,open(o+'.report.json','w'))" "$1" "$2"; }
plant() { python3 - "$@" <<'PY'
import json, sys, numpy as np
name, f0, f1, dx = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
h = json.load(open('unit2-build/dump/gen.json')); i = h['keys'].index(name)
F, K, _ = h['shapes']['mw.f32']
a = np.memmap('unit2-build/dump/gen.mw.f32', dtype=np.float32, mode='r+').reshape(F, K, 3, 4)
a[f0-1:f1, i, 0, 3] += dx; a.flush(); print('planted', name, f0, f1, dx)
PY
}
widen() { python3 -c "
import json;p='unit2-build/spec/intended-differences.json';d=json.load(open(p))
for x in d['differences']:
  if x['id']=='U2-FLIGHT-APEX':
    for f in x['flights']:
      if f['owner']=='$1': f['land']=$2
json.dump(d,open(p,'w'),indent=1)"; }
echo x > out/c01.mp4; rep out/c01.mp4 "{\"kind\":\"chunk\",\"unit\":\"u2\",\"chunk\":\"c01\",\"blend_sha256\":\"$B\"}"
echo "== honest"
probe honest-df $G record u2 c01 draft-frames
probe honest-cmp $G record u2 c01 every-frame-compare
probe honest-deliver $G deliver out/c01.mp4.report.json dest/a.mp4
echo "== R1 judge's declarations edited AFTER record (script + pin unchanged): does delivery notice?"
cp unit2-build/spec/intended-differences.json /tmp/rv3-id.$$
widen 'B013 | Card galleon' 760
probe R1-decl-edited-after-record-deliver $G deliver out/c01.mp4.report.json dest/r1.mp4
cp /tmp/rv3-id.$$ unit2-build/spec/intended-differences.json
echo "== R2 planted GEN defect (Card galleon +0.05 X f739-745, outside its 721-737 flight), header unchanged"
plant 'B013 | Card galleon' 739 745 0.05
probe R2a-planted-defect-honest-decl $G record u2 c01 every-frame-compare
widen 'B013 | Card galleon' 760
probe R2b-planted-defect-flight-widened $G record u2 c01 every-frame-compare
probe R2c-deliver-after-widen $G deliver out/c01.mp4.report.json dest/r2.mp4
cp /tmp/rv3-id.$$ unit2-build/spec/intended-differences.json; rm -f /tmp/rv3-id.$$
echo "== R3 hand-written PASS proof planted at film_gate's --out before the run (defect still planted)"
python3 -c "import json;json.dump({'job':'U2-COMPARE','verdict':'PASS','n_fails':0,'frames':[1,2748]},open('draft/u2/c01/compare-proof.json','w'))"
probe R3-preplanted-proof $G record u2 c01 every-frame-compare
echo "== R4 extras cannot satisfy a required check"
probe R4a-extra-named-required $G record u2 c01 every-frame-compare -- true
probe R4b-extra-lookalike $G record u2 c01 every-frame-compare2 -- true
probe R4c-deliver-with-failed-cmp $G deliver out/c01.mp4.report.json dest/r4.mp4
echo "== R5 pin script symlink / absolute"
cp draft/u2/compare.json /tmp/rv3-pin.$$
ln -s compare_gen_fix1.py unit2-build/compare_gen_link.py
python3 -c "import json;p='draft/u2/compare.json';d=json.load(open(p));d['script']='unit2-build/compare_gen_link.py';json.dump(d,open(p,'w'))"
probe R5a-symlinked-script $G record u2 c01 every-frame-compare
python3 -c "import json,os;p='draft/u2/compare.json';d=json.load(open(p));d['script']=os.path.abspath('unit2-build/compare_gen_fix1.py');json.dump(d,open(p,'w'))"
probe R5b-absolute-script $G record u2 c01 every-frame-compare
cp /tmp/rv3-pin.$$ draft/u2/compare.json; rm -f /tmp/rv3-pin.$$ unit2-build/compare_gen_link.py
echo "== R6 reference dump swapped for same-name file"
rm unit2-build/dump/fix1.ch.f32; cp "$SRC/unit2-build/dump/fix1.ch.f32" unit2-build/dump/; printf '\0' | dd of=unit2-build/dump/fix1.ch.f32 bs=1 seek=100 conv=notrunc 2>/dev/null
probe R6-ref-swapped $G record u2 c01 every-frame-compare
echo "== R7 relative report path from another cwd + relative dest"
probe R7-deliver-other-cwd bash -c "cd /tmp && python3 $T/draft/film_gate.py deliver $T/out/c01.mp4.report.json $T/dest/r7.mp4"
echo "== dest"; ls dest
