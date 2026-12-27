"""Print the README's derived numbers from the stored fill (unit4-build/spec-c2-fill.json) and the spec it overlays,
so every count in work/u4-c2-rows/README.md binds to a stored command/log. cwd PROJ:
  python3 work/u4-c2-rows/facts_c2.py > work/u4-c2-rows/facts.log"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2lib as L
fill = L.J(L.FILL); d = fill['derived']; E = fill['entries']; sp = L.load_specs()
def ent(row, op, sel=None):
    return [e for e in E if e['row'] == row and e['op'] == op and (sel is None or all(e['select'].get(k) == v for k, v in sel.items()))]
lo, hi = L.C2
print('chunk %d–%d on the %d basis' % (lo, hi, len(L.dump('v3')[2])))
so = ent('SO-2', 'replace_channel')[0]['value']['keys']
print('SO-2 grow f%d→%d' % (so[0]['co'][0], so[1]['co'][0]))
r = ent('SO-2', 'replace_runs')[0]
print('SO-2 runs [[%d,%d]] was %d–%d shift +%d' % (r['value'][0][0], r['value'][0][1], r['was'][0][0], r['was'][0][1], r['value'][0][0] - r['was'][0][0] + 0))
print('v3 viewfinder drawn %d–%d, B040 onset %d: early by %d frames (+%d)' % (r['was'][0][0], r['was'][0][1], d['SO-2']['b040_onset'], d['SO-2']['b040_onset'] - r['was'][0][0], d['SO-2']['b040_onset'] - r['was'][0][0]))
cf = ent('CF-4', 'add_difference')[0]['value']; print('CF-4 span', cf['span'].replace('-', '–'))
F = d['SO-2']['flash_full']; print('VP-3 (%d−1)·1600+3243 = %d' % (F, (F - 1) * 1600 + 3243))
p = d['print']; print('print loc %.6f %.6f %.6f rot %.6f K ×%.5f' % (p['loc'][0], p['loc'][1], p['loc'][2], p['rot_euler'][0], sp['anim.json'] and
      [c for c in sp['anim.json']['channels'] if c['owner'] == 'B040 | Photograph' and c['path'] == 'scale' and c['index'] == 0][0]['keys'][1]['co'][1]))
print('print loc', ' '.join('%.6f' % x for x in p['loc']).replace('-', '−'))
old = [c for c in sp['anim.json']['channels'] if c['owner'] == 'B040 | Photograph' and c['path'] == 'scale' and c['index'] == 0][0]['keys']
new = ent('BT-3', 'replace_channel')[0]['value']['keys']
print('BT-3 grow end %d→%d; new end key %d' % (old[1]['co'][0], new[1]['co'][0], new[1]['co'][0]))
t = d['IMG']['table']; clear = [f for f, c in t if c == 0 and f < 701]
print('IMG blades clear %d–%d' % (clear[0], clear[-1]))
print('images B033→B040-exposure-{draft,final}.png' if sp['photo.json']['images']['draft'].startswith('B033') else 'images already B040')
n3 = ent('NE-3', 'add_difference')[0]['value']; print('NE-3 span', n3['span'].replace('-', '–'))
print('NE-4 ramp', [e for e in E if e['row'] == 'NE-4'][0]['reason'].split('ramp ')[1].split(' f')[0], 'frames')
for o, pth, i, n0, n1, err in d['RD-C2C3']:
    print('RD-C2C3 %s %s[%d] %d→%d' % (o, pth, i, n0, n1))
pa = [e for e in E if e['row'] == 'PA-3'][0]['value']['requirement']; print('PA-3 window', pa.split('dump at ')[1].split(' ')[0].replace('-', '–'))
print('requirement rows', len(ent('IMG', 'requirement') + ent('NE-4', 'requirement') + ent('NE-6', 'requirement') + ent('PA-3', 'requirement') + ent('ROUNDTRIP', 'requirement') + ent('U4-G11-PATROL', 'requirement')))
# ---- row census: every C2 row of gen-inputs-decisions.json has at least one fill entry and one check_c2 check
gi = L.J(os.path.join(L.U4, 'gen-inputs-decisions.json'))['items']
c2 = [i['id'] for i in gi if i.get('chunk') == 'C2']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_c2 as CK
checked = {n.split(' ')[0].split('/')[0] for n, _, _ in CK.CHECKS}
rows = {e['row'] for e in E}
judged = [r for r in c2 if r in rows and r in checked]
print('ROW CENSUS source C2 rows', len(c2), 'judged (fill entry + check)', len(judged), 'named unjudged', len(c2) - len(judged), [r for r in c2 if r not in judged])
