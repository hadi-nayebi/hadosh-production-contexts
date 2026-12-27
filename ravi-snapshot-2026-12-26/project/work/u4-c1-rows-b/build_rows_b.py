"""U4-C1-ROWS-B: write unit4-build/spec-rows-B-fill.json (never spec/). Values read from the merged-input spec
(unit4-build/spec/anim.json + layout.json, filled from the accepted v3 evaluated dump) and geom-v3.json; key maths
through kit/sparse_keys (Blender fcurve.cc mirror, recalc_handles = fc.update()).

Run from PROJ: render-slot/cpulock --job U4-C1-ROWS-B -- nice -n 15 python3 work/u4-c1-rows-b/build_rows_b.py

Entry shape (one per channel or record), consumed by U4-SPEC-MERGE:
  {"row", "target": "spec/<file>.json", "op": "replace_channel"|"replace_hide_runs"|"requires_kit",
   "select": {...identity...}, "value": ..., "reason"}
replace_channel: the anim.json channel with owner/path/index == select is replaced by value (a full channel dict);
  if absent it is appended (owner_kind OBJECT, extend CONSTANT).
"""
import copy, json, math, os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import sparse_keys as S
import spec_eval as E
import arrows as KA

U4 = os.path.join(ROOT, 'unit4-build')
OUT = os.path.join(U4, 'spec-rows-B-fill.json')


def J(p):
    with open(p) as fh:
        return json.load(fh)


def ac_keys(pairs):
    """Sparse Bezier keys, AUTO_CLAMPED both sides, handles recomputed as Blender's fc.update()."""
    ks = [S.key(f, v, 'BEZIER', h1='AUTO_CLAMPED', h2='AUTO_CLAMPED') for f, v in pairs]
    return S.recalc_handles(ks)


def chan(owner, path, index, keys, fix):
    return {'action': None, 'owner_kind': 'OBJECT', 'owner': owner, 'data': None, 'path': path, 'index': index,
            'extend': 'CONSTANT', 'source': 'U4-C1-ROWS-B', 'fix': fix, 'keys': keys}


def find(anim, owner, path, index):
    m = [c for c in anim['channels'] if c['owner'] == owner and c['path'] == path and c['index'] == index]
    if len(m) > 1:
        raise SystemExit('duplicate channel %s %s %d' % (owner, path, index))
    return m[0] if m else None


def apply(anim, entries):
    """Overlay replace_channel entries on a copy of anim (the merge's own semantics, for checks)."""
    a = copy.deepcopy(anim)
    for e in entries:
        if e['op'] != 'replace_channel':
            continue
        s = e['select']
        a['channels'] = [c for c in a['channels'] if not (c['owner'] == s['owner'] and c['path'] == s['path']
                                                          and c['index'] == s['index'])]
        a['channels'].append(e['value'])
    return a


def main():
    anim = J(os.path.join(U4, 'spec/anim.json'))
    layout = J(os.path.join(U4, 'spec/layout.json'))
    geom = J(os.path.join(U4, 'dump/geom-v3.json'))
    lo = layout['objects']
    E_ = []

    # ---------------- AR-4 + MG-3: Z axis 'B036 | Speed axis' (root -> Spindle | inlay, Arrowhead)
    for n in ('B036 | Speed axis', 'Spindle | inlay', 'Arrowhead'):
        if n not in lo:
            raise SystemExit('layout missing %r' % n)
    if lo['Spindle | inlay']['parent'] != 'B036 | Speed axis' or lo['Arrowhead']['parent'] != 'B036 | Speed axis':
        raise SystemExit('Z axis hierarchy changed: refuse')
    sp = geom['meshes']['Spindle | inlay']['base']; hd = geom['meshes']['Arrowhead']['base']
    shaft_d = sp['dims'][0]                          # 0.018
    half_sp = sp['bbox_max'][2]                      # 1.19 (centred mesh)
    old_hl, old_hd = hd['dims'][2], hd['dims'][0]    # 0.216, 0.172
    half_hd = hd['bbox_max'][2]                      # 0.108 (centred cone, base at -half)
    sp_loc = lo['Spindle | inlay']['loc'][2]; hd_loc = lo['Arrowhead']['loc'][2]
    if abs(sp_loc - half_sp) > 1e-6 or abs(hd['bbox_min'][2] + half_hd) > 1e-6:
        raise SystemExit('spindle not seated at the root or cone not centred: refuse')
    tip = hd_loc + half_hd                            # root-local tip, kept fixed (kit: the tip never moves)
    new_hl, new_hd = KA.head_dims(shaft_d)            # kit proportion 8.5x shaft, base 0.80x
    s = new_hl / old_hl                               # uniform: the cone's own base/len stays
    base = tip - new_hl                               # new head base, root-local
    off = half_hd * s                                 # centre above base at full head scale
    f0, f1 = 58, 87                                   # v3 draw-on frames (root Z keys 57/58 -> 87)
    g = f0 + max(1, round((f1 - f0) / 4))             # kit arrows.draw_on: head grows from the dot over first quarter
    k0 = 0.003                                        # kit arrows.draw_on start fraction
    root_z = find(anim, 'B036 | Speed axis', 'scale', 2)
    rz = copy.deepcopy(root_z)
    for k in rz['keys']:
        if int(round(k['co'][0])) == f0:
            if k['h1'] != 'FREE' or k['h2'] != 'FREE':
                raise SystemExit('root Z key f%d handle types changed (%s/%s): refuse' % (f0, k['h1'], k['h2']))
            k['co'][1] = 1.0
            k['hl'][1] = 1.0; k['hr'][1] = 1.0     # FREE handles (v3 extraction): flat at the new value
    rz['keys'] = S.recalc_handles(rz['keys']); rz['fix'] = 'MG-3'
    E_.append(dict(row='MG-3', target='spec/anim.json', op='replace_channel',
                   select=dict(owner='B036 | Speed axis', path='scale', index=2), value=rz,
                   reason='root no longer squashes the assembly along Z (v3 key f58 0.001 -> 1.0); the draw-on moves '
                          'to the spindle length and head ride below (kit arrows.draw_on grammar)'))
    E_.append(dict(row='MG-3', target='spec/anim.json', op='replace_channel',
                   select=dict(owner='Spindle | inlay', path='scale', index=2),
                   value=chan('Spindle | inlay', 'scale', 2, ac_keys([(f0, k0), (f1, 1.0)]), 'MG-3'),
                   reason='shaft lengthens from the hub f58-87 (kit draw_on Length scale 0.003 -> 1)'))
    E_.append(dict(row='MG-3', target='spec/anim.json', op='replace_channel',
                   select=dict(owner='Spindle | inlay', path='location', index=2),
                   value=chan('Spindle | inlay', 'location', 2, ac_keys([(f0, half_sp * k0), (f1, half_sp)]), 'MG-3'),
                   reason='centred spindle: location = half-length x scale keeps its bottom on the hub every frame'))
    E_.append(dict(row='MG-3', target='spec/anim.json', op='replace_channel',
                   select=dict(owner='Arrowhead', path='location', index=2),
                   value=chan('Arrowhead', 'location', 2, ac_keys([(f0, base * k0), (f1, base)]), 'MG-3'),
                   reason='head base rides the growing tip (kit draw_on Head location = (L-hl) x k)'))
    E_.append(dict(row='MG-3', target='spec/anim.json', op='replace_channel',
                   select=dict(owner='Arrowhead', path='delta_location', index=2),
                   value=chan('Arrowhead', 'delta_location', 2, ac_keys([(f0, off * 0.03), (g, off)]), 'MG-3'),
                   reason='centred cone: delta = half-length x head scale, so the base stays on the ridden point '
                          'while the head grows from the dot'))
    old_exit = [c for c in anim['channels'] if c['owner'] == 'Arrowhead' and c['path'] == 'scale']
    if len(old_exit) != 3:
        raise SystemExit('Arrowhead scale channels: expected 3, got %d' % len(old_exit))
    ex = sorted(int(round(k['co'][0])) for k in old_exit[0]['keys'])   # v3 exit 501 -> 515
    if len(ex) != 2:
        raise SystemExit('Arrowhead exit keys changed: %r' % ex)
    for i in range(3):
        E_.append(dict(row='AR-4+MG-3', target='spec/anim.json', op='replace_channel',
                       select=dict(owner='Arrowhead', path='scale', index=i),
                       value=chan('Arrowhead', 'scale', i, ac_keys([(f0, 0.03 * s), (g, s), (ex[0], s), (ex[1], 1e-5)]),
                                  'AR-4'),
                       reason='head rescaled uniformly x%.6f to kit head_dims(%.3f) = (%.4f, %.4f), tip fixed; grows '
                              'from the 3%% dot f%d-%d; v3 exit f%d-%d kept' % (s, shaft_d, new_hl, new_hd, f0, g, ex[0], ex[1])))

    # ---------------- RD-J28 + CC-1 route easing (REFV5-2): Word | speedboat
    W = 'Word | speedboat'
    route = [c for c in anim['channels'] if c['owner'] == W and c['path'] in ('location', 'rotation_euler', 'scale')]
    if len(route) != 7:
        raise SystemExit('%s route channels: expected 7, got %d' % (W, len(route)))
    A0, T = 13, None
    cands = sorted({int(round(k['co'][0])) for k in route[0]['keys'] if 25 <= k['co'][0] <= 61})
    deltas = [c for c in anim['channels'] if c['owner'] == W and c['path'] == 'delta_location']
    dense_n = {c['index']: len(c['keys']) for c in deltas}
    new_delta = []
    for c in deltas:                                   # RD-J28: per bump zero -> extremum -> zero, sparse eased
        ks = sorted(c['keys'], key=lambda k: k['co'][0])
        pairs, run = [], []
        for k in ks + [None]:
            if k is not None and abs(k['co'][1]) > 1e-4:
                run.append(k); continue
            if run:
                ext = max(run, key=lambda q: abs(q['co'][1]))
                a = run[0]['co'][0] - 1; b = run[-1]['co'][0] + 1
                pairs += [(a, 0.0), (ext['co'][0], ext['co'][1]), (b, 0.0)]
                run = []
        pairs = sorted(dict(pairs).items())
        if not pairs:
            raise SystemExit('delta channel %d had no bump' % c['index'])
        new_delta.append(chan(W, 'delta_location', c['index'], ac_keys(pairs), 'RD-J28'))
    sys.path.insert(0, os.path.join(ROOT, 'work/u4-c1-rows-b'))
    import check_rows_b as C
    best = None
    for T in cands:
        trial = []
        for c in route:
            ks = sorted(c['keys'], key=lambda k: k['co'][0])
            keep = [copy.deepcopy(k) for k in ks if k['co'][0] <= A0 or k['co'][0] >= T]
            for k in keep:
                if int(round(k['co'][0])) in (A0, T):
                    k['ipo'] = 'BEZIER'; k['h1'] = k['h2'] = 'AUTO_CLAMPED'
                elif int(round(k['co'][0])) < A0 and k is keep[-1]:
                    pass
            prev = [k for k in keep if k['co'][0] < A0]
            if prev:
                prev[-1]['ipo'] = prev[-1]['ipo']
            v = dict(c); v['keys'] = S.recalc_handles(keep); v['fix'] = 'CC-1/REFV5-2'; v['source'] = 'U4-C1-ROWS-B'
            trial.append(v)
        ents = [dict(op='replace_channel', select=dict(owner=v['owner'], path=v['path'], index=v['index']), value=v)
                for v in trial + new_delta]
        a2 = apply(anim, ents)
        worst = C.second_diff_spec(layout, a2, W, 13, 60)
        if worst[0] <= C.REFV5_LIMIT:
            best = (T, trial, worst); break
    if best is None:
        raise SystemExit('no route end T in %r meets the REFV5-2 limit' % cands)
    T, trial, worst = best
    for v in trial:
        E_.append(dict(row='CC-1/RD-J28/REFV5-2', target='spec/anim.json', op='replace_channel',
                       select=dict(owner=W, path=v['path'], index=v['index']), value=v,
                       reason='launch eased: interior keys f%d-%d removed, f%d and f%d AUTO_CLAMPED (segment %d '
                              'frames); worst second difference %.4f u/f^2 @f%d (limit %.2f)'
                              % (A0 + 1, T - 1, A0, T, T - A0, worst[0], worst[1], C.REFV5_LIMIT)))
    for v in new_delta:
        E_.append(dict(row='RD-J28', target='spec/anim.json', op='replace_channel',
                       select=dict(owner=W, path='delta_location', index=v['index']), value=v,
                       reason='per-frame bump keys (%d) -> %d sparse AUTO_CLAMPED keys (zero, extremum, zero per bump)'
                              % (dense_n[v['index']], len(v['keys']))))

    # ---------------- SO-5: leader exits with their tray labels (needs kit change: leader 'exit' key)
    leaders = J(os.path.join(U4, 'spec/leaders.json'))
    lab = find(anim, 'Word | carrack', 'scale', 0)
    lk = sorted(int(round(k['co'][0])) for k in lab['keys'])
    xs, xe = lk[1], lk[2]                                # tray labels shrink f3 -> f17 (rest -> 1e-5)
    if not (xs == 3 and xe == 17):
        raise SystemExit('tray label exit window changed: %r' % lk[:3])
    for it in leaders['items']:
        if 'exit' in it:
            raise SystemExit('leaders.json item %s already has an exit: refuse to overwrite' % it['id'])
        E_.append(dict(row='SO-5', target='spec/leaders.json', op='requires_kit',
                       select=dict(list='items', id=it['id']),
                       value=dict(exit=dict(frame=xs, frames=xe - xs, mode='fade')),
                       kit_change='kit/arrow_layer.py LEADER_ITEM_KEYS += "exit"; kit/leader_rig.validate_leader_spec '
                                  'accepts exit {frame, frames, mode:"fade"} (frame >= enter end); build_leaders keys '
                                  'fades.key_fade(line, frame, frame+frames, "exit", hide_after=True) on sz_fade (the '
                                  'only keyable line channel; scale keys on leaders are refused P3, so the label\'s '
                                  'shrink is mirrored as a fade over the same frames)',
                       reason='leader leaves with the tray name labels (Word | <boat> shrink f%d-%d, gone after f%d); '
                              'today leaders.json carries enter only, so v3/GEN leaders stay drawn f17-46 with 2 '
                              'word labels left (story-order audit)' % (xs, xe, xe - 1)))

    out = dict(job='U4-C1-ROWS-B', basis='1962-frame build basis, chunk C1 1-680 (keys may extend past 680 where a '
               'channel continues)', status='fill for U4-SPEC-MERGE; spec/ never edited here',
               entries=E_, derived=dict(z_head=dict(shaft_d=shaft_d, old=[old_hl, old_hd], new=[new_hl, new_hd],
                                                    uniform_scale=s, tip_local=tip, base_local=base),
                                        card_route=dict(start=A0, end=T, worst=worst)))
    tmp = OUT + '.tmp'
    with open(tmp, 'w') as fh:
        json.dump(out, fh, indent=1)
    os.replace(tmp, OUT)
    print('wrote', os.path.relpath(OUT, ROOT), 'entries', len(E_))
    print('z head new', round(new_hl, 6), round(new_hd, 6), 'scale', round(s, 6), 'tip', round(tip, 6))
    print('card route end', T, 'worst', round(worst[0], 6), 'at f%d' % worst[1])


if __name__ == '__main__':
    main()
