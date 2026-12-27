import json,subprocess,sys
W="/home/hatch/workspace/projects/section-zero-blender"; C="python3 unit4-build/gate_u4_gen.py --selftest"
L=W+"/work/u4-gate-zax-fix/selftest.log"
B=" (run under render-slot/cpulock --job U4-GATE-ZAX-FIX -- nice -n 15)"
cd={"derived":[
 {"claim":"SELFTEST PASS (48/48)","source":"unit4-build/gate_u4_gen.py selftest() final line","basis":"all selftest rows incl. ZAX probes on real v3 c01 slice f1-680"+B,"cwd":"PROJ","command":C,"log":L},
 {"claim":"z_axis false: real v3 story Z from f58, kit Z undrawn: ZAX PASS","source":"selftest ZAX row, real v3 dump sliced f1-680","basis":"live sets.json grid z_axis False = fixture"+B,"cwd":"PROJ","command":C,"log":L},
 {"claim":"z_axis false: story Z drawn from f41 (before intro f58): ZAX FAIL (want FAIL)","source":"selftest planted known-bad","basis":"Spindle | inlay planted drawn f41-57"+B,"cwd":"PROJ","command":C,"log":L},
 {"claim":"z_axis false: kit GridZ spindle drawn from f1: ZAX FAIL (want FAIL)","source":"selftest planted known-bad","basis":"GridZ | spindle planted drawn f1-680"+B,"cwd":"PROJ","command":C,"log":L},
 {"claim":"z_axis false with Z drawn: ZAX FAIL","source":"old gate (gate_u4_gen.py.before) selftest","basis":"same real v3 slice; proves the must-fix on old code"+B,"cwd":"PROJ","command":"python3 work/u4-gate-zax-fix/old_gate_probe.py --selftest","log":W+"/work/u4-gate-zax-fix/old-selftest.log"}],
 "hostile":[
 {"shape":"spec grid z_axis 'TODO' string","result":"refused by name: spec grid z_axis is 'TODO': not a bool (story order undeclared)"},
 {"shape":"spec grid z_axis missing","result":"refused by name: spec grid z_axis is None: not a bool (story order undeclared)"},
 {"shape":"spec grid z_axis_from NaN","result":"refused by name: spec grid z_axis_from is nan: not a finite number (TODO not filled?)"}]}
ex=[("2026-12-26","date"),("14:31","time of day"),("intro..intro+30","rule text: intro frame to intro+INTRO_GRACE (30, printed in facts.log)"),
    ("real-v3","name of the reference dump, not a count"),("15","nice level in the cpulock command line"),("0","process exit code rc 0"),
    ("gate_u4_gen.py.before","file name"),("unit4-build","folder name"),("1950×1600","arithmetic for 3,120,000 (printed in facts.log), 1600 samples/frame"),
    ("4","Unit 4 name")]
pc={"files":[{"path":"work/u4-gate-zax-fix/README.md","cwd":"PROJ","logs":["work/u4-gate-zax-fix/selftest.log","work/u4-gate-zax-fix/old-selftest.log","work/u4-gate-zax-fix/hostile.log","work/u4-gate-zax-fix/facts.log"],"exempt":[{"token":t,"reason":r} for t,r in ex]}]}
ce={"censuses":[{"source":"every v3 dump key (unit4-build/dump/v3.json, 1516 keys) matching Z_PAT or KIT_Z_PAT","source_count":2,"judged_count":1,"named_unjudged_count":1,
 "unjudged_reasons":["B036 | Speed axis is an EMPTY parent (not rendered); its drawn child Spindle | inlay is judged"],
 "command":"python3 work/u4-gate-zax-fix/census.py","cwd":"PROJ","log":"work/u4-gate-zax-fix/census.log"}]}
r=subprocess.run(["python3","jobsdb.py","set","U4-GATE-ZAX-FIX","status=code-done","code_done_at=2026-12-26T14:31:00-05:00","code_done="+json.dumps(cd),"prose_count_evidence="+json.dumps(pc),"census_evidence="+json.dumps(ce),
 "evidence=work/u4-gate-zax-fix/README.md (+selftest.log, old-selftest.log, hostile.log, facts.log, gate.diff): ZAX split kit Z (never drawn while z_axis false) vs story Z (never before f58, drawn by f58+30); selftest PASS 48/48; spec-sound-fill prose fixed to 1950 f / 3,120,000; gate sha 313eb2a1"],capture_output=True,text=True)
print(r.returncode,r.stdout[-600:],r.stderr[-2000:])
