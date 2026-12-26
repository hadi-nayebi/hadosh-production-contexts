# Reviewer probes T1-T13 (work/rev-no-ci-gate/bypass_probes.sh) re-run on a fresh temp copy, with the two
# changes round 2 requires of honest callers: required checks recorded through their real tool (stub draft_core.py /
# unit9-build/compare_probe.py that exit with --rc N), and reports written the way assemble_draft.py now writes them
# (out_sha256; joined: absolute parts + part_sha256). Usage: bash bypass_probes-2.sh   (prints one block per probe)
set -u
SRC=$HOME/workspace/projects/section-zero-blender
T=$(mktemp -d /tmp/fg3-XXXX); cd "$T"
mkdir -p draft kit out dest unit9-build draft/u9/c01 draft/u9/c02
cp "$SRC/draft/film_gate.py" draft/
STUB='import sys
a = sys.argv
sys.exit(int(a[a.index("--rc") + 1]) if "--rc" in a else 0)'
echo "$STUB" > draft/draft_core.py; echo "$STUB" > unit9-build/compare_probe.py
echo '{"parts": []}' > draft/locked-parts.json
B=$(printf a%.0s {1..64})
for c in c01 c02; do echo "{\"blend_sha256\":\"$B\"}" > draft/u9/$c/manifest.json; done
G="python3 draft/film_gate.py"
sha() { sha256sum "$1" | cut -d' ' -f1; }
rep() { # rep OUT KIND-JSON-EXTRA : writes OUT.report.json bound to OUT's bytes
  python3 - "$1" "$2" <<'EOF'
import json, sys, hashlib
out, extra = sys.argv[1], json.loads(sys.argv[2])
extra['out_sha256'] = hashlib.sha256(open(out, 'rb').read()).hexdigest()
if extra.get('kind') == 'joined' and 'part_sha256' not in extra:
    extra['part_sha256'] = [hashlib.sha256(open(p, 'rb').read()).hexdigest() for p in extra['parts']]
json.dump(extra, open(out + '.report.json', 'w'))
EOF
}
DF() { echo python3 draft/draft_core.py check u9 $1 --rc $2; }
EF() { echo python3 unit9-build/compare_probe.py --rc $1; }
echo "--- T1 draft/still with no CI file (must admit)"; $G draft u9 c01; echo rc=$?; $G still u9 c01; echo rc=$?
echo "--- T2 corrupt ci-last (must admit)"; echo garbage > kit/ci-last.json; $G draft u9 c01; echo rc=$?
echo "--- T3a required check recorded via 'true' (must refuse)"; $G record u9 c01 every-frame-compare -- true; echo rc=$?
echo "--- T3b c01 checks via real tools PASS, c02 compare FAIL"
$G record u9 c01 draft-frames -- $(DF c01 0) >/dev/null; $G record u9 c01 every-frame-compare -- $(EF 0); echo rc=$?
$G record u9 c02 draft-frames -- $(DF c02 0) >/dev/null; $G record u9 c02 every-frame-compare -- $(EF 1); echo "c02 compare rc=$?"
echo x > out/c01.mp4; rep out/c01.mp4 "{\"kind\":\"chunk\",\"unit\":\"u9\",\"chunk\":\"c01\",\"blend_sha256\":\"$B\"}"
echo y > out/c02.mp4; rep out/c02.mp4 "{\"kind\":\"chunk\",\"unit\":\"u9\",\"chunk\":\"c02\",\"blend_sha256\":\"$B\"}"
echo "--- T4 deliver c01 (must admit)"; $G deliver out/c01.mp4.report.json dest/a.mp4; echo rc=$?
echo "--- T5 deliver c02 failing (must refuse)"; $G deliver out/c02.mp4.report.json dest/b.mp4; echo rc=$?
echo "--- T6 swap MP4 content under c01 report (must refuse)"; cp out/c01.mp4 out/c01.keep; echo FAILINGPICTURE > out/c01.mp4; $G deliver out/c01.mp4.report.json dest/c.mp4; echo rc=$?; ls dest/c.mp4 2>&1; mv out/c01.keep out/c01.mp4
echo "--- T7 joined: c01 + c02 with c02 report deleted (must refuse)"; rm out/c02.mp4.report.json; echo j > out/j.mp4; rep out/j.mp4 "{\"kind\":\"joined\",\"parts\":[\"$T/out/c01.mp4\",\"$T/out/c02.mp4\"]}"; $G deliver out/j.mp4.report.json dest/j.mp4; echo rc=$?
echo "--- T8 joined (absolute parts, as assemble now writes) delivered from another cwd (must admit)"; echo r > out/r.mp4; rep out/r.mp4 "{\"kind\":\"joined\",\"parts\":[\"$T/out/c01.mp4\"]}"; (cd / && python3 "$T/draft/film_gate.py" deliver "$T/out/r.mp4.report.json" "$T/dest/r.mp4"; echo rc=$?)
echo "--- T8b joined with a relative part (must refuse by name, from any cwd)"; echo q > out/q.mp4; python3 -c "import json,hashlib;json.dump({'kind':'joined','parts':['out/c01.mp4'],'part_sha256':[hashlib.sha256(open('out/c01.mp4','rb').read()).hexdigest()],'out_sha256':hashlib.sha256(open('out/q.mp4','rb').read()).hexdigest()},open('out/q.mp4.report.json','w'))"; $G deliver out/q.mp4.report.json dest/q.mp4; echo rc=$?
echo "--- T9 chunk report without blend_sha256 (must refuse)"; echo n > out/n.mp4; rep out/n.mp4 '{"kind":"chunk","unit":"u9","chunk":"c01"}'; $G deliver out/n.mp4.report.json dest/n.mp4; echo rc=$?
echo "--- T10 unit path traversal (must refuse)"; mkdir -p x/c01; cp draft/u9/c01/* x/c01/; echo p > out/p.mp4; rep out/p.mp4 "{\"kind\":\"chunk\",\"unit\":\"../x\",\"chunk\":\"c01\",\"blend_sha256\":\"$B\"}"; $G deliver out/p.mp4.report.json dest/p.mp4; echo rc=$?
echo "--- T11 corrupt film-checks (must refuse)"; cp draft/u9/c01/film-checks.json /tmp/fc.keep.$$; echo '{bad' > draft/u9/c01/film-checks.json; $G deliver out/c01.mp4.report.json dest/d.mp4; echo rc=$?
echo "--- T12 redraw (manifest change) after PASS (must refuse)"; $G record u9 c01 draft-frames -- $(DF c01 0) >/dev/null; $G record u9 c01 every-frame-compare -- $(EF 0) >/dev/null; echo "{\"blend_sha256\":\"$(printf b%.0s {1..64})\"}" > draft/u9/c01/manifest.json; $G deliver out/c01.mp4.report.json dest/e.mp4; echo rc=$?
echo "--- T13 env override attempt on failing c02 (must refuse)"; echo y > out/c02.mp4; rep out/c02.mp4 "{\"kind\":\"chunk\",\"unit\":\"u9\",\"chunk\":\"c02\",\"blend_sha256\":\"$B\"}"; FILM_GATE_BYPASS=1 SZ_PROJECT=/tmp $G deliver out/c02.mp4.report.json dest/f.mp4; echo rc=$?
echo "--- T14 hand-edited film-checks claims compare PASS via true (must refuse)"; echo "{\"blend_sha256\":\"$B\"}" > draft/u9/c01/manifest.json; $G record u9 c01 draft-frames -- $(DF c01 0) >/dev/null; $G record u9 c01 every-frame-compare -- $(EF 0) >/dev/null; python3 -c "import json;p='draft/u9/c01/film-checks.json';d=json.load(open(p));d['checks']['every-frame-compare']['cmd']=['true'];json.dump(d,open(p,'w'))"; $G deliver out/c01.mp4.report.json dest/g.mp4; echo rc=$?
echo "--- dest folder after all probes (only a.mp4 and r.mp4 may exist)"; ls dest
rm -rf "$T" /tmp/fc.keep.$$
