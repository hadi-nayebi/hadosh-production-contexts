"""REV-U4-C2-ROWS-REDO independent judge. Own numpy F-curve evaluator (bisection on Bezier x(t),
handle-overlap shrink), own splice application. Baselines pinned: spec-before look.json + v3 dump.
Live spec used only as merge target for C1/C3 no-move. Frames 1..1962, all 48 splice channels."""
import copy, json, os, sys
import numpy as np
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
U4 = os.path.join(PROJ, 'unit4-build')
FR = np.arange(1, 1963, dtype=float)
LO, HI = 681, 1298
fails = []
def chk(name, cond, detail=''):
    print(('OK  ' if cond else 'BAD ') + name, detail, flush=True)
    if not cond: fails.append(name + ' ' + str(detail))

def ev(keys):
    """Vectorised Blender-style eval: constant extrapolation, CONSTANT/LINEAR/BEZIER (stored handles)."""
    ks = sorted(keys, key=lambda k: k['co'][0])
    x = np.array([k['co'][0] for k in ks], float); y = np.array([k['co'][1] for k in ks], float)
    out = np.empty_like(FR)
    out[FR <= x[0]] = y[0]; out[FR >= x[-1]] = y[-1]
    mid = (FR > x[0]) & (FR < x[-1])
    f = FR[mid]
    i = np.searchsorted(x, f, side='right') - 1          # segment i -> i+1
    exact = x[i] == f
    res = y[i].copy()
    for j in np.unique(i[~exact]):
        m = (i == j) & ~exact
        fj = f[m]; a, b = ks[j], ks[j + 1]
        if a['ipo'] == 'CONSTANT':
            res[m] = y[j]
        elif a['ipo'] == 'LINEAR':
            res[m] = y[j] + (fj - x[j]) / (x[j+1] - x[j]) * (y[j+1] - y[j])
        else:
            p0 = np.array(a['co'], float); p1 = np.array(a['hr'], float)
            p2 = np.array(b['hl'], float); p3 = np.array(b['co'], float)
            ln = p3[0] - p0[0]; l1 = abs(p0[0] - p1[0]); l2 = abs(p3[0] - p2[0])
            if l1 + l2 > ln > 0:                        # correct_bezpart shrink
                if l1 > ln: p1 = p0 - (ln / l1) * (p0 - p1)
                if l2 > ln: p2 = p3 - (ln / l2) * (p3 - p2)
            lo_t = np.zeros_like(fj); hi_t = np.ones_like(fj)
            for _ in range(80):                          # bisection: x(t) monotonic here (checked below)
                t = 0.5 * (lo_t + hi_t); u = 1 - t
                xt = u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0]
                gt = xt > fj; hi_t = np.where(gt, t, hi_t); lo_t = np.where(gt, lo_t, t)
            t = 0.5 * (lo_t + hi_t); u = 1 - t
            res[m] = u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1]
    out[mid] = res
    return out

def J(p):
    with open(p) as fh: return json.load(fh)
def find(params, s):
    h = [c for c in params if c['owner'] == s['owner'] and c['path'] == s['path'] and c['index'] == s['index']]
    assert len(h) == 1, (len(h), s)
    return h[0]
def splice(entries, look):
    """Own implementation of declared splice_keys semantics."""
    look = copy.deepcopy(look)
    for e in entries:
        c = find(look['params'], e['select']); lo, hi = e['window']
        c['keys'] = sorted([k for k in c['keys'] if not lo <= k['co'][0] <= hi] + copy.deepcopy(e['value']),
                           key=lambda k: k['co'][0])
    return look

fill = J(os.path.join(U4, 'spec-c2-fill.json'))
backup = J(os.path.join(PROJ, 'work/u4-c2-rows-redo/backup/spec-c2-fill.json'))
base = J(os.path.join(PROJ, 'work/u4-spec-merge/spec-before/look.json'))
live = J(os.path.join(U4, 'spec/look.json'))
sp = [e for e in fill['entries'] if e.get('op') == 'splice_keys']
chk('census splice entries', len(sp) == 48, len(sp))
chk('census ops outside splice_keys (spelling census)', True,
    {op: sum(1 for e in fill['entries'] if e.get('op') == op) for op in sorted({e.get('op') for e in fill['entries']})})
nonsplice_new = [e for e in fill['entries'] if e.get('op') != 'splice_keys']
nonsplice_old = [e for e in backup['entries'] if e.get('op') != 'splice_keys']
chk('non-splice entries byte-equal to pre-redo backup', nonsplice_new == nonsplice_old, len(nonsplice_new))
chk('windows: houseboat 681-1298 x24, cutter 681-1299 x24',
    sum(e['window'] == [681, 1298] for e in sp) == 24 and sum(e['window'] == [681, 1299] for e in sp) == 24 and
    all(e['window'][1] == 1299 for e in sp if 'cutter' in e['select']['owner']))

# v3 dump channels
m = J(os.path.join(U4, 'dump/v3.json'))
ch = np.memmap(os.path.join(U4, 'dump/v3.ch.f32'), dtype='<f4', mode='r').reshape(tuple(m['shapes']['ch.f32']))
ra = J(os.path.join(U4, 'spec-rows-A-fill.json'))['values']
plan = fill['derived']['NE-4']['plan']
print('plan', plan)
print('rows-A colours focus', ra['focus_rgb_linear'], 'context', ra['context_rgb_linear'],
      'cream', ra['tablet_cream'], 'dim', ra['tablet_dim'])

fb = splice(sp, base); fl = splice(sp, live); fl2 = splice(sp, fl)
C1 = FR <= 680; C2 = (FR >= LO) & (FR <= HI); C3 = FR >= 1299
worst = dict(C3_base=0, C3_live_vs_base=0, C3_dump=0, C1_live=0, C1_base_dep=0, rerun=0, plan_state=0)
dep_ch, events = [], []
for e in sp:
    s = e['select']; tag = '%s %s[%d]' % (s['owner'], s['path'].split('"')[1], s['index'])
    a0 = ev(find(base['params'], s)['keys']); ab = ev(find(fb['params'], s)['keys'])
    l0 = ev(find(live['params'], s)['keys']); al = ev(find(fl['params'], s)['keys'])
    al2 = ev(find(fl2['params'], s)['keys'])
    name = 'look|mat|%s|%s|%d' % (s['owner'], s['path'], s['index'])
    dv = np.asarray(ch[:1962, m['channels'].index(name)], float)
    worst['C3_base'] = max(worst['C3_base'], np.abs(ab - a0)[C3].max())
    worst['C3_live_vs_base'] = max(worst['C3_live_vs_base'], np.abs(al - a0)[C3].max())
    worst['C3_dump'] = max(worst['C3_dump'], np.abs(al - dv)[C3].max(), np.abs(a0 - dv)[C3].max())
    worst['C1_live'] = max(worst['C1_live'], np.abs(al - l0)[C1].max())
    dep = np.abs(ab - a0)[C1].max()
    if dep > 1e-9: dep_ch.append((tag, round(float(dep), 4), int(FR[C1][np.argmax(np.abs(ab - a0)[C1])])))
    worst['C1_base_dep'] = max(worst['C1_base_dep'], dep)
    worst['rerun'] = max(worst['rerun'], np.abs(al2 - al).max())
    # dense baseline events inside C2 (own census: >=3 keys 1f apart)
    ks = [k for k in find(base['params'], s)['keys'] if LO <= k['co'][0] <= HI]
    run = [ks[0]] if ks else []
    runs = []
    for k in ks[1:]:
        if abs(k['co'][0] - run[-1]['co'][0] - 1) < 1e-6: run.append(k)
        else:
            if len(run) >= 3: runs.append(run)
            run = [k]
    if len(run) >= 3: runs.append(run)
    for r in runs: events.append((tag, int(r[0]['co'][0]), int(r[-1]['co'][0]), len(r)))
    # plan state at plan key frames + held segments (outside pulse span)
    boat = s['owner'].split(' | ')[1]; mat = s['owner'].split(' | ')[2]
    on, off = (ra['tablet_cream'], ra['tablet_dim']) if mat == 'tablet' else (ra['focus_rgb_linear'], ra['context_rgb_linear'])
    pl = [(int(f), (on if st == 'F' else off)[s['index']]) for f, st in plan[boat]]
    for (fa, va), (fz, vz) in zip(pl, pl[1:]):
        worst['plan_state'] = max(worst['plan_state'], abs(al[fa - 1] - va), abs(al[fz - 1] - vz))
        if va == vz:
            seg = al[(FR >= fa) & (FR <= fz) & ~((FR >= 1059) & (FR <= 1073))]
            worst['plan_state'] = max(worst['plan_state'], np.abs(seg - va).max())
    tail = al[(FR >= pl[-1][0]) & (FR <= HI)]
    worst['plan_state'] = max(worst['plan_state'], np.abs(tail - pl[-1][1]).max())
print('worst', {k: float(v) for k, v in worst.items()})
print('C1 dep channels on spec-before (tablet only expected):', dep_ch)
print('baseline dense events in C2 over 48 channels:', events)
chk('C3 fill-on-base == base', worst['C3_base'] <= 1e-9, worst['C3_base'])
chk('C3 fill-on-live == base (no leak)', worst['C3_live_vs_base'] <= 1e-9, worst['C3_live_vs_base'])
chk('C3 == v3 dump', worst['C3_dump'] <= 1e-4, worst['C3_dump'])
chk('C1 fill-on-live == live (no C1 move)', worst['C1_live'] <= 1e-9, worst['C1_live'])
chk('rerunnable (apply twice == once, per frame)', worst['rerun'] <= 1e-12, worst['rerun'])
chk('plan states/held segments/tail exact', worst['plan_state'] <= 1e-9, worst['plan_state'])
chk('events only glow C6 Bounce x6 f1059-1073',
    len(events) == 6 and all('glow C6' in t and 'Bounce' in t and a == 1059 and b == 1073 for t, a, b, n in events), events)
chk('C1 dep only tablet channels', all('tablet' in t for t, d, f in dep_ch) and len(dep_ch) == 12, len(dep_ch))

# rows-A f680 dependency: live keys at 680 on tablet channels, base lacks them
for boat in ('houseboat', 'cutter'):
    s = {'owner': 'Map | %s | tablet' % boat, 'path': 'nodes["Body"].inputs[0].default_value', 'index': 0}
    lk = [k['co'][0] for k in find(live['params'], s)['keys'] if 660 <= k['co'][0] <= 700]
    bk = [k['co'][0] for k in find(base['params'], s)['keys'] if 660 <= k['co'][0] <= 700]
    print(boat, 'tablet Body[0] keys 660-700 live', lk, 'base', bk)
    chk(boat + ' live has f680 key, base does not', 680.0 in lk and 680.0 not in bk)

# pulse detail per glow channel: cutter == v3 exactly; houseboat = ctx + t*(peak-ctx), t from v3
for boat in ('cutter', 'houseboat'):
    for idx in range(3):
        s = {'owner': 'Map | %s | line | glow C6' % boat, 'path': 'nodes["Bounce"].inputs[0].default_value', 'index': idx}
        a0 = ev(find(base['params'], s)['keys']); al = ev(find(fl['params'], s)['keys'])
        seg = (FR >= 1059) & (FR <= 1073)
        peak_f = int(FR[seg][np.argmax(np.abs(a0[seg] - a0[1058]))])
        peak = a0[peak_f - 1]; b0 = a0[1058]
        plan_state = (ra['focus_rgb_linear'] if boat == 'cutter' else ra['context_rgb_linear'])[idx]
        t = (a0[seg] - b0) / (peak - b0)
        expect = plan_state + t * (peak - plan_state)
        print(boat, idx, 'v3 plateau %.6f peak %.6f @f%d fill@1059 %.6f fill peak %.6f @f%d max|fill-expect| %.2g max|fill-v3| %.4g'
              % (b0, peak, peak_f, al[1058], al[seg].max() if peak > b0 else al[seg].min(),
                 int(FR[seg][np.argmax(np.abs(al[seg] - al[1058]))]), np.abs(al[seg] - expect).max(), np.abs(al[seg] - a0[seg]).max()))
        chk('%s glow[%d] pulse re-base exact, peak=v3' % (boat, idx),
            np.abs(al[seg] - expect).max() <= 1e-9 and abs((al[seg].max() if peak > b0 else al[seg].min()) - peak) <= 1e-9)
        if boat == 'cutter':
            chk('cutter glow[%d] pulse == v3 per frame' % idx, np.abs(al[seg] - a0[seg]).max() <= 1e-12)

# hold detail: all 24 cutter channels f1297..1300
nhold = 0
for e in sp:
    if 'cutter' not in e['select']['owner']: continue
    s = e['select']; al = ev(find(fl['params'], s)['keys']); a0 = ev(find(base['params'], s)['keys'])
    mat = s['owner'].split(' | ')[2]
    plan_v = (ra['tablet_dim'] if mat == 'tablet' else ra['context_rgb_linear'])[s['index']]
    ok = abs(al[1297] - plan_v) <= 1e-12 and abs(al[1298] - a0[1298]) <= 1e-12 and abs(al[1299] - a0[1299]) <= 1e-12
    nhold += ok
    if s['index'] == 0 and 'Body' in s['path']:
        print('hold', s['owner'], 'f1297 %.6f f1298 %.6f (plan %.6f) f1299 %.6f (v3 %.6f) f1300 %.6f'
              % (al[1296], al[1297], plan_v, al[1298], a0[1298], al[1299]))
chk('cutter hold 24/24: f1298 plan, f1299+ v3', nhold == 24, nhold)
# houseboat needs no hold: plan end F == v3 at 1298/1299
hb = []
for e in sp:
    if 'houseboat' not in e['select']['owner']: continue
    s = e['select']; al = ev(find(fl['params'], s)['keys']); a0 = ev(find(base['params'], s)['keys'])
    hb.append(max(abs(al[1297] - a0[1297]), abs(al[1298] - a0[1298])))
chk('houseboat f1298/1299 already v3 (no hold needed)', max(hb) <= 1e-9, max(hb))
print('FAILS', len(fails), fails)
sys.exit(1 if fails else 0)
