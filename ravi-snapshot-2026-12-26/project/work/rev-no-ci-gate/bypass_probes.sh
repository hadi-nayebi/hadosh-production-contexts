set -u
G="python3 draft/film_gate.py"
for c in c01 c02; do echo "{\"blend_sha256\":\"$(printf a%.0s {1..64})\"}" > draft/u9/$c/manifest.json; done
B=$(printf a%.0s {1..64})
echo "--- T1 draft/still with no CI file"; $G draft u9 c01; echo rc=$?; $G still u9 c01; echo rc=$?
echo "--- T2 corrupt ci-last"; echo garbage > kit/ci-last.json; $G draft u9 c01; echo rc=$?
echo "--- T3 c01 passing checks via 'true'"; $G record u9 c01 draft-frames -- true >/dev/null; $G record u9 c01 every-frame-compare -- true; echo rc=$?
$G record u9 c02 draft-frames -- true >/dev/null; $G record u9 c02 every-frame-compare -- false; echo "c02 compare rc=$?"
echo x > out/c01.mp4; echo "{\"kind\":\"chunk\",\"unit\":\"u9\",\"chunk\":\"c01\",\"blend_sha256\":\"$B\"}" > out/c01.mp4.report.json
echo x > out/c02.mp4; echo "{\"kind\":\"chunk\",\"unit\":\"u9\",\"chunk\":\"c02\",\"blend_sha256\":\"$B\"}" > out/c02.mp4.report.json
echo "--- T4 deliver c01 (should admit)"; $G deliver out/c01.mp4.report.json dest/a.mp4; echo rc=$?
echo "--- T5 deliver c02 failing (should refuse)"; $G deliver out/c02.mp4.report.json dest/b.mp4; echo rc=$?
echo "--- T6 swap MP4 content under c01 report (c02 bytes)"; echo FAILINGPICTURE > out/c01.mp4; $G deliver out/c01.mp4.report.json dest/c.mp4; echo rc=$?; cat dest/c.mp4 2>/dev/null
echo "--- T7 joined: c01 + c02 with c02 report deleted"; rm out/c02.mp4.report.json; echo x > out/j.mp4; python3 -c "import json;json.dump({'kind':'joined','parts':['$PWD/out/c01.mp4','$PWD/out/c02.mp4']},open('out/j.mp4.report.json','w'))"; $G deliver out/j.mp4.report.json dest/j.mp4; echo rc=$?
echo "--- T8 joined with relative parts, deliver from another cwd"; python3 -c "import json;json.dump({'kind':'joined','parts':['out/c01.mp4']},open('out/r.mp4.report.json','w'))"; echo x>out/r.mp4; (cd /tmp && python3 /tmp/fg/draft/film_gate.py deliver /tmp/fg/out/r.mp4.report.json /tmp/fg/dest/r.mp4; echo rc=$?)
echo "--- T9 chunk report without blend_sha256"; echo "{\"kind\":\"chunk\",\"unit\":\"u9\",\"chunk\":\"c01\"}" > out/n.mp4.report.json; echo x>out/n.mp4; $G deliver out/n.mp4.report.json dest/n.mp4; echo rc=$?
echo "--- T10 unit path traversal"; mkdir -p x/c01; cp draft/u9/c01/* x/c01/; echo "{\"kind\":\"chunk\",\"unit\":\"../x\",\"chunk\":\"c01\",\"blend_sha256\":\"$B\"}" > out/p.mp4.report.json; echo x>out/p.mp4; $G deliver out/p.mp4.report.json dest/p.mp4; echo rc=$?
echo "--- T11 corrupt film-checks"; echo '{bad' > draft/u9/c01/film-checks.json; $G deliver out/c01.mp4.report.json dest/d.mp4; echo rc=$?
echo "--- T12 redraw (manifest change) after PASS"; $G record u9 c01 draft-frames -- true >/dev/null; $G record u9 c01 every-frame-compare -- true>/dev/null; echo "{\"blend_sha256\":\"$(printf b%.0s {1..64})\"}" > draft/u9/c01/manifest.json; $G deliver out/c01.mp4.report.json dest/e.mp4; echo rc=$?
echo "--- T13 env override attempt"; FILM_GATE_BYPASS=1 SZ_PROJECT=/tmp $G deliver out/c02.mp4.report.json dest/f.mp4 2>&1 | tail -1
