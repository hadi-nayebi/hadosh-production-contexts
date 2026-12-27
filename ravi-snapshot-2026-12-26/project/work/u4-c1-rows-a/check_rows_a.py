"""U4-C1-ROWS-A proof: one check per row; each must FAIL on the current spec as-is (v3 values) and PASS on the spec with
unit4-build/spec-rows-A-fill.json applied in memory (no file written). Poses come from the Blender-evaluated v3 dump.
cwd PROJ:  python3 work/u4-c1-rows-a/check_rows_a.py            -> live (v3 FAIL / fill PASS per row), rc 0 only if all hold
           python3 work/u4-c1-rows-a/check_rows_a.py --probes   -> known-bad mutants + hostile inputs, each must be caught"""
import copy, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_a_lib as L

FILL = os.path.join(L.U4, 'spec-rows-A-fill.json')
ROWS = ('OG-4', 'OG-6', 'NE-7', 'BC-1', 'BC-2', 'NE-2')
TOL = 1e-3


def load_spec():
    return dict(look=L.J(os.path.join(L.SPEC, 'look.json')), anim=L.J(os.path.join(L.SPEC, 'anim.json')),
                hide=L.J(os.path.join(L.SPEC, 'u4-hide-render.json')), layout=L.J(os.path.join(L.SPEC, 'layout.json')))


def load_fill(path=FILL):
    f = L.J(path)
    if not isinstance(f, dict) or not isinstance(f.get('rows'), list):
        raise L.Refused('fill container: "rows" missing or not a list')
    if not f['rows']:
        raise L.Refused('fill rows empty')
    have = {r.get('row') for r in f['rows'] if isinstance(r, dict)}
    miss = [r for r in ROWS if r not in have]
    if miss:
        raise L.Refused('fill has no rows for %s' % miss)
    seen = set()
    for r in f['rows']:
        if not isinstance(r, dict) or not isinstance(r.get('match'), (dict, type(None))):
            raise L.Refused('malformed fill row %r' % (r,))
        mt = r.get('match')
        if mt is None:
            continue
        if not all(isinstance(v, (str, int, float)) for v in mt.values()):
            raise L.Refused('match values must be scalars: %r' % (mt,))
        ident = (r.get('target'), r.get('op'), json.dumps(mt, sort_keys=True))
        if ident in seen:
            raise L.Refused('duplicate fill row %s' % (ident,))
        seen.add(ident)
    return f


def apply(spec, fill):
    s = copy.deepcopy(spec)
    for r in fill['rows']:
        op, mt = r.get('op'), r.get('match')
        if op in ('note_same_keys_as_BC-1', 'owned_elsewhere'):
            continue
        if op == 'replace_runs':
            if mt['object'] not in s['hide']['objects']:
                raise L.Refused('hide object missing %r' % mt['object'])
            s['hide']['objects'][mt['object']]['runs'] = r['value']; continue
        if op == 'set':
            o = s['layout']['objects'][mt['object']] if isinstance(s['layout'].get('objects'), dict) else None
            if o is None:
                raise L.Refused('layout object missing %r' % mt['object'])
            o[mt['field']][mt['index']] = r['value']; continue
        tgt = {'look.json': s['look']['params'], 'anim.json': None}.get(r['target'], 'bad')
        if tgt == 'bad':
            raise L.Refused('unknown target %r' % r.get('target'))
        if r['target'] == 'anim.json':
            tgt = s['anim'][r.get('list', 'channels')] if op != 'channel_to_static' else s['anim']['channels']
        hits = [c for c in tgt if c['owner'] == mt['owner'] and c['path'] == mt['path'] and c['index'] == mt['index']]
        if op == 'replace_keys':
            if len(hits) != 1:
                raise L.Refused('replace_keys target not unique: %s (%d)' % (mt, len(hits)))
            if not isinstance(r.get('keys'), list) or not r['keys']:
                raise L.Refused('replace_keys with no keys: %s' % mt)
            hits[0]['keys'] = r['keys']
        elif op in ('add_param', 'add_static'):
            if hits:
                raise L.Refused('%s target exists: %s' % (op, mt))
            e = dict(r['template']); e.update(mt)
            if op == 'add_param':
                e['keys'] = r['keys']
            else:
                e['value'] = r['value']
            tgt.append(e)
        elif op == 'channel_to_static':
            if len(hits) != 1:
                raise L.Refused('channel_to_static source missing: %s' % mt)
            tgt.remove(hits[0])
            e = dict(r['template']); e.update(mt); e['value'] = r['value']; s['anim']['static'].append(e)
        else:
            raise L.Refused('unknown op %r' % op)
    return s


# ---- key-list role reading (holds and transitions; no curve model needed: equal neighbour keys hold exactly) ----
def chan_keys(params, owner, path, index):
    h = [c for c in params if c['owner'] == owner and c['path'] == path and c['index'] == index]
    if len(h) != 1:
        raise L.Refused('channel %s %s %d count %d' % (owner, path, index, len(h)))
    return h[0].get('keys') or []


def rgb_state(params, mat, node='Body'):
    """per frame 1..680: 'F'/'C'/'cream'/'dim'/None(transition) from the RGB key lists."""
    path = 'nodes["%s"].inputs[0].default_value' % node
    ks = [chan_keys(params, mat, path, i) for i in range(3)]
    frames = np.arange(1, 681)
    out = []
    for f in frames:
        vals = []
        for k in ks:
            fs = [x['co'][0] for x in k]; vs = [x['co'][1] for x in k]
            if f <= fs[0]:
                vals.append(vs[0]); continue
            if f >= fs[-1]:
                vals.append(vs[-1]); continue
            j = max(i for i in range(len(fs)) if fs[i] <= f)
            if fs[j] == f or abs(vs[j] - vs[j + 1]) < 1e-9:
                vals.append(vs[j])
            else:
                vals.append(None)
        out.append(None if None in vals else tuple(vals))
    return out


def classify(v, C):
    if v is None:
        return None
    for nm, ref in C.items():
        if max(abs(a - b) for a, b in zip(v, ref)) < TOL:
            return nm
    return 'other'


def ctx_fill():
    f = load_fill(); wf = L.word_frames(); v = f['values']
    return f, wf, dict(F=v['focus_rgb_linear'], C=v['context_rgb_linear']), dict(cream=v['tablet_cream'], dim=v['tablet_dim'])


# ---------------- row checks: return (ok, why) ----------------
def check_bc1(s, wf, COL):
    P = s['look']['params']
    sb, hb = L.word(wf, 'B037', 'speedboat'), L.word(wf, 'B037', 'houseboat')
    b038, b039 = wf['B038']['take_start'], wf['B039']['take_start']
    want = {'speedboat': [(1 + 20, sb - 1, 'C'), (sb + 20, b039, 'F'), (b039 + 20, 680, 'C')],
            'houseboat': [(1 + 20, hb - 1, 'C'), (hb + 20, b038, 'F'), (b038 + 20, 680, 'C')]}
    bad = []
    for b, spans in want.items():
        for mat in ('Map | %s | edge' % b, 'Map | %s | line' % b):
            st = [classify(x, COL) for x in rgb_state(P, mat)]
            for a, z, role in spans:
                wrong = [f for f in range(a, z + 1) if st[f - 1] != role]
                if wrong:
                    bad.append('%s %s f%d-%d want %s, wrong on %d frames (first f%d)' % (b, mat.split('| ')[-1], a, z, role,
                                                                                          len(wrong), wrong[0]))
    # nobody else in focus in C1 (edge materials present in the spec)
    for c in P:
        o = c['owner']
        if o.startswith('Map | ') and o.endswith('| edge') and o.split(' | ')[1] not in want and c['index'] == 0 \
                and 'Body' in c['path']:
            st = [classify(x, COL) for x in rgb_state(P, o)]
            if 'F' in st:
                bad.append('%s focus on %d C1 frames' % (o, st.count('F')))
    return (not bad), bad[:6]


def check_ne7(s, wf, COL):
    P = s['look']['params']; bad = []
    for b, w in (('speedboat', L.word(wf, 'B037', 'speedboat')), ('houseboat', L.word(wf, 'B037', 'houseboat'))):
        st = [classify(x, COL) for x in rgb_state(P, 'Map | %s | edge' % b)]
        if st[w - 2] != 'C':
            bad.append('%s already %s one frame before its word f%d' % (b, st[w - 2], w))
        if st[w + 20 - 1] != 'F':
            bad.append('%s not focus by word+20 (f%d): %s' % (b, w + 20, st[w + 19]))
        if any(x is None for x in st[w - 1 + 20:w - 1 + 40]):
            bad.append('%s still changing after word+20' % b)
    return (not bad), bad


def check_bc2(s, wf, COL, TAB):
    P = s['look']['params']; bad = []
    boats = sorted({c['owner'].split(' | ')[1] for c in P if c['owner'].startswith('Map | ') and c['owner'].endswith('| tablet')})
    if len(boats) != 13:
        bad.append('tablet boats %d != 13' % len(boats))
    for b in boats:
        tab = [classify(x, TAB) for x in rgb_state(P, 'Map | %s | tablet' % b)]
        try:
            edge = [classify(x, COL) for x in rgb_state(P, 'Map | %s | edge' % b)]
        except L.Refused:
            edge = ['C'] * 680                      # no edge keys: static context (audit: only 3 boats ever focus)
        mism = [f for f in range(1, 681) if not ((tab[f - 1] == 'cream') == (edge[f - 1] == 'F')
                                                  and (tab[f - 1] is None) == (edge[f - 1] is None))]
        # join frames f1-20: both ease out of the Unit 3 end state together (shared boats: cream & context-or-focus)
        mism = [f for f in mism if f > 21]
        if mism:
            bad.append('%s tablet vs focus mismatch on %d frames (first f%d)' % (b, len(mism), mism[0]))
    return (not bad), bad[:6]


def check_og4(s, wf):
    P = s['look']['params']; bad = []
    for glow, ring, w in (('Speed grid | Passing light 153', 'B037 | Radial light', L.word(wf, 'B037', 'speed')),
                          ('Speed grid | Passing light 452', 'B037 | Radial light.001', L.word(wf, 'B038', 'Speed'))):
        k = chan_keys(P, glow, 'nodes["Glow"].inputs[0].default_value', 0)
        pk = int(round(max(k, key=lambda x: x['co'][1])['co'][0]))
        if pk != w + 4:
            bad.append('%s peak f%d, word f%d (+4 = f%d)' % (glow, pk, w, w + 4))
        runs = s['hide']['objects'][ring]['runs']
        if not any(a <= pk <= b for a, b in runs):
            bad.append('%s hidden at its peak f%d (runs %s)' % (ring, pk, runs))
        sc = chan_keys(s['anim']['channels'], ring, 'scale', 0)
        rf = [x['co'][0] for x in sc]
        if not (rf[0] < pk < rf[-1]):
            bad.append('%s ring keys %s-%s do not contain the peak' % (ring, rf[0], rf[-1]))
    return (not bad), bad


def check_og6(s, m, mw, pres, ch):
    """every drawn v3 pose f76-680 of each Parallel line, with the spec's static delta_scale/delta_location applied
    in the line's parent space: both ends inside the graphics-safe frame of the held camera."""
    g = L.J(os.path.join(L.DUMP, 'geom-v3.json'))['meshes']
    st = {(c['owner'], c['path'], c['index']): c['value'] for c in s['anim']['static']}
    lines = L.grid_lines(m)
    ci, lens, sens = L.camera(m, mw, ch, 300)
    pi = L.obj(m, 'B037 | Suspended XY')
    ts = np.arange(76, 681)
    Pm = L.m4(mw[ts - 1, pi]); Pinv = np.linalg.inv(Pm)
    worst, where, out = 1e9, None, 0
    for n in lines:
        i = L.obj(m, n)
        Lm = L.m4(mw[ts - 1, i]); rel = Pinv @ Lm
        drawn = (np.asarray(pres[ts - 1, i]) > 0) & (np.linalg.norm(rel[:, :3, :3], axis=1).max(1) > 1e-3)
        b = g[n]['base']; lo, hi = np.array(b['bbox_min']), np.array(b['bbox_max']); ax = int(np.argmax(hi - lo))
        ds = np.array([st.get((n, 'delta_scale', j), 1.0) for j in range(3)])
        dl = np.array([st.get((n, 'delta_location', j), 0.0) for j in range(3)])
        for e in (lo[ax], hi[ax]):
            p = np.zeros(3); p[ax] = e
            loc = np.einsum('tij,j->ti', rel[:, :3, :3], ds * p) + rel[:, :3, 3] + dl
            wp = np.einsum('tij,tj->ti', Pm[:, :3, :3], loc) + Pm[:, :3, 3]
            px, d = L.project(ci, lens, sens, wp[drawn])
            if len(px) == 0:
                continue
            mg = np.minimum(np.minimum(px[:, 0] - L.SAFE_X, L.W - L.SAFE_X - px[:, 0]),
                            np.minimum(px[:, 1] - L.SAFE_Y, L.H - L.SAFE_Y - px[:, 1]))
            out += int((mg < 0).sum())
            a = int(np.argmin(mg))
            if mg[a] < worst:
                worst, where = float(mg[a]), (n, int(ts[drawn][a]))
    return worst >= 0, ['worst graphics-safe margin %.2f px (%s v3 pose f%d), %d end-samples outside' % (worst, where[0], where[1], out)]


def check_ne2(s, m, mw):
    pin = 'Map pin | speedboat'
    ch_ = [c for c in s['anim']['channels'] if c['owner'] == pin and c['path'] == 'location' and c['index'] == 2]
    st = [c for c in s['anim']['static'] if c['owner'] == pin and c['path'] == 'location' and c['index'] == 2]
    if ch_:
        zs = [k['co'][1] for k in ch_[0]['keys'] if k['co'][0] <= 680]
        # what Blender evaluated for v3 (dump), for the report
        wz = np.asarray(mw[:680, L.obj(m, pin), 2, 3], dtype=np.float64)
        return False, ['pin has z keys (local %.3f..%.3f); v3 evaluated world z %.3f..%.3f over f1-680'
                       % (min(zs), max(zs), wz.min(), wz.max())]
    if len(st) != 1:
        return False, ['pin z neither keyed nor one static value']
    z = st[0]['value']
    par = L.m4(mw[:680, L.obj(m, '03.04   /   Direction and comparison \u2022 origin')])
    lo = s['layout']['objects'][pin]['loc'] if isinstance(s['layout'].get('objects'), dict) else None
    x, y = lo[0], lo[1]
    wz = (par @ np.array([x, y, z, 1.0]))[:, 2]
    u3 = [c for c in L.J(os.path.join(L.PROJ, 'unit3-build/spec/anim.json'))['static'] if c['owner'] == pin
          and c['path'] == 'location' and c['index'] == 2]
    ok = float(wz.max() - wz.min()) < 1e-6 and u3 and abs(u3[0]['value'] - z) < 1e-9 and abs(lo[2] - z) < 1e-9
    return bool(ok), ['pin z static %.4f; world z range over f1-680 %.2e (parent from dump); Unit 3 GEN z %s; layout z %.4f'
                      % (z, wz.max() - wz.min(), u3[0]['value'] if u3 else None, lo[2])]


def run_all(s, wf, COL, TAB, dm):
    m, mw, pres, ch = dm
    return {'BC-1': check_bc1(s, wf, COL), 'NE-7': check_ne7(s, wf, COL), 'BC-2': check_bc2(s, wf, COL, TAB),
            'OG-4': check_og4(s, wf), 'OG-6': check_og6(s, m, mw, pres, ch), 'NE-2': check_ne2(s, m, mw)}


def live():
    f, wf, COL, TAB = ctx_fill(); dm = L.dump()
    spec = load_spec()
    v3 = run_all(spec, wf, COL, TAB, dm)
    fl = run_all(apply(spec, f), wf, COL, TAB, dm)
    allok = True
    for r in ROWS:
        good = (not v3[r][0]) and fl[r][0]
        allok &= good
        print('%s  v3 %s  fill %s  -> %s' % (r, 'PASS' if v3[r][0] else 'FAIL', 'PASS' if fl[r][0] else 'FAIL',
                                            'OK' if good else 'PROBLEM'))
        print('   v3:  ', '; '.join(v3[r][1]) or '-')
        print('   fill:', '; '.join(fl[r][1]) or '-')
    print('ROWS-A LIVE', 'PASS' if allok else 'FAIL', '%d/%d rows fail-v3-pass-fill' % (
        sum((not v3[r][0]) and fl[r][0] for r in ROWS), len(ROWS)))
    return allok


def probes():
    f, wf, COL, TAB = ctx_fill(); dm = L.dump(); spec = load_spec()
    caught = []
    def mut(name, row, edit):
        g = copy.deepcopy(f); edit(g)
        try:
            res = run_all(apply(spec, g), wf, COL, TAB, dm)[row]
            ok = not res[0]
            caught.append((name, ok, 'check %s %s' % (row, 'FAIL' if ok else 'PASS (HOLE)')))
        except L.Refused as e:
            caught.append((name, True, 'refused by name: %s' % e))
    def rows_of(g, row, owner=None):
        return [r for r in g['rows'] if r['row'] == row and (owner is None or (r.get('match') or {}).get('owner') == owner)]
    def focus_whole_c1(g):          # speedboat edge focus from f1 (v3 behaviour) planted into the fill
        for r in rows_of(g, 'BC-1', 'Map | speedboat | edge'):
            for k in r['keys']:
                if k['co'][0] <= 680:
                    k['co'][1] = k['hl'][1] = k['hr'][1] = g['values']['focus_rgb_linear'][r['match']['index']]
    mut('BC-1 speedboat focus all of C1', 'BC-1', focus_whole_c1)
    def early_focus(g):             # houseboat focus-in moved 30 f before its word
        for r in rows_of(g, 'BC-1', 'Map | houseboat | edge'):
            for k in r['keys']:
                if k['co'][0] in (277.0, 297.0):
                    for h in ('co', 'hl', 'hr'):
                        k[h][0] -= 30
    mut('NE-7 houseboat focus 30 f early', 'NE-7', early_focus)
    def tablet_static(g):           # houseboat tablet cream all C1 (v3 behaviour)
        for r in rows_of(g, 'BC-2', 'Map | houseboat | tablet'):
            for k in r['keys']:
                if k['co'][0] <= 680:
                    k['co'][1] = k['hl'][1] = k['hr'][1] = g['values']['tablet_cream'][r['match']['index']]
    mut('BC-2 houseboat tablet cream all C1', 'BC-2', tablet_static)
    def pulse_off(g):               # first pulse glow keys shifted back 39 f (v3 timing)
        for r in rows_of(g, 'OG-4', 'Speed grid | Passing light 153'):
            for k in r['keys']:
                for h in ('co', 'hl', 'hr'):
                    k[h][0] += 39
    mut('OG-4 pulse back on v3 frame', 'OG-4', pulse_off)
    def hide_stale(g):              # ring hide run not moved with the pulse
        for r in g['rows']:
            if r['row'] == 'OG-4' and r['op'] == 'replace_runs' and r['match']['object'] == 'B037 | Radial light':
                r['value'] = r['was']
    mut('OG-4 ring hidden at its peak', 'OG-4', hide_stale)
    def size_full(g):               # grid at v3 size
        for r in rows_of(g, 'OG-6'):
            r['value'] = 1.0 if r['match']['path'] == 'delta_scale' else 0.0
    mut('OG-6 grid at v3 size', 'OG-6', size_full)
    def size_k_only(g):             # lines shortened but pitch kept (outer lines stay outside)
        for r in rows_of(g, 'OG-6'):
            if r['match']['path'] == 'delta_location':
                r['value'] = 0.0
    mut('OG-6 lengths shortened, pitch kept', 'OG-6', size_k_only)
    def size_bigger(g):             # one step outside the bound
        for r in rows_of(g, 'OG-6'):
            if r['match']['path'] == 'delta_scale' and r['value'] != 1.0:
                r['value'] = r['value'] + 0.01
    mut('OG-6 size +0.01 past bound', 'OG-6', size_bigger)
    def pin_keys(g):                # pin row dropped -> v3 keys stay
        g['rows'] = [r for r in g['rows'] if not (r['row'] == 'NE-2' and r['op'] == 'channel_to_static')]
    mut('NE-2 pin keys kept', 'NE-2', pin_keys)
    def pin_other_z(g):
        for r in g['rows']:
            if r['row'] == 'NE-2' and r['op'] in ('channel_to_static', 'set'):
                r['value'] = 0.031
    mut('NE-2 pin z off the Unit 3 join value', 'NE-2', pin_other_z)
    # hostile inputs
    tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'probe-fill.json')
    for name, body in (('missing file', None), ('empty file', ''), ('malformed JSON', '{"rows": ['),
                       ('rows not a list', '{"rows": {}}'), ('rows empty', '{"rows": []}'),
                       ('row group missing', json.dumps({'rows': [r for r in f['rows'] if r['row'] != 'BC-2']})),
                       ('duplicate row', json.dumps({'rows': f['rows'] + [f['rows'][0]]})),
                       ('unhashable match', json.dumps({'rows': f['rows'] + [{'row': 'BC-1', 'target': 'look.json', 'op': 'replace_keys', 'match': {'owner': ['x'], 'path': 'p', 'index': 0}}]}))):
        if os.path.exists(tmp):
            os.remove(tmp)
        if body is not None:
            open(tmp, 'w').write(body)
        try:
            load_fill(tmp)
            caught.append((name, False, 'ACCEPTED (HOLE)'))
        except L.Refused as e:
            caught.append((name, True, 'refused by name: %s' % e))
    if os.path.exists(tmp):
        os.remove(tmp)
    for n, ok, why in caught:
        print('PROBE %-40s %s  %s' % (n, 'CAUGHT' if ok else 'MISSED', why[:160]))
    allc = all(ok for _, ok, _ in caught)
    print('ROWS-A PROBES', 'PASS' if allc else 'FAIL', '%d/%d caught' % (sum(ok for _, ok, _ in caught), len(caught)))
    return allc


if __name__ == '__main__':
    try:
        ok = probes() if '--probes' in sys.argv else live()
    except L.Refused as e:
        print('REFUSED by name:', e); sys.exit(2)
    sys.exit(0 if ok else 1)
