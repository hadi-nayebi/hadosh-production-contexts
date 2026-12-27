"""Known-bad fills: drop one row's write entries at a time (and hostile shapes); check_c2.py must exit 1 (bad row) or 2 (refused).
cwd PROJ: render-slot/cpulock --job U4-C2-ROWS -- nice -n 15 python3 work/u4-c2-rows/probe_c2.py | tee work/u4-c2-rows/probes.log"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2lib as L
D = os.path.join(L.PROJ, 'work/u4-c2-rows/probes'); os.makedirs(D, exist_ok=True)
fill = L.J(L.FILL)
cases = {}
for row in ('SO-2', 'CF-4', 'BT-3', 'IMG', 'NE-3', 'NE-4', 'RD-C2C3'):
    f = dict(fill); f['entries'] = [e for e in fill['entries'] if not (e['row'] == row and e['op'] != 'assert')]
    cases['drop-' + row] = (f, 1)
f = dict(fill); f['entries'] = [e for e in fill['entries'] if e['op'] != 'requirement']; cases['drop-owners'] = (f, 1)
cases['empty-entries'] = (dict(fill, entries=[]), 2)
cases['malformed-op'] = (dict(fill, entries=[dict(fill['entries'][0], op='merge')]), 2)
cases['no-target'] = (dict(fill, entries=[dict(fill['entries'][0], target=None)]), 2)
allok = True
for name, (f, want) in cases.items():
    p = os.path.join(D, name + '.json'); json.dump(f, open(p, 'w'))
    r = subprocess.run([sys.executable, 'work/u4-c2-rows/check_c2.py', '--fill', p], cwd=L.PROJ, capture_output=True, text=True)
    bad = [l[:110] for l in r.stdout.splitlines() if l.startswith(('BAD', 'REFUSED'))]
    ok = r.returncode == want; allok &= ok
    print('%-4s %-15s rc=%d want=%d %s' % ('OK' if ok else 'MISS', name, r.returncode, want, bad[:3]), flush=True)
p = os.path.join(D, 'missing.json')
r = subprocess.run([sys.executable, 'work/u4-c2-rows/check_c2.py', '--fill', p + '.absent'], cwd=L.PROJ, capture_output=True, text=True)
print('%-4s missing-file    rc=%d want=2 %s' % ('OK' if r.returncode == 2 else 'MISS', r.returncode, r.stdout.strip()[:100]))
allok &= r.returncode == 2
print('PROBES ALL OK' if allok else 'PROBES MISSED'); sys.exit(0 if allok else 1)
