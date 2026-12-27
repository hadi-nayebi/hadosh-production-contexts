"""Known-bad probes for check_splice_frames.judge (in-process, shared curve cache). A plant counts as caught only when a
failure names the planted channel AND the expected part (worker_build rule 9).
cwd PROJ: render-slot/cpulock --job U4-C2-ROWS-REDO -- nice -n 15 python3 work/u4-c2-rows-redo/probe_splice.py"""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import check_splice_frames as C
L = C.L
PROJ = C.PROJ
good = L.J(L.FILL)
pre = L.J(os.path.join(HERE, 'backup/spec-c2-fill.json'))
p3 = L.J(os.path.join(PROJ, 'work/rev-u4-c2-rows/P3-c3-hold.json'))

def ent(f, owner, node, idx):
    h = [e for e in f['entries'] if e['op'] == 'splice_keys' and e['select']['owner'] == owner
         and '"%s"' % node in e['select']['path'] and e['select']['index'] == idx]
    assert len(h) == 1; return h[0]

cases = []   # (name, fill, [(channel tag substring, part)], expect 'fail'|'refuse')
cases.append(('K1 pre-redo fill (U4-C2-ROWS as reviewed)', pre,
              [('Map | houseboat | line | glow C6 Bounce[0]', '(D)'), ('Map | cutter | line | glow C6 Bounce[0]', '(D)'),
               ('Map | cutter | edge Body[0]', '(A)'), ('Map | cutter | tablet Bounce[2]', '(C)')], 'fail'))
cases.append(('K2 reviewer plant P3-c3-hold.json (pre-redo fill + cutter edge key f1290)', p3,
              [('Map | cutter | edge Body[0]', '(E)'), ('Map | cutter | edge Body[1]', '(A)')], 'fail'))
# P3 note: the planted key copies the old fill's focus key, so cutter edge Body[0] returns to v3's C3 focus (A holds there);
# it is caught inside C2 by (E) at the plant, and the unplanted cutter channels still leak into C3 (A)
f = copy.deepcopy(good); e = ent(f, 'Map | cutter | edge', 'Body', 0)
k = copy.deepcopy(e['value'][2]); k['co'][0] = 1290.0; k['hl'][0] = 1288.0; k['hr'][0] = 1292.0
e['value'] = sorted(e['value'] + [k], key=lambda x: x['co'][0])
cases.append(('K3 reviewer plant shape on the redone fill: extra cutter edge Body[0] focus key f1290', f,
              [('Map | cutter | edge Body[0]', '(E)')], 'fail'))
f = copy.deepcopy(good); e = ent(f, 'Map | cutter | tablet', 'Bounce', 1); e['value'] = [x for x in e['value'] if x['co'][0] != 1299.0]
cases.append(('K4 hold key f1299 dropped on cutter tablet Bounce[1]', f, [('Map | cutter | tablet Bounce[1]', '(A)')], 'fail'))
f = copy.deepcopy(good); e = ent(f, 'Map | houseboat | line | glow C6', 'Bounce', 0)
for x in e['value']:
    if x['co'][0] == 1065.0: x['co'][1] *= 0.9
cases.append(('K5 houseboat glow Bounce[0] pulse peak f1065 x0.9', f, [('Map | houseboat | line | glow C6 Bounce[0]', '(D)')], 'fail'))
f = copy.deepcopy(good); e = ent(f, 'Map | cutter | line | glow C6', 'Bounce', 2)
e['value'] = [x for x in e['value'] if not (1059 <= x['co'][0] <= 1073)]
cases.append(('K6 pulse keys removed on cutter glow Bounce[2] (the original must-fix 1)', f, [('Map | cutter | line | glow C6 Bounce[2]', '(D)')], 'fail'))
f = copy.deepcopy(good); e = ent(f, 'Map | cutter | line', 'Body', 1); e['window'] = [681, 1298]
cases.append(('K7 window left at 681-1298 while keying f1299 (merge not rerunnable)', f, [('Map | cutter | line Body[1]', '(F)')], 'fail'))
f = copy.deepcopy(good); e = ent(f, 'Map | houseboat | edge', 'Bounce', 0)
for x in e['value']:
    if x['co'][0] == 1011.0: x['co'][0] = 1031.0; x['hl'][0] += 20; x['hr'][0] += 20
cases.append(('K8 houseboat edge Bounce[0] return ramp key moved 1011->1031 (off plan)', f, [('Map | houseboat | edge Bounce[0]', '(E)')], 'fail'))
cases.append(('H1 empty entries', dict(good, entries=[]), [], 'refuse'))
cases.append(('H2 no splice entries', dict(good, entries=[x for x in good['entries'] if x['op'] != 'splice_keys']), [], 'refuse'))
f = copy.deepcopy(good); ent(f, 'Map | cutter | edge', 'Body', 0)['window'] = None
cases.append(('H3 splice window null', f, [], 'refuse'))
f = copy.deepcopy(good); ent(f, 'Map | cutter | edge', 'Body', 0)['select']['owner'] = 'Map | cutter | edgeX'
cases.append(('H4 splice select names a param absent from look.json', f, [], 'refuse'))
f = copy.deepcopy(good); f['derived'] = {}
cases.append(('H5 derived.NE-4.plan missing', f, [], 'refuse'))

allok = True
r = C.judge(good, verbose=False)
print('%-4s %-92s failures %d' % ('OK' if not r else 'MISS', 'G0 redone fill passes', len(r))); allok &= not r
for name, fill, want, exp in cases:
    try:
        bad = C.judge(fill, verbose=False); got = 'fail' if bad else 'pass'; why = bad
    except (L.Refused, KeyError, TypeError) as ex:
        got, why = 'refuse', ['REFUSED %s' % ex]
    named = all(any(t in b and p in b for b in why) for t, p in want)
    ok = got == exp and named; allok &= ok
    print('%-4s %-92s %s (%d) %s' % ('OK' if ok else 'MISS', name, got, len(why), [w[:140] for w in why[:2]]), flush=True)
print('PROBES ALL OK' if allok else 'PROBES MISSED'); sys.exit(0 if allok else 1)
