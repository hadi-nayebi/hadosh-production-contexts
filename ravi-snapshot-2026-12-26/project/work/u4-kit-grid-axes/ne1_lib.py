"""U4-KIT-GRID-AXES (Dec 26 2026): Unit 4 decision NE-1 values + the pure checks that judge them.

NE-1 (unit4-build/GEN-INPUTS-DECISIONS.md): the size and history axes (kit grid principal lines + SIZE / EARLIER /
RECENT tags) stay drawn after the divisions leave (f93) while the narration is about them (through B043), pulse once
on 'size' and 'history' in B038, and leave by shrink before the B045 register builds.

Everything here is pure Python on the 1962-frame build basis. Word frames come from the same word alignment ROWS-A
used (work/u4-c1-rows-a/rows_a_lib.word_frames: locked word list re-anchored to the measured take onsets).
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, '..', '..'))
U4 = os.path.join(PROJ, 'unit4-build')
SPEC = os.path.join(U4, 'spec')
FILL = os.path.join(U4, 'spec-rows-NE1-fill.json')
sys.path.insert(0, os.path.join(PROJ, 'kit'))
sys.path.insert(0, os.path.join(PROJ, 'work', 'u4-c1-rows-a'))

GRID_NAME = 'Grid \u2022 size and history'
AXES_OBJ = 'Origin grid | %s | axes' % GRID_NAME
GRID_OBJ = 'Origin grid | %s' % GRID_NAME
# the tags (axis titles / end words) and their drawn children: they ride with the axis lines
TAGS = {'Tag | SIZE': ('Ink | SIZE', 'SIZE | enamel'),
        'Tag | EARLIER': ('Ink | EARLIER', 'EARLIER | enamel'),
        'Tag | RECENT': ('Ink | RECENT', 'RECENT | enamel')}
AXIS_EMPTIES = ('Size axis', 'History axis')
PULSE_WORD = {'Tag | SIZE': ('B038', 'size'), 'Tag | EARLIER': ('B038', 'history'), 'Tag | RECENT': ('B038', 'history')}

# ---- timing constants, each with its source
SHRINK = 14              # kit/motion.U1_SHRINK_FRAMES (Unit 1 FINAL shrink; the exit-shrink-14f family)
PULSE_UP = PULSE_DOWN = 14   # Unit 3 axis-tag pulse vocabulary (unit3-build/spec/anim.json Tag | SIZE 289/303/317)
PULSE_PEAK = 1.12        # same source: 1.0 -> 1.12 -> 1.0
PEAK_AFTER_WORD = 4      # kit/origin_grid.DEFAULT_PEAK_AFTER_WORD (grid pulse peaks 4 f after its word)
WORD_TOL = 15            # 'emphasis lands on its spoken word within ~0.5 s' (Unit 3 intended diff emphasis-on-word)
RETIME_STILL = (1290, 1294)   # PA-3: cut [1290,-3] needs stillness 1290..1294; the axis shrink must not fall inside
REGISTER_WORD = 1324     # SO-3: register builds on B045 'Move it this way' at f1324 (B045 take start)
DIVISIONS_LEAVE = 93     # GA-2: divisions last drawn f93 (grid leave 94)
EXIT_START = 1299        # chosen: first frame of chunk C3 (C2 ends 1298 with the axes steady); after B044's last
                         # word (f1270 'up?') in the B044->B045 pause; clear of 1290..1294; gone (hidden) at 1313,
                         # i.e. drawn f94-1312 exactly as declared in intended-differences axes-kept-past-f93
EXIT_END = EXIT_START + SHRINK   # 1313: scale 0 and hidden from here


def J(p):
    return json.load(open(p))


def word_frames():
    import rows_a_lib as R
    wf = R.word_frames(beats=('B038', 'B043', 'B044', 'B045'))
    return wf, R


def word(wf, R, beat, w):
    return R.word(wf, beat, w)


# ---- Blender-exact evaluation of spec F-curve keys (BEZIER with explicit handles / LINEAR / CONSTANT)
def _bez(p0, p1, p2, p3, t):
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3


def eval_keys(keys, f):
    if not keys:
        return None
    if f <= keys[0]['co'][0]:
        return keys[0]['co'][1]
    if f >= keys[-1]['co'][0]:
        return keys[-1]['co'][1]
    for a, b in zip(keys, keys[1:]):
        x0, y0 = a['co']; x3, y3 = b['co']
        if x0 <= f <= x3:
            ipo = a.get('ipo', 'BEZIER')
            if ipo == 'CONSTANT' or x3 == x0:
                return y0
            if ipo == 'LINEAR':
                return y0 + (y3 - y0) * (f - x0) / (x3 - x0)
            x1, y1 = a.get('hr', [x0 + (x3 - x0) / 3., y0]); x2, y2 = b.get('hl', [x3 - (x3 - x0) / 3., y3])
            x1 = min(max(x1, x0), x3); x2 = min(max(x2, x0), x3)      # Blender clamps handles inside the segment
            lo, hi = 0., 1.
            for _ in range(60):
                m = (lo + hi) / 2
                if _bez(x0, x1, x2, x3, m) < f: lo = m
                else: hi = m
            return _bez(y0, y1, y2, y3, (lo + hi) / 2)
    return keys[-1]['co'][1]


def flat_keys(pts):
    """Kit key style (grid_asset._key_fc / exits): BEZIER, FREE flat handles at 1/3 of each neighbouring gap."""
    out = []
    for i, (f, v) in enumerate(pts):
        dl = (f - pts[i - 1][0]) / 3. if i > 0 else 1.
        dr = (pts[i + 1][0] - f) / 3. if i + 1 < len(pts) else 1.
        out.append({'co': [float(f), float(v)], 'hl': [f - dl, float(v)], 'hr': [f + dr, float(v)],
                    'ipo': 'BEZIER', 'h1': 'FREE', 'h2': 'FREE'})
    return out


def tag_points(word_frame):
    pk = word_frame + PEAK_AFTER_WORD
    return [(pk - PULSE_UP, 1.0), (pk, PULSE_PEAK), (pk + PULSE_DOWN, 1.0), (EXIT_START, 1.0), (EXIT_END, 1e-05)]


# ---- spec access
def load_spec(spec_dir=SPEC):
    return {n: J(os.path.join(spec_dir, n)) for n in
            ('sets.json', 'anim.json', 'u4-hide-render.json', 'intended-differences.json', 'layout.json')}


def channel(spec, owner, path, index):
    hit = [c for c in spec['anim.json']['channels'] if (c.get('owner'), c.get('path'), c.get('index')) == (owner, path, index)]
    return hit[0] if len(hit) == 1 else None


def runs(spec, name):
    o = spec['u4-hide-render.json']['objects'].get(name)
    return None if o is None else o['runs']


def drawn(rr, f):
    return any(a <= f <= b for a, b in (rr or []))


# ---- fill application (reference semantics for the merge; the merge owns spec/ writes)
def apply_fill(spec, fill):
    s = copy.deepcopy(spec)
    for e in fill['entries']:
        op, tgt = e['op'], e['target']
        if op == 'set_grid_axes':
            ins = s['sets.json']['grid']['instance']
            assert ins.get('name') == e['select']['grid'], (e['row'], 'grid name', ins.get('name'))
            assert ins.get('axes') == e['was'], (e['row'], 'axes was', ins.get('axes'), e['was'])
            ins['axes'] = copy.deepcopy(e['value'])
        elif op == 'replace_channel':
            v = copy.deepcopy(e['value']); key = (v['owner'], v['path'], v['index'])
            sel = e['select']; assert key == (sel['owner'], sel['path'], sel['index']), e['row']
            hit = 0
            for l in ('channels', 'static'):
                keep = [c for c in s['anim.json'][l] if (c.get('owner'), c.get('path'), c.get('index')) != key]
                hit += len(s['anim.json'][l]) - len(keep); s['anim.json'][l] = keep
            assert hit in (0, 1), (e['row'], hit, key)
            s['anim.json']['channels'].append(v)
        elif op == 'replace_runs':
            o = s['u4-hide-render.json']['objects'][e['match']['object']]
            assert o['runs'] == e['was'], (e['row'], e['match'], o['runs'], e['was'])
            o['runs'] = copy.deepcopy(e['value'])
        elif op == 'set_replaced_by':
            rb = s['intended-differences.json']['replaced_by']
            assert rb.get(e['match']['v3']) == e['was'], (e['row'], e['match'], rb.get(e['match']['v3']))
            rb[e['match']['v3']] = copy.deepcopy(e['value'])
        elif op == 'set_difference_objects':
            d = [x for x in s['intended-differences.json']['differences'] if x.get('id') == e['match']['id']]
            assert len(d) == 1 and d[0]['objects'] == e['was'], (e['row'], e['match'])
            d[0]['objects'] = copy.deepcopy(e['value'])
        else:
            raise AssertionError(('unknown NE-1 fill op', op))
    return s


# ---- the NE-1 check (judges a spec; FAILs v3/current, PASSes spec+fill)
def check(spec, wf, R):
    """Returns (rows, fails). Each row: (name, ok, detail)."""
    import arrow_layer as AL, grid_asset as G
    rows = []
    def row(n, ok, d): rows.append((n, bool(ok), d))
    sets = spec['sets.json']
    ins = sets['grid']['instance']
    try:
        g = AL.plan_grid(sets)
        occ = AL._occurrence(g, AL.HUB_NAME, AL.GRID_ENV)
    except Exception as e:
        row('K0 grid plans with the kit', False, repr(e)[:300]); return rows, [r for r in rows if not r[1]]
    row('K0 grid plans with the kit', True, 'appear %d leave %d axes %r' % (occ.appear, occ.leave, occ.axes))
    row('Z0 grid z_axis stays false', ins.get('z_axis') is False and not occ.z_axis, 'z_axis %r' % ins.get('z_axis'))
    d = G.build_mesh_data()
    P = [i for i in range(len(d['verts'])) if d['principal'][i] >= .5]
    near = [i for i in P if abs(d['verts'][i][0]) + abs(d['verts'][i][1]) < .5]   # axis points near the hub
    def axes_max(f):
        return max(occ.drawn_alpha(f, d['fade'][i], 1., d['reveal'][i]) for i in near)
    ex0 = EXIT_START
    hold = [f for f in range(DIVISIONS_LEAVE + 1, ex0) if axes_max(f) < .5 * occ.level]
    row('A1 axis lines drawn f94..%d (kit drawn alpha >= half level near the hub)' % (ex0 - 1), not hold,
        'missing on %d frames, first %s' % (len(hold), hold[:3]))
    gone = [f for f in range(EXIT_END, 1963) if axes_max(f) > 1e-9]
    row('A2 axis lines gone from f%d' % EXIT_END, not gone, 'still drawn on %d frames, first %s' % (len(gone), gone[:3]))
    ok_exit = occ.axes is not None and occ.axes['exit'] == 'shrink' and occ.axes['clock0'] == ex0 \
        and occ.axes['leave'] == EXIT_END
    row('A3 axis lines leave by shrink %d->%d' % (ex0, EXIT_END), ok_exit, 'axes %r' % occ.axes)
    if occ.axes is not None:   # shrink = drawn length falls monotonically (centre-out mirror), no alpha dip first
        cnt = [sum(1 for i in P if occ.drawn_alpha(f, d['fade'][i], 1., d['reveal'][i]) > 1e-6)
               for f in range(ex0, EXIT_END + 1)]
        mono = all(b <= a for a, b in zip(cnt, cnt[1:])) and cnt[0] > 0 and cnt[-1] == 0
        alph = [occ.axes_alpha_at(f) for f in range(ex0, EXIT_END - 1)]
        row('A4 exit is a retraction (drawn point count %d -> 0 monotone, alpha held)' % cnt[0],
            mono and min(alph) >= occ.level - 1e-9, 'counts %s' % cnt)
    # non-principal lines (divisions) unchanged: still gone after the grid leave
    NP = [i for i in range(len(d['verts'])) if d['principal'][i] < .5][::25]
    div = [f for f in range(occ.leave, 1963, 7) if max(occ.drawn_alpha(f, d['fade'][i], 0., d['reveal'][i]) for i in NP) > 1e-9]
    row('D1 divisions still leave with the grid (f%d)' % occ.leave, not div, 'drawn at %s' % div[:3])
    # tags
    for t, kids in TAGS.items():
        beat, w = PULSE_WORD[t]; wfr = word(wf, R, beat, w)
        chans = [channel(spec, t, 'scale', i) for i in range(3)]
        if any(c is None for c in chans):
            row('T1 %s scale channels present' % t, False, 'missing'); continue
        sc = lambda f: min(eval_keys(c['keys'], f) for c in chans)
        rr = runs(spec, t)
        miss = [f for f in range(DIVISIONS_LEAVE + 1, ex0) if not (drawn(rr, f) and sc(f) >= .9)]
        row('T1 %s drawn at full size f94..%d' % (t, ex0 - 1), not miss, 'missing %d frames, first %s' % (len(miss), miss[:3]))
        kid = [k for k in kids if [f for f in range(DIVISIONS_LEAVE + 1, ex0, 5) if not drawn(runs(spec, k), f)]]
        row('T2 %s children drawn with it' % t, not kid, 'not drawn: %s' % kid)
        after = [f for f in range(EXIT_END, 1963) if drawn(rr, f) or any(drawn(runs(spec, k), f) for k in kids)]
        row('T3 %s and children hidden from f%d' % (t, EXIT_END), not after, 'drawn at %s' % after[:3])
        shrink = sc(ex0) >= .99 and sc(EXIT_END) <= 1e-4 and all(sc(f) >= sc(f + 1) - 1e-9 for f in range(ex0, EXIT_END))
        row('T4 %s shrinks %d->%d with the lines' % (t, ex0, EXIT_END), shrink, 'scale %.3f -> %.5f' % (sc(ex0), sc(EXIT_END)))
        win = range(wfr - WORD_TOL, wfr + WORD_TOL + 1)
        pk = max(win, key=sc)
        pulses = [f for f in range(DIVISIONS_LEAVE + 1, ex0) if sc(f) > 1.05]
        stray = [f for f in pulses if f not in win and abs(f - pk) > PULSE_UP + PULSE_DOWN]
        row('P1 %s pulses on %s %r (f%d): peak f%d scale %.3f, within +-%d f' % (t, beat, w, wfr, pk, sc(pk), WORD_TOL),
            sc(pk) >= 1.08 and abs(pk - wfr) <= WORD_TOL and not stray, 'stray pulse frames %s' % stray[:3])
    # story order: nothing appears earlier than it does today; no new entrance at all
    first_now = {}
    for n in list(TAGS) + [k for ks in TAGS.values() for k in ks]:
        rr = runs(spec, n); first_now[n] = rr[0][0] if rr else None
    late = {n: f for n, f in first_now.items() if f is None or f > 1}
    row('S1 story order: axis lines and tags only continue (drawn from f1, carried across the 3->4 join), '
        'nothing new appears', not late and occ.appear <= 1, 'first drawn %s, grid appear %d' % (late, occ.appear))
    # exit placement constraints, judged on the spec's own axes window (not on this module's constants)
    if occ.axes is None:
        row('X0 axes window declared', False, 'sets.grid.instance has no axes')
    else:
        a0, a1 = occ.axes['clock0'], occ.axes['leave']
        rs = set(range(RETIME_STILL[0], RETIME_STILL[1] + 1))
        row('X1 exit %d-%d clear of PA-3 stillness %d..%d' % (a0, a1, RETIME_STILL[0], RETIME_STILL[1]),
            not (rs & set(range(a0, a1 + 1))), '')
        row('X2 axes gone by the register build (f%d, SO-3)' % REGISTER_WORD, a1 <= REGISTER_WORD, 'leave %d' % a1)
        b044_last = wf['B044']['words'][-1][0]
        row('X3 exit starts after the last word about them (B044 last word f%d)' % b044_last, a0 > b044_last, 'start %d' % a0)
    return rows, [r for r in rows if not r[1]]
