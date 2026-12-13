#!/usr/bin/env python3
"""Row 7172 CHECK: cues = screen +-0.02; offset table 0 rows for b7-crt-*.
Screen (approved Unit 1 PDF P8 / job): diagram 22.36, step 22.92.
b7-crt-* nodes live in b001-005.json (crt-text group clock already folded by row 7174);
cues live in root final.json. b006-010.json holds neither."""
import json, pathlib, sys
root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '/home/hatch/workspace/scratch/7172-root')
final = json.loads((root/'system/scenes/section-zero-b001-035.final.json').read_text())
frag = json.loads((root/'system/scenes/section-zero/b001-005.json').read_text())
frag6 = json.loads((root/'system/scenes/section-zero/b006-010.json').read_text())
screen = {'screen-diagram': 22.36, 'screen-step': 22.92}
ok = True
for k, scr in screen.items():
    cue = final['cues'][k]; off = cue - scr
    print(f'cue {k}: {cue} screen {scr} offset {off:+.4f} {"OK" if abs(off) <= 0.02 else "FAIL"}')
    ok &= abs(off) <= 0.02
rows = []
def walk(o, anc_clocks=()):
    if isinstance(o, dict):
        if 'clock' in o:
            anc_clocks = anc_clocks + (o.get('id'),)
        nid = o.get('id', '')
        if isinstance(nid, str) and nid.startswith('b7-crt-'):
            rows.append((nid, o.get('time'), anc_clocks))
        for v in o.values():
            walk(v, anc_clocks)
    elif isinstance(o, list):
        for v in o:
            walk(v, anc_clocks)
walk(frag)
for nid, t, anc in rows:
    scr = 22.36 if nid == 'b7-crt-diagram' else 22.92
    off = t[0] - scr
    print(f'node {nid}: key-start {t[0]} screen {scr} offset {off:+.4f} ancestor-clocks {anc or "none"}')
    ok &= abs(off) <= 0.02 and not anc
print(f'b7-crt-* rows with nonzero offset/clock: {sum(1 for n,t,a in rows if abs(t[0]-(22.36 if n=="b7-crt-diagram" else 22.92))>0.02 or a)} of {len(rows)}')
print('b006-010 cues:', frag6.get('cues'), '| b7-crt nodes in b006-010:', 'b7-crt' in json.dumps(frag6))
refs = sum((root/p).read_text().count(k) for p in
           ['system/scenes/section-zero-b001-035.final.json',
            'system/scenes/section-zero/b001-005.json',
            'system/scenes/section-zero/b006-010.json'] for k in screen)
print(f'cue-name occurrences in final+b001-005+b006-010: {refs} (2 = the two definitions, 0 references)')
print('RESULT', 'PASS' if ok and refs == 2 else 'FAIL')
sys.exit(0 if ok and refs == 2 else 1)
