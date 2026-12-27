"""REV-U4-C2-ROWS-REDO own plants vs builder check_splice_frames.judge (not builder's probe set)."""
import copy, json, math, os, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows-redo'))
sys.path.insert(0, os.path.join(PROJ, 'work/u4-c2-rows'))
import check_splice_frames as CSF
import c2lib as L
fill = json.load(open(os.path.join(PROJ, 'unit4-build/spec-c2-fill.json')))

def entry(f, owner_part, node, idx=0):
    return [e for e in f['entries'] if e.get('op') == 'splice_keys' and owner_part in e['select']['owner']
            and node in e['select']['path'] and e['select']['index'] == idx][0]

def run(name, f, expect_fail=True):
    try:
        bad = CSF.judge(f, verbose=False)
        got = 'fail %d: %s' % (len(bad), bad[:2]) if bad else 'PASS'
        ok = bool(bad) == expect_fail
    except Exception as ex:
        got = 'refused %r' % (ex,); ok = expect_fail
    print(('OK  ' if ok else 'BAD ') + name, '->', got, flush=True)
    return ok

results = []
results.append(run('P0 redone fill passes', copy.deepcopy(fill), expect_fail=False))

f = copy.deepcopy(fill)  # P1 pulse shifted +3f on houseboat glow Bounce[0] (timing plant, not in builder probes)
e = entry(f, 'houseboat | line | glow', 'Bounce')
for k in e['value']:
    if 1059 <= k['co'][0] <= 1073:
        k['co'][0] += 3; k['hl'][0] += 3; k['hr'][0] += 3
e['value'].sort(key=lambda k: k['co'][0])
results.append(run('P1 pulse shifted +3f houseboat glow Bounce[0]', f))

f = copy.deepcopy(fill)  # P2 drop f1298 CONSTANT hold key (keep f1299) on cutter edge Body[0]
e = entry(f, 'cutter | edge', 'Body')
e['value'] = [k for k in e['value'] if k['co'][0] != 1298]
results.append(run('P2 dropped f1298 hold key cutter edge Body[0]', f))

f = copy.deepcopy(fill)  # P3 stray key f1250 on houseboat tablet Body[0] (tail)
e = entry(f, 'houseboat | tablet', 'Body')
e['value'].append({'co': [1250.0, 0.2], 'hl': [1249.0, 0.2], 'hr': [1251.0, 0.2],
                   'ipo': 'CONSTANT', 'h1': 'FREE', 'h2': 'FREE'})
e['value'].sort(key=lambda k: k['co'][0])
results.append(run('P3 stray key f1250 houseboat tablet Body[0]', f))

f = copy.deepcopy(fill)  # P4 NaN pulse peak value
e = entry(f, 'cutter | line | glow', 'Bounce')
for k in e['value']:
    if k['co'][0] == 1064: k['co'][1] = float('nan')
results.append(run('P4 NaN pulse peak cutter glow Bounce[0]', f))

f = copy.deepcopy(fill)  # P5 unseen spelling: op typo carrying a C3-changing key
e = copy.deepcopy(entry(f, 'cutter | edge', 'Body'))
e['op'] = 'splice-keys'
for k in e['value']:
    if k['co'][0] == 1299: k['co'][1] = 9.9
f['entries'].append(e)
bad = CSF.judge(f, verbose=False)
print('P5 op typo splice-keys -> judge failures', len(bad), '(judge ignores unknown op)')
try:
    L.apply([e], {'look.json': L.spec('look.json')})
    print('BAD P5 consumer c2lib.apply accepted unknown op'); results.append(False)
except L.Refused as ex:
    print('OK  P5 consumer c2lib.apply refuses by name:', ex); results.append(True)

f = copy.deepcopy(fill)  # P6 duplicate splice entry, second one bad (double-write shape)
e = copy.deepcopy(entry(f, 'houseboat | edge', 'Body'))
for k in e['value']:
    if k['co'][0] == 1011: k['co'][1] += 0.3
f['entries'].append(e)
results.append(run('P6 duplicate splice entry with moved plan key', f))

print('PLANTS', 'ALL OK' if all(results) else 'FAILURES', results)
sys.exit(0 if all(results) else 1)
