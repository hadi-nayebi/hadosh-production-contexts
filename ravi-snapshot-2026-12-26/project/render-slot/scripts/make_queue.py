import json, os
os.chdir('/home/hatch/workspace/projects/section-zero-blender/render-slot')
assert not os.path.exists('queue.json'), 'queue.json exists; Ravi appends to it directly'
B = '/home/hatch/workspace/tools/blender-4.3.2/blender'
P = 'unit6-ravi-v2/v5-prep'; A = P + '/atomic'; S = 'origin-grid/stability/atomic'
O4 = 'unit4-ravi-v2/work/project/opening'; O3 = 'unit3-ravi-v3/work/project/opening'
MA = 'origin-grid/stability/motion_audit.py'
bl = f'{B} -b'
def st(i, unit, cmd, est, deps=(), after=(), **kw):
    d = dict(id=i, unit=unit, cmd=cmd, depends_on=list(deps), after=list(after), est_min=est, status='pending',
             slot_acquired=None, started=None, finished=None, rc=None, log=None, note=''); d.update(kw); return d
DEFER = 'rc=$?; echo "DEFERRED-CHECK:"; grep -i -o "deferred[^,}]*" "$STEP_LOG" | sort | uniq -c; exit $rc'
steps = [
 st('K1p', 'kit', 'bash origin-grid/fast-bake/run_k1.sh; rc=$?; cat origin-grid/fast-bake/k1-result.json 2>/dev/null; exit $rc', 6, self_lock=True),
 st('U6-b7b8b12', 'u6', f'sha256sum {P}/Direction-06-Ravi-v5.blend | grep -q ^9e1fbd47 || {{ echo "INPUT SHA MISMATCH"; exit 3; }}; B_SAVE={P}/Direction-06-Ravi-v5-s1-b7b8b12.blend {bl} {P}/Direction-06-Ravi-v5.blend -t 2 --python-exit-code 1 --python {A}/run_b7_b8_b12.py', 3, after=['K1p']),
 st('U6-b6b9b10', 'u6', f'B_SAVE={P}/Direction-06-Ravi-v5-s2-b6b9b10.blend {bl} {P}/Direction-06-Ravi-v5-s1-b7b8b12.blend -t 2 --python-exit-code 1 --python {A}/run_b6_b9_b10.py; ' + DEFER, 3, deps=['U6-b7b8b12']),
 st('U6-b13', 'u6', f'A_SAVE={P}/Direction-06-Ravi-v5-s3-b13.blend {bl} {P}/Direction-06-Ravi-v5-s2-b6b9b10.blend -t 2 --python-exit-code 1 --python {A}/b13_u6_arrow_world.py', 2, deps=['U6-b6b9b10']),
 st('U6-b11', 'u6', f'B_SAVE={P}/Direction-06-Ravi-v5b-edits.blend {bl} {P}/Direction-06-Ravi-v5-s3-b13.blend -t 2 --python-exit-code 1 --python {A}/b11_drum_world.py; rc=$?; if [ $rc -ne 0 ]; then echo "B11 failed rc=$rc; chain continues WITHOUT B11: v5b-edits = copy of s3-b13"; rm -f {P}/Direction-06-Ravi-v5b-edits.blend; cp {P}/Direction-06-Ravi-v5-s3-b13.blend {P}/Direction-06-Ravi-v5b-edits.blend; fi; exit $rc', 2, deps=['U6-b13']),
 st('U6-bake', 'u6', f'test -f {P}/Direction-06-Ravi-v5b-edits.blend || exit 3; {bl} {P}/Direction-06-Ravi-v5b-edits.blend -t 2 --python-exit-code 1 -P {P}/rebake_u6_17.py -- {P}/Direction-06-Ravi-v5b-baked.blend {P}; rc=$?; [ $rc -eq 0 ] || exit $rc; grep -q "REBAKE17 PASS" "$STEP_LOG" || {{ echo "no REBAKE17 PASS line"; exit 4; }}', 30, deps=['U6-b13'], after=['U6-b11'], timeout_min=45, note_k1='rebake_u6_17.py does not expose rect_cache; baked as is (Ravi: otherwise bake as is)'),
 st('U6-audit', 'u6', f'{bl} {P}/Direction-06-Ravi-v5b-baked.blend -t 2 --python-exit-code 1 --python {MA} -- --frames 1-2346 --preset u6 --out {P}/audit-u6-v5b.json --dump {P}/audit-u6-v5b-dump.json', 3, deps=['U6-bake'], timeout_min=20),
 st('U4-c1b', 'u4', f'{bl} {O4}/Picture-04-Ravi-v4c.blend -t 2 --python-exit-code 1 --python {S}/c1b_u4_true_map_xy.py -- --out {O4}/Picture-04-Ravi-v5-C1b.blend', 1.5, after=['U6-audit']),
 st('U4-c2', 'u4', f'{bl} {O4}/Picture-04-Ravi-v5-C1b.blend -t 2 --python-exit-code 1 --python {S}/c2_u4_cutter_world.py -- --out {O4}/Picture-04-Ravi-v5-C2.blend', 1, deps=['U4-c1b']),
 st('U4-c3', 'u4', f'{bl} {O4}/Picture-04-Ravi-v5-C2.blend -t 2 --python-exit-code 1 --python {S}/c3_u4_word_lanes_world.py -- --out {O4}/Picture-04-Ravi-v5-C3.blend', 1, deps=['U4-c2']),
 st('U4-c4', 'u4', f'A_SAVE={O4}/Picture-04-Ravi-v5-C4.blend {bl} {O4}/Picture-04-Ravi-v5-C3.blend -t 2 --python-exit-code 1 --python {S}/c4_u34_tray_arrow_world.py -- --unit u4', 1, deps=['U4-c3']),
 st('U4-c4p', 'u4', f'A_SAVE={O4}/Picture-04-Ravi-v5-C4P.blend {bl} {O4}/Picture-04-Ravi-v5-C4.blend -t 2 --python-exit-code 1 --python {S}/c4p_u34_print_world.py', 1, deps=['U4-c4']),
 st('U4-expose', 'u4', f'UNIT=4 CACHE=unit5-ravi-v2/photos/scratch/cache DEST=unit4-ravi-v2/render-v5/B040-exposure-v5.png OUTBLEND={O4}/Picture-04-Ravi-v5.blend TAG=v5 {bl} {O4}/Picture-04-Ravi-v5-C4P.blend -t 2 --python-exit-code 1 --python render-slot/scripts/expose_u34.py', 1.5, deps=['U4-c4p']),
 st('U3-c1', 'u3', f'{bl} {O3}/Picture-03-Ravi-v5.blend -t 2 --python-exit-code 1 --python {S}/c1_u3_true_map_xy.py -- --out {O3}/Picture-03-Ravi-v6-C1.blend', 1.5, after=['U4-expose']),
 st('U3-expose', 'u3', f'UNIT=3 CACHE=unit5-ravi-v2/photos/scratch/cache DEST=unit3-ravi-v3/render-v6/B033-exposure-v6.png OUTBLEND={O3}/Picture-03-Ravi-v6-E.blend TAG=v6 {bl} {O3}/Picture-03-Ravi-v6-C1.blend -t 2 --python-exit-code 1 --python render-slot/scripts/expose_u34.py', 1.5, deps=['U3-c1']),
 st('U3-c4p', 'u3', f'A_SAVE={O3}/Picture-03-Ravi-v6-C4P.blend {bl} {O3}/Picture-03-Ravi-v6-E.blend -t 2 --python-exit-code 1 --python {S}/c4p_u34_print_world.py', 1, deps=['U3-expose']),
 st('U3-c4', 'u3', f'A_SAVE={O3}/Picture-03-Ravi-v6.blend {bl} {O3}/Picture-03-Ravi-v6-C4P.blend -t 2 --python-exit-code 1 --python {S}/c4_u34_tray_arrow_world.py -- --unit u3', 1, deps=['U3-c4p']),
 st('U4-audit', 'u4', f'{bl} {O4}/Picture-04-Ravi-v5.blend -t 2 --python-exit-code 1 --python {MA} -- --frames 1-1962 --out unit4-ravi-v2/render-v5/audit-u4-v5.json --dump unit4-ravi-v2/render-v5/audit-u4-v5-dump.json', 3, deps=['U4-expose'], after=['U3-c4'], timeout_min=20),
 st('U3-audit', 'u3', f'{bl} {O3}/Picture-03-Ravi-v6.blend -t 2 --python-exit-code 1 --python {MA} -- --frames 1-4084 --out unit3-ravi-v3/render-v6/audit-u3-v6.json --dump unit3-ravi-v3/render-v6/audit-u3-v6-dump.json', 3, deps=['U3-c4'], after=['U4-audit'], timeout_min=20),
]
json.dump({"about": "Serial render-slot queue (job SLOT). Ravi appends steps; runner render-slot/queue_runner.py takes the first pending step whose depends_on are all done and whose 'after' steps have finished (any status). Fields: id, unit, cmd (run from project root inside the slot flock; $STEP_LOG = its log), depends_on, after, est_min, timeout_min, self_lock, status, slot_acquired, started, finished, rc, work_min, log, note.", "steps": steps}, open('queue.json', 'w'), indent=1)
print(len(steps), 'steps')
