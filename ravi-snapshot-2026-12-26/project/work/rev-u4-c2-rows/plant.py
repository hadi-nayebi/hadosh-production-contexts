"""Unseen plants + hide-run census. cwd PROJ: render-slot/cpulock --job REV-U4-C2-ROWS -- nice -n 15 python3 work/rev-u4-c2-rows/plant.py
Plant P1 (shape the builder's probes lack: one member left behind, not a whole row dropped): drop only 'Ink | 02' replace_runs.
Plant P2: Patrol scale[0] sparse key inner value +0.28 (the earlier 0.28 u card-shift class).
Plant P3: cutter edge Body[0] splice with an extra key at 1290 = focus (changes C3 hold only)."""
import copy, json, os, subprocess, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
D = os.path.join(PROJ, 'work/rev-u4-c2-rows'); sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows'))
import c2lib as L
fill = L.J(L.FILL)
# census: baseline hide runs that start in 679..686 (the viewfinder event) -> must all be in the SO-2 family
base = L.J(os.path.join(PROJ, 'work/u4-spec-merge/spec-before/u4-hide-render.json'))['objects']
ev = sorted(n for n, o in base.items() if o.get('runs') and any(679 <= r[0] <= 686 for r in o['runs']))
fam = fill['derived']['SO-2']['family']
print('CENSUS hide runs starting 679..686 in spec-before:', len(ev), ev)
print('CENSUS outside SO-2 family:', [n for n in ev if n not in fam])
pl = {}
f1 = copy.deepcopy(fill); f1['entries'] = [e for e in f1['entries'] if not (e['op'] == 'replace_runs' and e['select']['object'] == 'Ink | 02')]; pl['P1-member-left'] = f1
f2 = copy.deepcopy(fill)
for e in f2['entries']:
    if e['row'] == 'RD-C2C3' and e['select']['owner'] == 'Function | Patrol' and e['select']['index'] == 0:
        k = e['value']['keys'][2]; k['co'][1] += 0.28; k['hl'][1] += 0.28; k['hr'][1] += 0.28
pl['P2-patrol-0.28'] = f2
f3 = copy.deepcopy(fill)
for e in f3['entries']:
    if e['op'] == 'splice_keys' and e['select']['owner'] == 'Map | cutter | edge' and 'Body' in e['select']['path'] and e['select']['index'] == 0:
        k = copy.deepcopy(e['value'][-2]); k['co'][0] = 1290.0; k['hl'][0] = 1288.0; k['hr'][0] = 1292.0; e['value'].append(k)
pl['P3-c3-hold'] = f3
for n, f in pl.items():
    p = os.path.join(D, n + '.json'); json.dump(f, open(p, 'w'))
    for tool in ('work/u4-c2-rows/check_c2.py', 'work/rev-u4-c2-rows/rev_c2.py'):
        r = subprocess.run([sys.executable, tool, '--fill', p], cwd=PROJ, capture_output=True, text=True)
        hits = [l[:150] for l in r.stdout.splitlines() if l.startswith(('BAD', 'MUST-FIX', 'REFUSED')) and ('NE-4' not in l or n == 'P3-c3-hold')]
        print('%-16s %-28s rc=%d %s' % (n, os.path.basename(tool), r.returncode, hits[:3]), flush=True)
