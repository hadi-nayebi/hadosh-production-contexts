#!/bin/bash
# KIT-BUILD-NO-CI-GATE-4 rerun (adds draft/trace_open.py to the copy) of the KIT-BUILD-NO-CI-GATE-3 known-bad probes on a self-contained copy of the project (live tree never written):
# film_gate.py + Unit 2 pin + the real Unit 2 GEN compare + its spec, dumps HARD-linked (same bytes, same filesystem,
# real files inside the copy). Each probe prints "PROBE <name>: <ADMIT|REFUSE|FAIL> rc=N" plus the gate's reason.
# Usage: bash work/no-ci-gate-3/known_bads_3.sh   (run under render-slot/cpulock; ~2-3 min, 4 real compare runs)
set -u
SRC=$(cd "$(dirname "$0")/../.." && pwd -P)
T=$(mktemp -d "$SRC/work/no-ci-gate-4/kb-tree-XXXX"); trap 'rm -rf "$T"' EXIT
mkdir -p "$T/draft/u2/c01" "$T/unit2-build/dump" "$T/unit3-build" "$T/kit" "$T/out" "$T/dest"
cp "$SRC/draft/film_gate.py" "$SRC/draft/trace_open.py" "$SRC/draft/u2/compare.json" "$T/draft/" 2>/dev/null; mv "$T/draft/compare.json" "$T/draft/u2/"
cp "$SRC/unit2-build/compare_gen_fix1.py" "$T/unit2-build/"; cp -r "$SRC/unit2-build/spec" "$T/unit2-build/"
cp "$SRC/unit3-build/compare_extras2.py" "$T/unit3-build/"
ln "$SRC"/unit2-build/dump/gen.* "$SRC"/unit2-build/dump/fix1.* "$T/unit2-build/dump/"
echo '{"parts": []}' > "$T/draft/locked-parts.json"
# draft_core stub: the real check's exit is irrelevant here (draft_core is reviewed); it records its argv
cat > "$T/draft/draft_core.py" <<'EOF'
import sys, os
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'core-argv.log'), 'a').write(' '.join(sys.argv[1:]) + '\n')
sys.exit(0)
EOF
python3 - "$T" <<'EOF'
import json, sys
T = sys.argv[1]
json.dump({'unit': 'u2', 'frames': 2748, 'chunks': [{'id': 'c01', 'start': 1, 'end': 598}, {'id': 'c02', 'start': 599, 'end': 2748}]},
          open(T + '/draft/u2/chunks.json', 'w'))
json.dump({'unit': 'u2', 'chunk': 'c01', 'start': 1, 'end': 598, 'percent': 40, 'step': 3, 'samples': 1,
           'blend': T + '/unit2-build/Picture-02-GEN.blend',
           'blend_sha256': 'c39583173a972663011bd5573016fc8642aaf313a043388b184d31ee09fd6f46', 'inputs': None},
          open(T + '/draft/u2/c01/manifest.json', 'w'))
EOF
cd "$T"; G="python3 draft/film_gate.py"; PIN=draft/u2/compare.json; MAN=draft/u2/c01/manifest.json
cp $PIN /tmp/kb3pin.$$; cp $MAN /tmp/kb3man.$$
reset() { cp /tmp/kb3pin.$$ $PIN; cp /tmp/kb3man.$$ $MAN; cp "$SRC/unit2-build/compare_gen_fix1.py" unit2-build/; }
edit() { python3 -c "import json,sys;p=sys.argv[1];d=json.load(open(p));exec(sys.argv[2]);json.dump(d,open(p,'w'))" "$@"; }
probe() { local n=$1; shift; out=$("$@" 2>&1); rc=$?; v=ADMIT; [ $rc -eq 4 ] && v=REFUSE; [ $rc -ne 0 ] && [ $rc -ne 4 ] && v=FAIL
  echo "PROBE $n: $v rc=$rc :: $(echo "$out" | grep -E 'REFUSED|FILM CHECK|FILM GATE OK' | tail -1 | cut -c1-260)"; }
rep() { python3 - "$1" "$2" <<'EOF'
import json, sys, hashlib
out, extra = sys.argv[1], json.loads(sys.argv[2])
extra['out_sha256'] = hashlib.sha256(open(out, 'rb').read()).hexdigest()
json.dump(extra, open(out + '.report.json', 'w'))
EOF
}
B=c39583173a972663011bd5573016fc8642aaf313a043388b184d31ee09fd6f46
echo "== honest path"
probe honest-draft-frames $G record u2 c01 draft-frames
probe honest-compare $G record u2 c01 every-frame-compare
echo x > out/c01.mp4; rep out/c01.mp4 "{\"kind\":\"chunk\",\"unit\":\"u2\",\"chunk\":\"c01\",\"blend_sha256\":\"$B\"}"
probe honest-deliver $G deliver out/c01.mp4.report.json dest/a.mp4
probe honest-deliver-from-root bash -c "cd / && python3 $T/draft/film_gate.py deliver $T/out/c01.mp4.report.json $T/dest/a2.mp4"
cp draft/u2/c01/film-checks.json /tmp/kb3fc.$$; cp draft/u2/c01/compare-proof.json /tmp/kb3pr.$$
restore_checks() { cp /tmp/kb3fc.$$ draft/u2/c01/film-checks.json; cp /tmp/kb3pr.$$ draft/u2/c01/compare-proof.json; }
echo "== draft-frames: no caller command, recorded argv rebuilt at delivery"
probe df-help $G record u2 c01 draft-frames -- python3 draft/draft_core.py check u2 c01 --help
probe df-root-elsewhere $G record u2 c01 draft-frames -- python3 draft/draft_core.py check u2 c01 --frames 2748 --root /tmp
edit draft/u2/c01/film-checks.json "c=d['checks']['draft-frames']['cmd']; c.append('--help')"
probe df-handedit-help-deliver $G deliver out/c01.mp4.report.json dest/b.mp4; restore_checks
edit draft/u2/c01/film-checks.json "c=d['checks']['draft-frames']['cmd']; i=c.index('--blend'); c[i+1]='/tmp/other.blend'"
probe df-handedit-other-blend-deliver $G deliver out/c01.mp4.report.json dest/c.mp4; restore_checks
edit draft/u2/c01/film-checks.json "c=d['checks']['draft-frames']['cmd']; c[1:1]=[]; c+= ['--root','/tmp/x']"
probe df-handedit-root-deliver $G deliver out/c01.mp4.report.json dest/d.mp4; restore_checks
echo "== every-frame-compare: pinned script, film_gate-judged dumps, fresh proof"
probe cmp-command-given $G record u2 c01 every-frame-compare -- python3 unit2-build/compare_gen_fix1.py --selftest
edit $PIN "d['args']=['--selftest','--out','{out}']"; probe cmp-pin-selftest $G record u2 c01 every-frame-compare; reset
edit $PIN "d['args']=d['args']+['--help']"; probe cmp-pin-help $G record u2 c01 every-frame-compare; reset
edit $PIN "d['gen_label']='fix1'"; probe cmp-pin-ref-vs-ref $G record u2 c01 every-frame-compare; reset
edit $MAN "d['blend_sha256']=d2 if False else 'c4b010e9f017fc9079c18d8abdc0609f1ec9ce26eaf5ba61e5057a8ea78500ce'"
probe cmp-chunk-drawn-from-reference $G record u2 c01 every-frame-compare; reset
edit $PIN "import hashlib; d['script']='unit3-build/compare_extras2.py'; d['script_sha256']=hashlib.sha256(open('unit3-build/compare_extras2.py','rb').read()).hexdigest()"
probe cmp-pin-compare_extras2 $G record u2 c01 every-frame-compare; reset
edit $PIN "d['unit']='u3'"; mkdir -p draft/u3/c01; cp $MAN draft/u3/c01/manifest.json; edit draft/u3/c01/manifest.json "d['unit']='u3'"; cp $PIN draft/u3/compare.json
probe cmp-other-unit-script $G record u3 c01 every-frame-compare; rm -rf draft/u3; reset
edit $MAN "d['blend_sha256']='e'*64"; probe cmp-proof-from-another-blend $G record u2 c01 every-frame-compare; reset
edit $MAN "d['start']=2700; d['end']=2800"; probe cmp-range-not-covered $G record u2 c01 every-frame-compare; reset
echo '# edited after pin' >> unit2-build/compare_gen_fix1.py; probe cmp-script-edited-after-pin $G record u2 c01 every-frame-compare
probe cmp-script-edited-after-record-deliver $G deliver out/c01.mp4.report.json dest/e.mp4; reset
probe cmp-deliver-after-reset-admits $G deliver out/c01.mp4.report.json dest/e2.mp4
edit $PIN "d['ref_source_sha256']='f'*64"; probe cmp-ref-not-pinned $G record u2 c01 every-frame-compare; reset
echo junk >> /dev/null
edit draft/u2/c01/film-checks.json "d['checks']['every-frame-compare']['gen_source_sha256']='e'*64"
probe cmp-handedit-blend-deliver $G deliver out/c01.mp4.report.json dest/f.mp4; restore_checks
python3 -c "import json;p='draft/u2/c01/compare-proof.json';d=json.load(open(p));d['verdict']='FAIL';json.dump(d,open(p,'w'))"
probe cmp-proof-swapped-deliver $G deliver out/c01.mp4.report.json dest/g.mp4; restore_checks
edit $PIN "d['note']='re-pinned'"; probe cmp-pin-changed-since-record-deliver $G deliver out/c01.mp4.report.json dest/h.mp4; reset
# fake compare that exits 0 without judging: a pinned script that writes no proof
cp unit2-build/compare_gen_fix1.py /tmp/kb3cmp.$$; printf 'import sys\nsys.exit(0)\n' > unit2-build/compare_gen_fake.py
edit $PIN "import hashlib; d['script']='unit2-build/compare_gen_fake.py'; d['script_sha256']=hashlib.sha256(open('unit2-build/compare_gen_fake.py','rb').read()).hexdigest()"
probe cmp-rc0-no-proof $G record u2 c01 every-frame-compare; reset
probe extra-check-free-command $G record u2 c01 unit-gate -- python3 -c pass
echo "== dest folder (only a.mp4, a2.mp4, e2.mp4 may exist)"; ls dest
rm -f /tmp/kb3*.$$
