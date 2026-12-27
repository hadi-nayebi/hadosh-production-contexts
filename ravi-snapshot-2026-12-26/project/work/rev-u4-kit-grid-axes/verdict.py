import sys, subprocess, os
OPS = os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops')
sys.path.insert(0, OPS); os.chdir(OPS)
import jobsdb
NOW = subprocess.check_output(['date', '-Iseconds'], env={'TZ': 'America/New_York'}).decode().strip()
NOTE = ("shortcut: 1 MUST-FIX. Kit AXES option right (absent option identical Units 3-6, one master/same hub/scale, picture identical to f94+, "
        "real retraction 442->0 over 1299-1313, pulses peak f490/f503 on B038 size/history, z_axis false; all 4 reruns PASS). "
        "MUST-FIX (a,b,c): the 10 arrows.json history_axis rod objects (Rod/Arrowhead/History vector/length/head | B023 EARLIER/RECENT) have no "
        "Unit 4 runs, always_hidden or keys -> drawn f1-1962: pop in at the 3->4 join (Unit 3 hides them after f641), stay after axes/tags leave "
        "at 1313, duplicate history axis at B045. NE-1 'arrows + titles' + DECISIONS-APPLIED NE-1 assign this lifetime to the NE-1 owner; "
        "intended-difference proof text false. Fix: give them Unit 4 runs in the NE-1 fill (recommended always hidden; Unit 4 history axis = "
        "grid principal line + tags) + proof row/probe. Same gap is in the C1 spec: C1 draft likely shows the rods from f1 -> check C1 GEN dump. "
        "ARCHIVE: A4/test retraction check passes a hold-then-pop plant (lesson in worker_build); intended-diff prose 1327/1326 vs 1324/1313. "
        "Evidence PROJ/work/rev-u4-kit-grid-axes/REVIEW.md (heavy steps under render-slot/cpulock --job REV-U4-KIT-GRID-AXES -- nice -n 15)")
SSE = {"claim": "NE-1 fill/proof enumeration of the objects that ride with the size/history axes (ne1_lib.TAGS + AXIS_EMPTIES + axes object) and kit AXES_KEYS/AXES_EXITS",
       "census": {"command": "python3 work/rev-u4-kit-grid-axes/census.py", "cwd": "PROJ", "count_outside": 29,
                  "log": "work/rev-u4-kit-grid-axes/census.log"},
       "unseen_plant": {"spelling": "kit mutation: axes reveal held full 1299-1312 then cut at 1313 (pop exit), and half retraction",
                        "outcome": "accepted_finding",
                        "result": "both plants PASS proof_ne1 A2/A3/A4 (work/rev-u4-kit-grid-axes/plant.log), archived as lesson; census: 10 B023 history rod objects outside the fill -> MUST-FIX"}}
CAUSE = ("measured: work 8.2 min vs est 6; the four required reruns under cpulock took 311.7 s wall (test_axes_option + proof_ne1 dominate, "
         "both CPU-bound on 1962-frame pure evaluation at nice 15 beside the C1 build); census + 3 plant runs added ~1 min; no loop or gate")
def f(d):
    for j in d['jobs']:
        if j['id'] == 'REV-U4-KIT-GRID-AXES':
            j.update(status='done', finished_at=NOW, method_verdict='shortcut', review_note=NOTE, spelling_shape_evidence=SSE,
                     overrun_cause=CAUSE, outputs=['work/rev-u4-kit-grid-axes/REVIEW.md'])
        if j['id'] == 'U4-KIT-GRID-AXES':
            j.update(method_verdict='shortcut', reviewed_by='REV-U4-KIT-GRID-AXES', review_note=NOTE, spelling_shape_evidence=SSE)
jobsdb.update(f)
print('ok', NOW)
