"""U4-C1-ROWS-A builder: writes unit4-build/spec-rows-A-fill.json (rows OG-4 OG-6 NE-7 BC-1 BC-2 NE-2, C1 f1-680).
cwd PROJ:  python3 work/u4-c1-rows-a/build_rows_a.py   (prints every value it writes; log work/u4-c1-rows-a/build.log)
Sources: v3 Blender-evaluated dump (unit4-build/dump), word frames re-proved from the take WAVs (rows_a_lib.word_frames),
current spec (unit4-build/spec, read only), Unit 3 GEN spec (continuity at the 3->4 join). Never writes spec/."""
import copy, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rows_a_lib as L

OUT = os.path.join(L.U4, 'spec-rows-A-fill.json')
TRANS = 20          # focus in/out ramp, frames: Unit 3 GEN precedent (3229->3251 22 f, 3264->3283 19 f, 1641->1661 20 f)
PEAK_AFTER = 4      # kit/origin_grid.DEFAULT_PEAK_AFTER_WORD (shared pulse look)


def key(f, v, prev=None, nxt=None):
    dl = (f - prev) / 3.0 if prev is not None else 1.0
    dr = (nxt - f) / 3.0 if nxt is not None else 1.0
    return {'co': [float(f), float(v)], 'hl': [f - dl, float(v)], 'hr': [f + dr, float(v)], 'ipo': 'BEZIER',
            'h1': 'AUTO_CLAMPED', 'h2': 'AUTO_CLAMPED'}


def keys_from(pairs):
    fs = [f for f, _ in pairs]
    if fs != sorted(fs) or len(set(fs)) != len(fs):
        raise L.Refused('key frames not strictly increasing: %s' % fs)
    return [key(f, v, fs[i - 1] if i else None, fs[i + 1] if i + 1 < len(fs) else None) for i, (f, v) in enumerate(pairs)]


def find(lst, owner, path, index):
    hit = [c for c in lst if c['owner'] == owner and c['path'] == path and c['index'] == index]
    if len(hit) > 1:
        raise L.Refused('duplicate spec channel %s %s %d' % (owner, path, index))
    return hit[0] if hit else None


def main():
    log = []
    P = lambda *a: (log.append(' '.join(str(x) for x in a)), print(*a))
    m, mw, pres, ch = L.dump()
    wf = L.word_frames()
    look = L.J(os.path.join(L.SPEC, 'look.json'))['params']
    anim = L.J(os.path.join(L.SPEC, 'anim.json'))
    hide = L.J(os.path.join(L.SPEC, 'u4-hide-render.json'))['objects']
    look3 = L.J(os.path.join(L.PROJ, 'unit3-build/spec/look.json'))['params']
    anim3 = L.J(os.path.join(L.PROJ, 'unit3-build/spec/anim.json'))
    arrows = L.J(os.path.join(L.SPEC, 'arrows.json'))
    rows = []

    for b, v in wf.items():
        P('WORDS', b, 'orig_take_start', v['orig_take_start'], 'take_start', v['take_start'], 'onsets', v['onsets'],
          'residual', v['residual'])

    # ---------------- colours from the dump (never typed) ----------------
    def rgb(mat, node, f):
        return [float(L.chan(m, ch, 'look|mat|%s|nodes["%s"].inputs[0].default_value|%d' % (mat, node, i))[f - 1]) for i in range(3)]
    FOC = rgb('Map | speedboat | edge', 'Body', 1)
    CTX = rgb('Map | canoe | edge', 'Body', 1)
    CREAM = rgb('Map | houseboat | tablet', 'Body', 1)
    DIM = rgb('Map | canoe | tablet', 'Body', 300)
    sys.path.insert(0, os.path.join(L.PROJ, 'kit'))
    import style, labels
    for nm, got, hx in (('focus', FOC, style.FOCUS), ('context', CTX, style.CONTEXT), ('cream', CREAM, style.LABEL_CARD)):
        want = labels._srgb(hx)[:3]
        d = max(abs(a - b) for a, b in zip(got, want))
        P('COLOUR', nm, [round(x, 4) for x in got], 'kit', hx, 'maxdiff', round(d, 4))
        if d > 0.01:
            raise L.Refused('dump %s colour differs from kit %s by %.4f' % (nm, hx, d))
    P('COLOUR dim tablet (v3 canoe tablet f300)', [round(x, 4) for x in DIM])

    # ---------------- word frames used ----------------
    w_speedboat = L.word(wf, 'B037', 'speedboat')
    w_houseboat = L.word(wf, 'B037', 'houseboat')
    b038 = wf['B038']['take_start']
    b039 = wf['B039']['take_start']
    w_speed1 = L.word(wf, 'B037', 'speed')            # 'a reference speed.'
    w_speed2 = L.word(wf, 'B038', 'Speed')            # 'Speed changes ...'
    P('WORDFRAMES speedboat', w_speedboat, 'houseboat', w_houseboat, 'B038_onset', b038, 'B039_onset', b039,
      'speed1', w_speed1, 'speed2', w_speed2)

    # ---------------- BC-1 / NE-7: focus keys per boat (edge + line materials) ----------------
    # Unit 3 GEN end state (join continuity): read last key of each material in unit3 look.json
    def u3_last(mat):
        c = [x for x in look3 if x['owner'] == mat and x['path'].startswith('nodes["Body"]') and x['keys']]
        if len(c) != 3:
            raise L.Refused('Unit 3 GEN look has no Body RGB keys for %r' % mat)
        return [sorted(c, key=lambda x: x['index'])[i]['keys'][-1]['co'][1] for i in range(3)]
    sp_join, hb_join = u3_last('Map | speedboat | edge'), u3_last('Map | houseboat | edge')
    P('JOIN unit3 end speedboat edge', [round(x, 4) for x in sp_join], 'houseboat edge', [round(x, 4) for x in hb_join])
    for nm, j in (('speedboat', sp_join), ('houseboat', hb_join)):
        if max(abs(a - b) for a, b in zip(j, FOC)) > 1e-3:
            raise L.Refused('Unit 3 end %s edge is not focus: plan assumes focus at the join' % nm)
    plan = {
        # (frame, role) per boat; role F/C; B036 discusses no boat -> ease out of the join focus
        'speedboat': [(1, 'F'), (1 + TRANS, 'C'), (w_speedboat, 'C'), (w_speedboat + TRANS, 'F'),
                      (b039, 'F'), (b039 + TRANS, 'C'), (680, 'C')],
        'houseboat': [(1, 'F'), (1 + TRANS, 'C'), (w_houseboat, 'C'), (w_houseboat + TRANS, 'F'),
                      (b038, 'F'), (b038 + TRANS, 'C'), (680, 'C')],
    }
    P('TRANSITION frames', TRANS, 'PEAK_AFTER_WORD', PEAK_AFTER, 'C1 range', '%d-%d' % L.C1)
    P('PLAN speedboat', plan['speedboat']); P('PLAN houseboat', plan['houseboat'])
    sheen = arrows['map_arrows']['items']
    sp_arrow = [e for e in sheen if e['id'] == 'speedboat'][0]['material']
    hb_arrow = [e for e in sheen if e['id'] == 'houseboat'][0]['material']
    def mats(mat_entry):
        out = []
        for k in ('shaft', 'head'):
            v = mat_entry[k]; out += v if isinstance(v, list) else [v]
        return out
    role_mats = {
        'speedboat': ['Map | speedboat | edge', 'Map | speedboat | line'] + mats(sp_arrow),
        'houseboat': ['Map | houseboat | edge', 'Map | houseboat | line', 'Map | houseboat | line | glow C6'] + mats(hb_arrow),
    }
    for b in role_mats:
        role_mats[b] = list(dict.fromkeys(role_mats[b]))
    P('ROLE MATERIALS speedboat', len(role_mats['speedboat']), 'houseboat', len(role_mats['houseboat']))

    def colour_rows(row_id, mat, pairs, node_list=('Body', 'Bounce')):
        for node in node_list:
            path = 'nodes["%s"].inputs[0].default_value' % node
            for i in range(3):
                cur = find(look, mat, path, i)
                tail = [k for k in (cur['keys'] if cur and cur.get('keys') else []) if k['co'][0] > L.C1[1]]
                ks = keys_from([(f, val[i]) for f, val in pairs]) + copy.deepcopy(tail)
                rows.append({'row': row_id, 'target': 'look.json', 'list': 'params',
                             'match': {'owner': mat, 'path': path, 'index': i},
                             'op': 'replace_keys' if cur else 'add_param',
                             'template': None if cur else {'action': 'Shader NodetreeAction', 'owner_kind': 'MATERIAL',
                                                            'data': None, 'extend': 'CONSTANT', 'source': 'U4-C1-ROWS-A',
                                                            'prop': 'look|%s|%s|0|%d' % (mat, node, i)},
                             'keys': ks, 'kept_v3_keys_after_c1': len(tail), 'fix': 'U4-C1-ROWS-A ' + row_id})
    for b, pl in plan.items():
        pairs = [(f, FOC if r == 'F' else CTX) for f, r in pl]
        for mat in role_mats[b]:
            colour_rows('BC-1' if mat.endswith(('edge', 'line', 'glow C6')) else 'BC-1', mat, pairs)
    # NE-7 is the timing of the speedboat/houseboat focus-in keys above (on their words); recorded as its own row
    rows.append({'row': 'NE-7', 'target': 'look.json', 'op': 'note_same_keys_as_BC-1',
                 'value': {'speedboat_focus_in': [w_speedboat, w_speedboat + TRANS],
                           'houseboat_focus_in': [w_houseboat, w_houseboat + TRANS]},
                 'source': 'B037 words speedboat f%d / houseboat f%d (take onsets, rows_a_lib.word_frames)' % (w_speedboat, w_houseboat)})

    # ---------------- BC-2: tablets full cream exactly when focus ----------------
    boats = sorted({e['id'] for e in sheen} | {'cutter'})
    for b in boats:
        mat = 'Map | %s | tablet' % b
        if b in plan:
            pairs = [(f, CREAM if r == 'F' else DIM) for f, r in plan[b]]
        else:
            first = CREAM if b in ('canoe', 'carrack', 'coracle', 'galleon', 'hovercraft', 'kayak', 'longship', 'runabout',
                                   'trireme', 'yacht') else DIM   # Unit 3 shared boats join full cream; cutter is new
            if first is CREAM:
                j = u3_last(mat)
                if max(abs(a - c) for a, c in zip(j, CREAM)) > 1e-3:
                    raise L.Refused('Unit 3 end %s is not full cream' % mat)
                pairs = [(1, CREAM), (1 + TRANS, DIM), (680, DIM)]
            else:
                pairs = [(1, DIM), (680, DIM)]
        P('TABLET', b, [(f, 'cream' if v is CREAM else 'dim') for f, v in pairs])
        for node in ('Body', 'Bounce'):
            path = 'nodes["%s"].inputs[0].default_value' % node
            for i in range(3):
                cur = find(look, mat, path, i)
                if cur is None:
                    raise L.Refused('spec look has no %s %s %d (tablet channel the build keys)' % (mat, path, i))
                tail = [k for k in (cur['keys'] or []) if k['co'][0] > L.C1[1]]
                rows.append({'row': 'BC-2', 'target': 'look.json', 'list': 'params',
                             'match': {'owner': mat, 'path': path, 'index': i}, 'op': 'replace_keys',
                             'keys': keys_from([(f, v[i]) for f, v in pairs]) + copy.deepcopy(tail),
                             'kept_v3_keys_after_c1': len(tail), 'fix': 'U4-C1-ROWS-A BC-2'})

    # ---------------- OG-6: speed grid extent (one constant size, graphics-safe on every C1 pose) ----------------
    g = L.J(os.path.join(L.DUMP, 'geom-v3.json'))['meshes']
    lines = L.grid_lines(m)
    pi = L.obj(m, 'B037 | Suspended XY')
    ci, lens, sens = L.camera(m, mw, ch, 300)
    camk = L.obj(m, m['camera_key_exact'])
    cdrift = float(max(np.abs(np.asarray(mw[f - 1, camk]) - np.asarray(mw[299, camk])).max() for f in range(97, 681)))
    P('CAMERA hold f97-680 max matrix drift', cdrift)
    if cdrift > 1e-6:
        raise L.Refused('camera not held over f97-680; one-camera extent proof invalid')
    ts = np.arange(76, 681)          # every v3 plane pose that any C1 fill frame (>=143, SO-1 shift) can show
    Pm = L.m4(mw[ts - 1, pi])
    REF = 300
    inv = np.linalg.inv(L.m4(mw[REF - 1, pi]))
    E = {}
    for n in lines:
        i = L.obj(m, n); rel = inv @ L.m4(mw[REF - 1, i])
        b = g[n]['base']; lo, hi = np.array(b['bbox_min']), np.array(b['bbox_max']); ax = int(np.argmax(hi - lo))
        sc = np.linalg.norm(rel[:3, :3], axis=0)
        if abs(sc[ax] - 1) > 1e-4:
            raise L.Refused('%s not at full length at f%d (scale %s)' % (n, REF, sc))
        ends = []
        for s in (lo[ax], hi[ax]):
            p = np.zeros(3); p[ax] = s; ends.append((rel @ np.r_[p, 1])[:3])
        E[n] = dict(ends=np.array(ends), axis=ax, loc=[float(x) for x in rel[:3, 3]])
        if not n.startswith('B037 | Parallel to ') and max(abs(x) for x in E[n]['loc']) > 1e-6:
            raise L.Refused('%s (axis line under its own empty) not at the grid origin; delta_location frame differs' % n)

    def margin(k, names=lines):
        worst = (1e9, None, None)
        for n in names:
            pts = k * E[n]['ends']
            wp = np.einsum('tij,cj->tci', Pm[:, :3, :3], pts) + Pm[:, None, :3, 3]
            px, d = L.project(ci, lens, sens, wp)
            if not (d > 0.1).all():
                raise L.Refused('line end behind camera: %s' % n)
            mg = np.minimum(np.minimum(px[..., 0] - L.SAFE_X, L.W - L.SAFE_X - px[..., 0]),
                            np.minimum(px[..., 1] - L.SAFE_Y, L.H - L.SAFE_Y - px[..., 1]))
            a = np.unravel_index(np.argmin(mg), mg.shape)
            if mg[a] < worst[0]:
                worst = (float(mg[a]), n, int(ts[a[0]]))
        return worst
    lo_k, hi_k = 0.05, 1.0
    for _ in range(40):
        mid = (lo_k + hi_k) / 2
        (lo_k, hi_k) = (mid, hi_k) if margin(mid)[0] >= 0 else (lo_k, mid)
    K = float(np.floor(lo_k * 1000) / 1000)
    mk, wn, wt = margin(K)
    m1 = margin(1.0)
    P('OG6 v3 k=1 worst safe-margin px', round(m1[0], 1), m1[1], 'v3 pose f%d' % m1[2])
    P('OG6 k', K, 'worst safe-margin px', round(mk, 2), wn, 'v3 pose f%d' % wt)
    for n in lines:
        ax = E[n]['axis']; loc = E[n]['loc']
        for i in range(3):
            rows.append({'row': 'OG-6', 'target': 'anim.json', 'list': 'static', 'op': 'add_static',
                         'match': {'owner': n, 'path': 'delta_scale', 'index': i},
                         'value': K if i == ax else 1.0,
                         'template': {'action': n + 'Action', 'owner_kind': 'OBJECT', 'data': None, 'extend': 'CONSTANT',
                                      'source': 'U4-C1-ROWS-A', 'fix': 'U4-C1-ROWS-A OG-6', 'keys': None}})
            rows.append({'row': 'OG-6', 'target': 'anim.json', 'list': 'static', 'op': 'add_static',
                         'match': {'owner': n, 'path': 'delta_location', 'index': i},
                         'value': (K - 1.0) * loc[i],
                         'template': {'action': n + 'Action', 'owner_kind': 'OBJECT', 'data': None, 'extend': 'CONSTANT',
                                      'source': 'U4-C1-ROWS-A', 'fix': 'U4-C1-ROWS-A OG-6', 'keys': None}})
    for n in lines:
        if find(anim['channels'] + anim['static'], n, 'delta_scale', 0) or find(anim['channels'] + anim['static'], n, 'delta_location', 0):
            raise L.Refused('%s already has delta channels in spec; OG-6 would collide' % n)

    # ---------------- OG-4: speed grid pulses peak on the word 'speed' (B037 'reference speed', B038 'Speed changes') ----------------
    pulses = [('B037 | Radial light', 'B037 | Radial light edge', 'Speed grid | Passing light 153', w_speed1),
              ('B037 | Radial light.001', 'B037 | Radial light edge.001', 'Speed grid | Passing light 452', w_speed2)]
    for ring, edge, glow, w in pulses:
        gl = [find(look, glow, 'nodes["Glow"].inputs[0].default_value', i) for i in range(3)]
        if any(c is None or not c['keys'] for c in gl):
            raise L.Refused('glow keys missing for %s' % glow)
        peak_old = int(round(max(gl[0]['keys'], key=lambda k: k['co'][1])['co'][0]))
        peak_new = w + PEAK_AFTER
        d = peak_new - peak_old
        P('OG4', ring, 'glow peak v3/spec f%d -> f%d (word f%d + %d), shift %+d' % (peak_old, peak_new, w, PEAK_AFTER, d))
        for c in gl:
            ks = copy.deepcopy(c['keys'])
            for k in ks:
                for h in ('co', 'hl', 'hr'):
                    k[h][0] += d
            rows.append({'row': 'OG-4', 'target': 'look.json', 'list': 'params', 'op': 'replace_keys',
                         'match': {'owner': glow, 'path': c['path'], 'index': c['index']}, 'keys': ks,
                         'fix': 'U4-C1-ROWS-A OG-4'})
        for ob in (ring, edge):
            for i in range(3):
                c = find(anim['channels'], ob, 'scale', i)
                if c is None:
                    raise L.Refused('ring scale channel missing %s %d' % (ob, i))
                ks = copy.deepcopy(c['keys'])
                for k in ks:
                    for h in ('co', 'hl', 'hr'):
                        k[h][0] += d
                    if i < 2:                       # ring radius in the grid plane follows the grid size (OG-6)
                        for h in ('co', 'hl', 'hr'):
                            k[h][1] *= K
                rows.append({'row': 'OG-4', 'target': 'anim.json', 'list': 'channels', 'op': 'replace_keys',
                             'match': {'owner': ob, 'path': 'scale', 'index': i}, 'keys': ks,
                             'fix': 'U4-C1-ROWS-A OG-4 (+OG-6 radius x%.3f)' % K})
            runs = hide[ob]['runs']
            new = [[a + d, b + d] for a, b in runs]
            rows.append({'row': 'OG-4', 'target': 'u4-hide-render.json', 'op': 'replace_runs',
                         'match': {'object': ob}, 'value': new, 'was': runs})
            P('OG4 hide runs', ob, runs, '->', new)

    # ---------------- NE-2: speedboat pin stays on its tray mark (no z keys) ----------------
    pin = 'Map pin | speedboat'
    u3 = [c for c in anim3['channels'] + anim3['static'] if c['owner'] == pin and c['path'] == 'location' and c['index'] == 2]
    if len(u3) != 1 or u3[0].get('keys'):
        raise L.Refused('Unit 3 GEN pin z is not one static value')
    z = float(u3[0]['value'])
    zf1 = float(find(anim['channels'], pin, 'location', 2)['keys'][0]['co'][1])
    P('NE2 pin z static', z, '(Unit 3 GEN static value; v3 f1 value', zf1, ')')
    if abs(z - zf1) > 1e-6:
        raise L.Refused('pin z at the join differs between Unit 3 GEN and v3 f1')
    rows.append({'row': 'NE-2', 'target': 'anim.json', 'op': 'channel_to_static',
                 'match': {'owner': pin, 'path': 'location', 'index': 2}, 'value': z,
                 'template': {'action': find(anim['channels'], pin, 'location', 2)['action'], 'owner_kind': 'OBJECT',
                              'data': None, 'extend': 'CONSTANT', 'source': 'U4-C1-ROWS-A', 'fix': 'U4-C1-ROWS-A NE-2',
                              'keys': None}})
    rows.append({'row': 'NE-2', 'target': 'layout.json', 'op': 'set', 'match': {'object': pin, 'field': 'loc', 'index': 2},
                 'value': z})
    rows.append({'row': 'NE-2', 'target': 'anim.json', 'op': 'owned_elsewhere',
                 'value': 'card lift as sparse eased keys = RD-J28, owner U4-C1-ROWS-B (spec-rows-B-fill.json)'})

    out = {
        'job': 'U4-C1-ROWS-A',
        'status': 'fill only; U4-SPEC-MERGE applies each row to its target spec file (this job never writes spec/)',
        'scope': 'C1 frames 1-680 on the 1962 basis; keys after f680 are the current spec keys carried unchanged',
        'apply': {
            'replace_keys': 'find the one entry in <target>[list] with owner/path/index == match; set its keys to `keys`',
            'add_param': 'no entry exists: append template + match + keys to look.json params',
            'add_static': 'append template + match + {value} to anim.json static (refuse if the owner/path/index exists)',
            'channel_to_static': 'remove the anim.json channels entry with match; append template + match + {value} to static',
            'replace_runs': 'u4-hide-render.json objects[match.object].runs = value',
            'set': 'layout.json objects[match.object][field][index] = value',
            'note_same_keys_as_BC-1': 'no write; NE-7 timing is carried by the BC-1 focus-in keys',
            'owned_elsewhere': 'no write here',
        },
        'values': {'focus_rgb_linear': FOC, 'context_rgb_linear': CTX, 'tablet_cream': CREAM, 'tablet_dim': DIM,
                   'transition_frames': TRANS, 'grid_size_factor_OG6': K, 'pulse_words': [w_speed1, w_speed2],
                   'pulse_peaks': [w_speed1 + PEAK_AFTER, w_speed2 + PEAK_AFTER], 'pin_z': z,
                   'word_frames': {b: v['words'] for b, v in wf.items()}},
        'rows': rows,
    }
    json.dump(out, open(OUT, 'w'), indent=1)
    import collections
    P('ROWS', len(rows), dict(collections.Counter(r['row'] for r in rows)))
    P('WROTE', os.path.relpath(OUT, L.PROJ))


if __name__ == '__main__':
    try:
        main()
    except L.Refused as e:
        print('REFUSED by name:', e); sys.exit(2)
