#!/usr/bin/env python3
"""U2-FADES-KIT plain-Python check of the one-view-layer fade mechanism (DISSOLVE-METHOD.md C1-C7). No Blender.

  python3 unit2-build/check_fades.py FIX1.json GEN.json SPEC.json      -> exit 0 PASS, 1 FAIL (every failure printed)
  python3 unit2-build/check_fades.py --selftest                        -> reference pass + each known-bad fails its check

Inputs (JSON, extracted from the INV-U2-DUMP inventory/eval dumps; field names fixed here):
  FIX1: {"frames":[1,N], "objects": {name: {"dissolves":[first,last,enter,...], "parent": name|null,
         "measured": [{"first":a, "last":b, "kind":"exit"|"enter", "alpha":[opacity at a..b], "levels":[a0,a1]}]}}}
         (measured = the EVALUATED FIX1 object-colour alpha per span frame, written by export_fades_input.py fix1;
          a faded object without its measured curve FAILS C2 - never compared to an assumed formula)
  GEN:  {"frames":[1,N],
         "view_layers":[{"name":str,"use":bool}], "compositor_mix": bool,
         "objects": {name: {"fade": {"<frame>": v}  (EVALUATED effective sz_fade; frames absent = 0),
                            "hidden": [[frame, 0|1], ...]  (EVALUATED effective render presence transitions, 1 hidden),
                            "hide_viewport_keyed": bool, "sz_fade_keys": [[f, v], ...]  (keys on the object itself),
                            "driven_from": name|null, "instanced_by": name|null, "materials": [mat, ...],
                            "bbox": {"<frame>": [x0, y0, x1, y1, depth]}  (camera-projected, span frames only)}},
         "presence_curves": {carrier: {"interp": ["CONSTANT", ...]}},
         "materials": {mat: {"reads_sz_fade": bool, "add_zero": bool}}}
  SPEC: unit2-build/spec/fades.json (schema sz-fades/1, kit/fades.check_spec).
Opacity = 1 - fade. C2 reference = FIX1's MEASURED per-frame opacity (U2-FADES-C2-MEASURED, after REV-U2-FADES: the
shipped Unit 2 was drawn by the fast renderer from auto-clamped colour-alpha keys, not the compositor smoothstep).
Partial-amplitude measured fades (levels not 1<->0) FAIL C2: not modelled, decided in U2-DISSOLVE.
C7 is a look FLAG (stacked layers that show through during a per-surface fade), never a failure.
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'kit'))
import fades as F   # plain-Python part only (bpy is imported lazily there)
import drawn_opacity as DO  # the one drawn-opacity model (KIT-DRAWN-OPACITY)

TOL = 0.01


def _members(g, fix1_objs, gen_objs):
    if g['members'] != 'children_recursive':
        return list(g['members'])
    par = {n: o.get('parent') for n, o in fix1_objs.items()}
    out = [g['control']]                     # children_recursive = the control itself + every descendant
    for n in set(par) | set(gen_objs):
        q = par.get(n)
        while q is not None:
            if q == g['control']:
                out.append(n); break
            q = par.get(q)
    return sorted(out)


def _hidden_at(trans, f):
    v = None
    for fr, h in sorted(trans or []):
        if fr <= f:
            v = h
        elif v is None:
            v = h            # CONSTANT back-extrapolation of the first key
    return 0 if v is None else int(v)


def _fade(o, f):
    return float((o.get('fade') or {}).get(str(f), 0.0))


def check(fix1, gen, spec):
    fails = {k: [] for k in ('SPEC', 'C1', 'C2', 'C3', 'C4', 'C5', 'C6')}
    flags = []
    fails['SPEC'] = F.check_spec(spec)
    fo, go = fix1['objects'], gen['objects']
    f0, f1 = gen.get('frames', fix1.get('frames', [1, 1]))
    groups = spec.get('groups', [])
    mem = {g['id']: _members(g, fo, go) for g in groups}
    # ---- C1 coverage: each (object, FIX1 event) maps to exactly one group; no group member FIX1 never faded so
    want = {(n, e) for n, o in fo.items() for e in F.events_from(o.get('dissolves', []))}
    got = {}
    for g in groups:
        e = (g['first'], g['last'], g['kind'])
        for n in mem[g['id']]:
            got.setdefault((n, e), []).append(g)
    for k in sorted(want):
        if len(got.get(k, [])) != 1:
            fails['C1'].append('%s event %s in %d groups (need exactly 1)' % (k[0], k[1], len(got.get(k, []))))
    for k, gs in sorted(got.items(), key=lambda x: str(x[0])):
        if k not in want:
            fails['C1'].append('%s in group %s but FIX1 never faded it with %s' % (k[0], gs[0]['id'], k[1]))
    for k, gs in got.items():
        n = k[0]; o = go.get(n)
        if o is None:
            fails['C1'].append('%s missing in GEN' % n); continue
        c = gs[0]['control']
        if n != c and c not in (o.get('driven_from'), o.get('instanced_by')):
            fails['C1'].append('%s not driven/instanced by its control %s' % (n, c))
    # ---- C2 curve: inside spans opacity == FIX1's MEASURED opacity within TOL; outside spans, when shown, fade 0
    for n, o in fo.items():
        ev = F.events_from(o.get('dissolves', []))
        g = go.get(n)
        if not ev or g is None:
            continue
        bad = []
        for a, b, kind in ev:
            ref = F.measured_of(o, (a, b, kind))
            if ref is None or len(ref) != b - a + 1:
                fails['C2'].append('%s event %s: no measured FIX1 curve of %d frames (export with export_fades_input fix1)'
                                   % (n, (a, b, kind), b - a + 1)); continue
            try:
                F.normalise_measured(ref, kind)
            except AssertionError as e:
                fails['C2'].append('%s event %s: %s' % (n, (a, b, kind), e.args[0])); continue
            for f in range(a, b + 1):
                r = float(ref[f - a])
                try:
                    op = DO.drawn_opacity(
                        {'name': n, 'pres': 0 if _hidden_at(g.get('hidden'), f) else 1,
                         'scale_fraction': 1.0, 'sz_fade': _fade(g, f)}, f)
                except DO.DrawnOpacityError as e:
                    fails['C2'].append(str(e)); continue
                if abs(op - r) > TOL:
                    bad.append((f, round(op, 4), round(r, 4)))
        if bad:
            fails['C2'].append('%s opacity off FIX1 curve on %d frames, e.g. %s' % (n, len(bad), bad[:4]))
    for n, g in go.items():
        spans = F.events_from(fo.get(n, {}).get('dissolves', []))
        outside = [f for f in map(int, (g.get('fade') or {})) if _fade(g, f) > 1e-6 and not _hidden_at(g.get('hidden'), f)
                   and not any(a <= f <= b for a, b, _ in spans)]
        if outside:
            fails['C2'].append('%s shown with fade>0 outside its spans at %s' % (n, sorted(outside)[:4]))
    # ---- C3 presence
    for c, pc in gen.get('presence_curves', {}).items():
        if any(i != 'CONSTANT' for i in pc.get('interp', [])):
            fails['C3'].append('%s hide_render keys not all CONSTANT: %s' % (c, sorted(set(pc['interp']))))
    for n, g in go.items():
        if g.get('hide_viewport_keyed'):
            fails['C3'].append('%s keys hide_viewport (presence is hide_render only)' % n)
    for n, o in fo.items():
        g = go.get(n)
        ev = sorted(F.events_from(o.get('dissolves', [])))
        if g is None:
            continue
        for i, (a, b, kind) in enumerate(ev):
            nxt = ev[i + 1][0] if i + 1 < len(ev) else f1 + 1
            prv = ev[i - 1][1] if i else f0 - 1
            if kind == 'exit':
                if any(_hidden_at(g.get('hidden'), f) for f in range(a, b + 1)):
                    fails['C3'].append('%s hidden during its exit span %d-%d' % (n, a, b))
                if b + 1 < nxt and not all(_hidden_at(g.get('hidden'), f) for f in range(b + 1, nxt)):
                    fails['C3'].append('%s not hidden from %d (exit end+1) to %d' % (n, b + 1, nxt - 1))
            else:
                if any(_hidden_at(g.get('hidden'), f) for f in range(a, b + 1)):
                    fails['C3'].append('%s hidden during its enter span %d-%d' % (n, a, b))
                if prv + 1 < a and not all(_hidden_at(g.get('hidden'), f) for f in range(prv + 1, a)):
                    fails['C3'].append('%s not hidden before its entrance (%d-%d)' % (n, prv + 1, a - 1))
        ends = {b for a, b, k in ev if k == 'exit'} | {a for a, b, k in ev if k == 'enter'}
        vis1 = []
        for f in (g.get('fade') or {}):
            f = int(f)
            if _hidden_at(g.get('hidden'), f) or f in ends:
                continue
            try:
                gone = DO.fade_opacity(_fade(g, f), n, f) <= 1e-6
            except DO.DrawnOpacityError as e:
                fails['C3'].append(str(e)); continue
            if gone:
                vis1.append(f)
        if vis1:
            fails['C3'].append('%s renderable at fade 1 (fully gone) at %s' % (n, sorted(vis1)[:4]))
    # ---- C4 one layer
    used = [v['name'] for v in gen.get('view_layers', []) if v.get('use', True)]
    if len(used) != 1:
        fails['C4'].append('view layers in use: %s (need exactly 1)' % used)
    if gen.get('compositor_mix'):
        fails['C4'].append('compositor layer mix still present')
    plates = [n for n in go if n.startswith('Clear plate |')]
    if plates:
        fails['C4'].append('%d Clear plate copies, e.g. %s' % (len(plates), plates[:3]))
    # ---- C5 sparse
    nev = {}
    for g in groups:
        nev[g['control']] = nev.get(g['control'], 0) + 1
    for n, g in go.items():
        k = len(g.get('sz_fade_keys') or [])
        if n in nev:
            if k > 2 * nev[n]:
                fails['C5'].append('control %s has %d sz_fade keys for %d events (max 2 each)' % (n, k, nev[n]))
        elif k:
            fails['C5'].append('member %s carries its own %d sz_fade keys (must be driven/instanced)' % (n, k))
    # ---- C6 rest + coverage of materials
    mats = gen.get('materials', {})
    for m, d in mats.items():
        if d.get('reads_sz_fade') and not d.get('add_zero'):
            fails['C6'].append('material %s reads sz_fade without the ADD-0 rest path' % m)
    faded = {n for n, _ in want}
    for n in sorted(faded):
        for m in (go.get(n) or {}).get('materials', []):
            if not mats.get(m, {}).get('reads_sz_fade'):
                fails['C6'].append('faded object %s uses material %s that does not read sz_fade (would not fade)' % (n, m))
    # ---- C7 look flag
    for g in groups:
        mid = (g['first'] + g['last']) // 2
        ms = mem[g['id']]
        for i, a in enumerate(ms):
            for b in ms[i + 1:]:
                ba = (go.get(a) or {}).get('bbox', {}).get(str(mid)); bb = (go.get(b) or {}).get('bbox', {}).get(str(mid))
                if not ba or not bb:
                    continue
                ov = ba[0] < bb[2] and bb[0] < ba[2] and ba[1] < bb[3] and bb[1] < ba[3]
                if ov and abs(ba[4] - bb[4]) < 0.01:
                    flags.append('C7 %s: %s and %s stacked (depth gap %.4f) at f%d - per-surface fade shows the lower '
                                 'layer through; judge on the U2-BENCH fade frame' % (g['id'], a, b, abs(ba[4] - bb[4]), mid))
    return fails, flags


def report(fails, flags):
    ok = all(not v for v in fails.values())
    for k, v in fails.items():
        print(('PASS ' if not v else 'FAIL ') + k + ('' if not v else ': %d' % len(v)))
        for x in v:
            print('   ', x)
    for x in flags:
        print('FLAG', x)
    print('RESULT check_fades=%s' % ('PASS' if ok else 'FAIL'))
    return ok


# ------------------------------------------------------------------ reference construction (the "right" GEN form)
def expected_gen(fix1, spec, stacked=None):
    """FIX1 transformed to the new form, as the kit builds it: fade = control curve (fades.fade_value), presence
    hidden outside, one layer, materials with the ADD-0 node. stacked: optional {name: bbox} for C7."""
    f0, f1 = fix1['frames']
    fo = fix1['objects']
    gen = dict(frames=[f0, f1], view_layers=[dict(name='View Layer', use=True)], compositor_mix=False,
               objects={}, presence_curves={}, materials={'M ink': dict(reads_sz_fade=True, add_zero=True)})
    for n, o in fo.items():
        gen['objects'][n] = dict(fade={}, hidden=[], hide_viewport_keyed=False, sz_fade_keys=[], driven_from=None,
                                 instanced_by=None, materials=['M ink'], bbox={})
    for g in spec['groups']:
        ms = _members(g, fo, gen['objects'])
        for n in set(ms) | {g['control']}:
            o = gen['objects'].setdefault(n, dict(fade={}, hidden=[], hide_viewport_keyed=False, sz_fade_keys=[],
                                                  driven_from=None, instanced_by=None, materials=['M ink'], bbox={}))
            if n != g['control']:
                o['driven_from'] = g['control']
    hmap = {}
    for g in spec['groups']:
        for n in _members(g, fo, gen['objects']):
            hmap[(n, g['first'], g['last'], g['kind'])] = F.curve_handle(g)
    for n, o in gen['objects'].items():
        ev = F.events_from(fo.get(n, {}).get('dissolves', []))
        if not ev:
            continue
        evh = [(a, b, k, hmap.get((n, a, b, k), F.HANDLE_SMOOTHSTEP)) for a, b, k in ev]
        for f in range(f0, f1 + 1):
            v = F.fade_value(evh, f)
            if v:
                o['fade'][str(f)] = v
        tr = []
        for a, b, k in sorted(ev):
            tr += [(a, 0), (b + 1, 1)] if k == 'exit' else [(a - 1, 1), (a, 0)]
        o['hidden'] = [list(x) for x in tr]
        gen['presence_curves'][n] = dict(interp=['CONSTANT'] * len(tr))
    for g in spec['groups']:
        c = gen['objects'][g['control']]
        c['sz_fade_keys'] += [[g['first'], 0.0 if g['kind'] == 'exit' else 1.0], [g['last'], 1.0 if g['kind'] == 'exit' else 0.0]]
    for n, bb in (stacked or {}).items():
        gen['objects'][n]['bbox'] = bb
    return gen


def indep_flat_bezier(t, h, n=20001):
    """INDEPENDENT anchor (not fades.bezier_flat): sample the cubic densely in u and interpolate y at x = t."""
    import numpy as np
    u = np.linspace(0.0, 1.0, n)
    x = 3 * h * u * (1 - u) ** 2 + 3 * (1 - h) * u * u * (1 - u) + u ** 3
    y = 3 * u * u - 2 * u ** 3
    return float(np.interp(t, x, y))


def add_measured(fix1, h):
    """Give every FIX1 event a 'measured' opacity curve of shape h (independent evaluator) - what the exporter writes."""
    for o in fix1['objects'].values():
        o['measured'] = []
        for a, b, k in F.events_from(o.get('dissolves', [])):
            p = [indep_flat_bezier((f - a) / float(b - a), h) for f in range(a, b + 1)]
            al = [1 - x for x in p] if k == 'exit' else p
            o['measured'].append(dict(first=a, last=b, kind=k, alpha=al, levels=[al[0], al[-1]]))
    return fix1


def selftest():
    N = 600
    fix1 = add_measured(dict(frames=[1, N], objects={
        'Card A': dict(dissolves=[419, 455, 0], parent=None),
        'Card A | text': dict(dissolves=[419, 455, 0], parent='Card A'),
        'Card A | rule': dict(dissolves=[419, 455, 0], parent='Card A'),
        'Arrow B': dict(dissolves=[100, 115, 1, 300, 320, 0], parent=None),
        'Desk': dict(parent=None)}), 1.0 / 3.0)
    spec = dict(schema=F.SCHEMA, property=F.PROP, groups=[
        dict(id='F-0419-cardA', control='Card A', members=['Card A', 'Card A | text', 'Card A | rule'], kind='exit',
             first=419, last=455, curve='smoothstep', hide_after=True, asset_type='card layer', reason='whole card layer clears at once'),
        dict(id='F-0100-arrowB', control='Arrow B', members=['Arrow B'], kind='enter', first=100, last=115,
             curve='smoothstep', hide_after=True, asset_type='arrow', reason='arrow appears with its word'),
        dict(id='F-0300-arrowB', control='Arrow B', members=['Arrow B'], kind='exit', first=300, last=320,
             curve='smoothstep', hide_after=True, asset_type='arrow', reason='arrow leaves with its card')])
    stacked = {'Card A': {'437': [0.40, 0.40, 0.60, 0.60, 5.000]}, 'Card A | text': {'437': [0.45, 0.45, 0.55, 0.50, 4.998]}}
    good = expected_gen(fix1, spec, stacked)
    res = []

    def run(name, fx, gn, sp, expect_fail=None, expect_flag=False):
        fl, fg = check(fx, gn, sp)
        failed = sorted(k for k, v in fl.items() if v)
        ok = (failed == [] if expect_fail is None else expect_fail in failed) and (bool(fg) == expect_flag or not expect_flag)
        res.append(ok)
        print(('PASS ' if ok else 'FAIL ') + name, 'failed=%s flags=%d' % (failed, len(fg)))
        return fl, fg

    run('reference (FIX1 transformed) passes C1-C6, C7 flags the stacked text', fix1, good, spec, expect_flag=True)
    sp = copy.deepcopy(spec); sp['groups'][0]['members'].remove('Card A | rule')
    run('known-bad C1: one member left unmapped', fix1, good, sp, 'C1')
    gn = copy.deepcopy(good); gn['objects']['Card A | text']['driven_from'] = None
    run('known-bad C1: member not driven by its control', fix1, gn, spec, 'C1')
    gn = copy.deepcopy(good)
    for n in ('Card A', 'Card A | text', 'Card A | rule'):
        gn['objects'][n]['fade'] = {str(f): min(1.0, max(0.0, (f - 419) / 36.0)) for f in range(419, N + 1) if f >= 420}
    run('known-bad C2: linear instead of smoothstep', fix1, gn, spec, 'C2')
    gn = copy.deepcopy(good)
    for n in ('Card A', 'Card A | text', 'Card A | rule'):
        gn['objects'][n]['fade'] = {str(f + 1): v for f, v in ((int(k), v) for k, v in good['objects'][n]['fade'].items())}
    run('known-bad C2: span shifted by 1 frame', fix1, gn, spec, 'C2')
    gn = copy.deepcopy(good); gn['presence_curves']['Card A']['interp'][1] = 'BEZIER'
    run('known-bad C3: hide_render keyed Bezier', fix1, gn, spec, 'C3')
    gn = copy.deepcopy(good); gn['objects']['Card A | rule']['hide_viewport_keyed'] = True
    run('known-bad C3: hide_viewport keyed', fix1, gn, spec, 'C3')
    gn = copy.deepcopy(good); gn['objects']['Card A']['hidden'] = [[419, 0]]
    run('known-bad C3: never hidden after the exit (renderable at fade 1)', fix1, gn, spec, 'C3')
    gn = copy.deepcopy(good); gn['view_layers'].append(dict(name='Under the prints', use=True))
    run('known-bad C4: second view layer left enabled', fix1, gn, spec, 'C4')
    gn = copy.deepcopy(good); gn['objects']['Clear plate | Card A'] = copy.deepcopy(good['objects']['Desk'])
    run('known-bad C4: Clear plate copy left', fix1, gn, spec, 'C4')
    gn = copy.deepcopy(good); gn['objects']['Card A']['sz_fade_keys'] = [[f, 0.5] for f in range(419, 456)]
    run('known-bad C5: per-frame keys on a control', fix1, gn, spec, 'C5')
    gn = copy.deepcopy(good); gn['objects']['Card A | text']['sz_fade_keys'] = [[419, 0.0], [455, 1.0]]
    run('known-bad C5: member keyed itself', fix1, gn, spec, 'C5')
    gn = copy.deepcopy(good); gn['materials']['M ink']['add_zero'] = False
    run('known-bad C6: material without the ADD-0 path', fix1, gn, spec, 'C6')
    gn = copy.deepcopy(good); gn['materials']['M paper'] = dict(reads_sz_fade=False, add_zero=False)
    gn['objects']['Card A']['materials'] = ['M paper']
    run('known-bad C6: faded object on a material without the fade node', fix1, gn, spec, 'C6')
    # measured auto-clamped-like FIX1 (h = 0.3904, a stand-in shape; the real ratio comes from the dump fit)
    H_AC = 0.3904
    fx_ac = add_measured(copy.deepcopy(fix1), H_AC)
    run('known-bad C2: FIX1 measured auto-clamped shape, GEN exact smoothstep (diff ~0.018 > 0.01)',
        fx_ac, expected_gen(fx_ac, spec, stacked), spec, 'C2', expect_flag=True)
    sp_fit = copy.deepcopy(spec)
    for g in sp_fit['groups']:
        g.update(F.fit_group(fx_ac['objects'], _members(g, fx_ac['objects'], {}), (g['first'], g['last'], g['kind'])))
    hs = sorted({round(g['handle'], 4) for g in sp_fit['groups']})
    fl_, _ = check(fx_ac, expected_gen(fx_ac, sp_fit, stacked), sp_fit)
    ok = all(not v for v in fl_.values()) and all(abs(h - H_AC) < 2e-3 for h in hs); res.append(ok)
    print(('PASS ' if ok else 'FAIL ') + 'fitted handle from the measured curve (%s) -> kit curve PASSES C2 against it' % hs)
    fx_m = copy.deepcopy(fix1); fx_m['objects']['Card A | rule'].pop('measured')
    run('known-bad C2: faded FIX1 object without its measured curve', fx_m, good, spec, 'C2', expect_flag=True)
    fx_p = copy.deepcopy(fix1); m = fx_p['objects']['Card A']['measured'][0]; m['alpha'] = [0.6 * x for x in m['alpha']]
    run('known-bad C2: partial-amplitude measured fade refused', fx_p, good, spec, 'C2', expect_flag=True)
    sp = copy.deepcopy(spec); sp['groups'][1]['kind'] = 'exit'
    run('known-bad SPEC: two exits in a row on one control', fix1, good, sp, 'SPEC', expect_flag=True)
    gn = copy.deepcopy(good); gn['objects']['Card A']['fade']['437'] = float('nan')
    run('known-bad C2: NaN sz_fade refuses by name, never reads solid', fix1, gn, spec, 'C2', expect_flag=True)
    gn = copy.deepcopy(good); gn['objects']['Card A | text']['bbox'] = {'437': [0.45, 0.45, 0.55, 0.50, 4.5]}
    fl, fg = check(fix1, gn, spec)
    ok = not fg and all(not v for v in fl.values()); res.append(ok)
    print(('PASS ' if ok else 'FAIL ') + 'C7 does not flag layers well separated in depth', len(fg))
    print('SELFTEST check_fades %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
    return all(res)


if __name__ == '__main__':
    if '--selftest' in sys.argv:
        sys.exit(0 if selftest() else 1)
    if len(sys.argv) != 4:
        print(__doc__); sys.exit(2)
    a, b, c = (json.load(open(p)) for p in sys.argv[1:4])
    sys.exit(0 if report(*check(a, b, c)) else 1)
