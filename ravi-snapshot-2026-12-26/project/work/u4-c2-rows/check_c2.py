"""U4-C2-ROWS proof: one check per C2 row. Each check is judged on two worlds:
  v3   = current spec (unit4-build/spec, read only; v3-derived where a v3 value is the defect) + v3 dump facts
  fill = the same spec with unit4-build/spec-c2-fill.json applied by c2lib.apply (the merge semantics)
Expected: rows whose v3 value is the defect FAIL on v3 and PASS on fill; keep/assert rows PASS on both.
cwd PROJ: render-slot/cpulock --job U4-C2-ROWS -- nice -n 15 python3 work/u4-c2-rows/check_c2.py [--fill PATH] | tee work/u4-c2-rows/check.log
Exit 0 only when every row matches its expectation. Refuses (rc 2) on missing/malformed inputs."""
import argparse, copy, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2lib as L
S = L.S

def find(lst, owner, path, index):
    h = [c for c in lst if c['owner'] == owner and c['path'] == path and c['index'] == index]
    return h[0] if len(h) == 1 else None

def first_drawn(spec, obj, keys_owner=None):
    """first frame the object is drawn: hide runs start AND (if scale keyed) scale > 1e-3 at that frame."""
    runs = spec['u4-hide-render.json']['objects'][obj]['runs']
    return runs[0][0]

def settle(keys, f0, f1, frac=0.95):
    hold = max(L.evalc(keys, f) for f in range(f0, f1))
    for f in range(f0, f1):
        if L.evalc(keys, f) >= frac * hold:
            return f
    return None

# ------------------------------------------------------------------ checks: (name, fn(spec, ctx) -> (ok, detail), expect_v3)
def c_so2(sp, x):
    b040 = x['wf']['B040']['take_start']
    bad = []
    for n in x['fill']['derived']['SO-2']['family']:
        r = sp['u4-hide-render.json']['objects'][n]['runs'][0][0]
        if r < b040:
            bad.append((n, r))
    k = find(sp['anim.json']['channels'], 'B040', 'scale', 0)['keys']
    drawn = [f for f in range(670, 702) if L.evalc(k, f) > 1e-3]
    full = min(f for f in range(670, 702) if L.evalc(k, f) >= 1 - 1e-6)
    ok = not bad and drawn[0] >= b040 and full == 696
    return ok, 'B040 onset %d; members drawn early %s; scale>1e-3 from f%d; full f%d (flash 696)' % (b040, bad, drawn[0], full)

def c_diff(id_):
    def f(sp, x):
        ids = [d['id'] for d in sp['intended-differences.json']['differences']]
        return id_ in ids, 'intended difference %r %s' % (id_, 'present' if id_ in ids else 'absent')
    return f

def c_vp3(sp, x):
    k = find(sp['anim.json']['channels'], 'Flash', 'scale', 0)['keys']
    F = min(f for f in range(680, 720) if L.evalc(k, f) >= 1 - 1e-6)
    s = sp['sound.json']['mix']['shutter'][0][1]
    return s == (F - 1) * 1600 + 3243, 'flash full f%d, shutter sample %d, rule %d' % (F, s, (F - 1) * 1600 + 3243)

def c_bt3(sp, x):
    pr = 'B040 | Photograph'
    k = find(sp['anim.json']['channels'], pr, 'scale', 0)['keys']
    st = settle(k, 707, 778)
    we = x['fill']['derived']['print']['word_end']
    return st is not None and st <= we, 'print settle f%s (first frame >= 0.95 x hold, kit eval_fcurve); "picture" ends f%d' % (st, we)

def c_ps2(sp, x):
    pr = 'B040 | Photograph'; lay = sp['layout.json']['objects']; o = lay[pr]
    d = x['fill']['derived']['print']
    cam = L.spec('camera.json')['object']
    probs = []
    if o['parent'] is not None:
        probs.append('print parent %r' % o['parent'])
    if max(abs(a - b) for a, b in zip(o['loc'], d['loc'])) > 1e-6:
        probs.append('loc %s != v5 %s' % (o['loc'], d['loc']))
    for n in ('Photo | rim', 'Photo | paper', 'Photo | Full frame'):
        if lay[n]['parent'] != pr:
            probs.append('%s parent %r' % (n, lay[n]['parent']))
    for n in ('B040', 'Flash'):
        if lay[n]['parent'] != cam:
            probs.append('%s not on camera' % n)
    # on-screen box: world corners of the print at the hold vs the v5 dump world corners
    m5, mw5 = x['v5'][0], x['v5'][1]
    H = d['hold_frame']
    k = [find(sp['anim.json']['channels'], pr, 'scale', i)['keys'] for i in range(3)]
    s = np.array([L.evalc(kk, H) for kk in k])
    rx, ry, rz = o['rot_euler']
    import math
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    R = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    Mspec = np.eye(4); Mspec[:3, :3] = R * s; Mspec[:3, 3] = o['loc']
    if o['parent'] is not None:
        Mspec = x['cam'] @ Mspec
    Mv5 = L.M4(mw5[H - 1, L.oi(m5, pr)])
    err = float(np.abs(Mspec - Mv5).max())
    if err > 1e-4:
        probs.append('spec world matrix at f%d differs from dump-v5 by %.3g' % (H, err))
    return not probs, 'world-matrix err vs v5 %.2g; %s' % (err, probs or 'parent None, v5 loc, parts on print, viewfinder/flash on camera')

def c_img(sp, x):
    ph = sp['photo.json']; cf = x['fill']['derived']['IMG']['capture_frame']
    ok = ph['capture_frame'] == cf and isinstance(ph['capture_source'], str) and not str(ph['capture_source']).startswith('TODO') \
        and ph['images'] == {'draft': 'B040-exposure-draft.png', 'final': 'B040-exposure-final.png'}
    return ok, 'capture_frame %r (derived %d), source %s, images %s' % (ph['capture_frame'], cf, str(ph['capture_source'])[:30], ph['images'])

def c_ne4(sp, x):
    plan = x['fill']['derived']['NE-4']['plan']
    probs = []
    for b, pl in plan.items():
        for mat in ('Map | %s | edge' % b, 'Map | %s | line' % b):
            k = find(sp['look.json']['params'], mat, 'nodes["Body"].inputs[0].default_value', 0)['keys']
            foc = x['FOC'][0]; ctx = x['CTX'][0]
            for f, r in pl:
                v = L.evalc(k, f); want = foc if r == 'F' else ctx
                if abs(v - want) > 2e-3:
                    probs.append('%s f%d %.4f want %s' % (mat, f, v, r))
    return not probs, 'focus on words: %d mismatches %s' % (len(probs), probs[:4])

def c_ne5(sp, x):
    r = sp['u4-hide-render.json']['objects']['Fleet | Houseboat.001']['runs'][0][0]
    w = L.word(x['wf'], 'B044', 'houseboat')
    return abs(r - w) <= 15, 'houseboat shape first drawn f%d, word "houseboat" f%d' % (r, w)

def c_rd(sp, x):
    probs = []
    for owner, path, idx, n0, n1, err in x['fill']['derived']['RD-C2C3']:
        c = find(sp['anim.json']['channels'], owner, path, idx)
        if len(c['keys']) > 12:
            probs.append('%s %s[%d] %d keys' % (owner, path, idx, len(c['keys'])))
    v3n = [find(x['v3spec']['anim.json']['channels'], o, p, i) for o, p, i, *_ in x['fill']['derived']['RD-C2C3']]
    # motion equality: fill keys reproduce v3 curve at every integer frame
    worst = 0.0
    for (o, p, i, *_), c0 in zip(x['fill']['derived']['RD-C2C3'], v3n):
        c1 = find(sp['anim.json']['channels'], o, p, i)
        for f in range(int(c0['keys'][0]['co'][0]) - 2, int(c0['keys'][-1]['co'][0]) + 3):
            worst = max(worst, abs(L.evalc(c1['keys'], f) - L.evalc(c0['keys'], f)))
    if worst > 1e-4:
        probs.append('motion changed by %.3g' % worst)
    return not probs, 'dense channels left %s; worst motion change vs v3 %.2g' % (probs, worst)

def c_rdj16(sp, x):
    led = sp['leaders.json']; items = [i for i in led['items'] + led.get('more_items', []) if 'cutter' in i['id'].lower()]
    keyed = [c['owner'] for c in sp['anim.json']['channels'] if any(i['id'] in (c['owner'] or '') for i in items)]
    return bool(items) and not keyed, 'cutter leader items %s; keyed channels on them %s' % ([i['id'] for i in items], keyed)

def c_patrol(sp, x):
    w = x['fill']['derived']['PATROL']
    return w['v3_worst'][0] - w['move_bound_px'] >= 8, 'v3 clearance %.1f px - move bound %.1f px >= 8' % (w['v3_worst'][0], w['move_bound_px'])

def c_req(row, owner):
    def f(sp, x):
        hits = [e for e in x['fill']['entries'] if e['row'] == row and e['op'] == 'requirement' and e['value']['owner'] == owner]
        return bool(hits), 'requirement for %s owned by %s: %d entries' % (row, owner, len(hits))
    return f

CHECKS = [
    ('SO-2', c_so2, False), ('SO-2 diff', c_diff('viewfinder-on-words'), False),
    ('CF-4', c_diff('shutter-blades-from-edges'), False),
    ('VP-3', c_vp3, True),
    ('BT-3', c_bt3, False),
    ('PS-2/REFV5-3', c_ps2, True),       # merged into spec by U4-SPEC-MERGE before this fill; fill asserts it
    ('IMG', c_img, False),
    ('NE-3', c_diff('question-stillness-b041'), False),
    ('NE-4', c_ne4, False),
    ('NE-5', c_ne5, True),
    ('RD-C2C3', c_rd, False),
    ('RD-J16', c_rdj16, True),
    ('U4-G11-PATROL', c_patrol, True),
    ('NE-6 owner', c_req('NE-6', 'U4-GEN-C2'), None), ('PA-3 owner', c_req('PA-3', 'U4-GEN-C2'), None),
    ('ROUNDTRIP owner', c_req('ROUNDTRIP', 'U4-GEN-C2'), None), ('IMG apply owner', c_req('IMG', 'U4-GEN-C2'), None),
    ('NE-4 axis owner', c_req('NE-4', 'U4-KIT-GRID-AXES'), None),
]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--fill', default=L.FILL); a = ap.parse_args()
    try:
        fill = L.J(a.fill)
        if not isinstance(fill.get('entries'), list) or not fill['entries']:
            raise L.Refused('fill entries missing/empty')
        for e in fill['entries']:
            if not isinstance(e, dict) or e.get('op') not in L.OPS or 'row' not in e:
                raise L.Refused('fill entry malformed: %r' % (str(e)[:120],))
            if e['op'] != 'requirement' and (not e.get('target') or ('select' not in e)):
                raise L.Refused('entry %s has no target/select' % e['row'])
        v3 = L.load_specs()
        filled = L.apply(fill['entries'], v3)
        m3, mw3, p3, ch3 = L.dump('v3'); v5 = L.dump('v5')
        ra = L.J(os.path.join(L.U4, 'spec-rows-A-fill.json'))['values']
        ctx = {'fill': fill, 'wf': L.word_frames(), 'v5': v5, 'v3spec': v3, 'FOC': ra['focus_rgb_linear'], 'CTX': ra['context_rgb_linear'],
               'cam': L.M4(mw3[749, L.oi(m3, m3['camera_key_exact'])])}
    except (L.Refused, KeyError) as e:
        print('REFUSED', e); sys.exit(2)
    bad = 0
    for name, fn, exp_v3 in CHECKS:
        try:
            ok3, d3 = fn(v3, ctx) if exp_v3 is not None else (None, '-')
        except Exception as e:
            ok3, d3 = False, 'error %r' % e
        okf, df = fn(filled, ctx)
        good = okf and (exp_v3 is None or ok3 == exp_v3)
        bad += not good
        print('%-4s %-16s v3=%-5s fill=%-5s | v3: %s | fill: %s' % ('OK' if good else 'BAD', name,
              {True: 'PASS', False: 'FAIL', None: 'n/a'}[ok3], 'PASS' if okf else 'FAIL', d3, df))
    # U4-C2-ROWS-REDO (REV-U4-C2-ROWS must-fix 1+2, worker_build rule 10): every NE-4 splice channel judged per frame 1..1962
    # vs the pinned baseline (spec-before + v3 dump): C3 unchanged, C1/C3 of the merge target unmoved, v3 events carried, plan held
    sys.path.insert(0, os.path.join(L.PROJ, 'work/u4-c2-rows-redo'))
    import check_splice_frames as CSF
    try:
        # a fill with its NE-4 splice dropped is a bad NE-4 row (rc 1), not a refused input
        sf = (CSF.judge(fill, verbose=False) if any(e.get('op') == 'splice_keys' for e in fill['entries'] if isinstance(e, dict))
              else ['no NE-4 splice_keys entries in the fill'])
    except (L.Refused, KeyError, TypeError) as e:
        print('REFUSED splice frames:', e); sys.exit(2)
    bad += bool(sf)
    print('%-4s %-16s fill=%-5s | per-frame f1-1962, %d splice channels: %s' % ('BAD' if sf else 'OK', 'NE-4-FRAMES',
          'FAIL' if sf else 'PASS', sum(1 for e in fill['entries'] if e.get('op') == 'splice_keys'),
          '; '.join(x[:120] for x in sf[:4]) or '0 failures (full table: work/u4-c2-rows-redo/check_splice.log)'))
    print('ROWS', len(CHECKS) + 1, 'BAD', bad)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()
