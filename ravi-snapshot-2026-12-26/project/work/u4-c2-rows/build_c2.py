"""U4-C2-ROWS builder: writes unit4-build/spec-c2-fill.json (C2 frames 681-1298, 1962 basis). Never writes spec/.
cwd PROJ:  render-slot/cpulock --job U4-C2-ROWS -- nice -n 15 python3 work/u4-c2-rows/build_c2.py | tee work/u4-c2-rows/build.log
Every value printed (P ...) with its source. Rows: SO-2 CF-4 VP-3 BT-3 PS-2(+REFV5-3) IMG NE-3 NE-4 NE-6 RD-J16 RD-C2C3
U4-G11-PATROL NE-5 PA-3 + TODO rows owned by U4-PHOTO-C2 (photo.capture_frame/source) and ROUNDTRIP (C2 part)."""
import copy, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c2lib as L
sys.path.insert(0, os.path.join(L.PROJ, 'unit3-build'))
import check_photo_reexpose as CPR     # derive_capture_frame (locked Unit 3 method), roots re-pointed to Unit 4 names
sys.path.insert(0, os.path.join(L.PROJ, 'work/u4-c2-rows-redo'))
import ne4_carry as NC              # U4-C2-ROWS-REDO: baseline events + boundary hold for NE-4 splices
NC_BASE = NC.base_look()['params']   # pinned work/u4-spec-merge/spec-before/look.json

def P(*a):
    print(*a, flush=True)

S = L.S
entries = []
def E(row, op, target=None, select=None, value=None, reason='', **kw):
    e = {'row': row, 'op': op, 'target': target, 'select': select, 'value': value, 'reason': reason}
    e.update(kw); entries.append(e); return e

def find(lst, owner, path, index):
    h = [c for c in lst if c['owner'] == owner and c['path'] == path and c['index'] == index]
    if len(h) != 1:
        raise L.Refused('%d channels %s %s %d' % (len(h), owner, path, index))
    return h[0]

def rescale_seg(keys, i0, i1, new0, new1):
    """Move keys i0 (start) and i1 (end) of one eased segment to frames new0/new1, scaling the handle time
    offsets inside the segment by the length ratio (same ease shape, Free handles kept Free)."""
    ks = copy.deepcopy(keys); a, b = ks[i0], ks[i1]
    r = (new1 - new0) / (b['co'][0] - a['co'][0])
    da = new0 - a['co'][0]; db = new1 - b['co'][0]
    a['hr'] = [S.f32(new0 + (a['hr'][0] - a['co'][0]) * r), a['hr'][1]]
    a['hl'] = [S.f32(new0 + (a['hl'][0] - a['co'][0]) * r), a['hl'][1]]
    b['hl'] = [S.f32(new1 + (b['hl'][0] - b['co'][0]) * r), b['hl'][1]]
    b['hr'] = [S.f32(b['hr'][0] + db), b['hr'][1]]
    a['co'] = [S.f32(new0), a['co'][1]]; b['co'] = [S.f32(new1), b['co'][1]]
    return ks

def main():
    anim, lay, hide = L.spec('anim.json'), L.spec('layout.json'), L.spec('u4-hide-render.json')
    look, snd, photo = L.spec('look.json'), L.spec('sound.json'), L.spec('photo.json')
    m3, mw3, p3, ch3 = L.dump('v3'); m5, mw5, p5, ch5 = L.dump('v5')
    wf = L.word_frames()
    for b in sorted(wf):
        P('WORDS', b, 'take_start', wf[b]['take_start'], 'residual', wf[b]['residual'], wf[b]['words'])
    b040 = wf['B040']['take_start']; b041 = wf['B041']['take_start']; b042 = wf['B042']['take_start']
    b043 = wf['B043']['take_start']; b044 = wf['B044']['take_start']
    cam_name = L.spec('camera.json')['object']
    derived = {}

    # ---------------- SO-2: viewfinder enters on the B040 words (f692), flash/shutter stay (VP-3) ----------------
    vf_root = 'B040'
    kids = sorted(n for n, o in lay['objects'].items() if o.get('parent') == vf_root)
    fam = [vf_root] + kids + sorted(n for n, o in lay['objects'].items() if o.get('parent') in kids)
    P('SO2 viewfinder family (layout descendants of B040)', fam)
    flash_full = None
    fk = find(anim['channels'], 'Flash', 'scale', 0)['keys']
    flash_full = int(next(k['co'][0] for k in fk if abs(k['co'][1] - 1.0) < 1e-6))
    P('SO2 Flash first full frame (spec keys, = v3 dump)', flash_full)
    for idx in range(3):
        c = find(anim['channels'], vf_root, 'scale', idx)
        k = c['keys']
        if [int(x['co'][0]) for x in k] != [681, 696, 701, 702]:
            raise L.Refused('B040 scale keys changed: %s' % [x['co'][0] for x in k])
        if int(k[1]['co'][0]) != flash_full:
            raise L.Refused('viewfinder full frame %s != flash full %d' % (k[1]['co'][0], flash_full))
        new = rescale_seg(k, 0, 1, b040 - 1, flash_full)    # last hidden key on f691 -> first drawn f692 = B040 onset
        v = copy.deepcopy(c); v['keys'] = new; v['source'] = 'U4-C2-ROWS'; v['fix'] = 'U4-C2-ROWS SO-2'
        E('SO-2', 'replace_channel', 'anim.json', {'owner': vf_root, 'path': 'scale', 'index': idx}, v,
          'viewfinder grow starts on B040 onset f%d (was f681, 10 f before narration); full at the flash f%d (VP-3: flash/shutter never move); '
          'the literal "+10 f shift" would put the grow end (706) after the exit key 701 -> invalid order, so only the entrance start moves; ease shape kept (handle offsets x5/15)' % (b040, flash_full))
    for n in fam:
        if n not in hide['objects']:
            raise L.Refused('viewfinder member %r has no hide runs' % n)
        runs = hide['objects'][n]['runs']
        if runs != [[682, 701]]:
            raise L.Refused('%s runs %s' % (n, runs))
        E('SO-2', 'replace_runs', 'u4-hide-render.json', {'object': n}, [[b040, 701]], 'first drawn = B040 onset', was=runs)
    E('SO-2', 'add_difference', 'intended-differences.json', None, {
        'id': 'viewfinder-on-words', 'pattern': 'story order', 'status': 'declared U4-C2-ROWS Dec 26 2026 from SO-2',
        'what': 'viewfinder corners + 02 counter (B040 subtree) first drawn on the B040 words, grow f691->f696 instead of f681->f696',
        'span': '682-691', 'objects': fam, 'proof': 'work/u4-c2-rows/check_c2.py SO-2: first drawn >= B040 onset; full at flash frame',
        'known_bad': 'v3 drawn f682, 10 f before "Let\'s keep a picture"', 'compare': 'judged, never exempted'})
    derived['SO-2'] = {'b040_onset': b040, 'flash_full': flash_full, 'family': fam}

    # ---------------- CF-4: shutter blades out of frame by design ----------------
    blades = sorted(n for n, o in lay['objects'].items() if o.get('parent') == 'Flash')
    P('CF4 blades (layout children of Flash)', blades)
    E('CF-4', 'add_difference', 'intended-differences.json', None, {
        'id': 'shutter-blades-from-edges', 'pattern': 'camera apparatus', 'status': 'declared U4-C2-ROWS Dec 26 2026 from CF-4',
        'what': 'shutter blades start and end outside the frame and close in from the edges (a shutter); not a framing fault',
        'span': '696-707', 'objects': blades, 'proof': 'blade coverage table 0 at 696-697, peak 1.0 at 701, 0 at 705-707 (derive_capture_frame on v3)',
        'known_bad': 'a framing check that flags the blades out of frame', 'compare': 'judged, never exempted'})

    # ---------------- VP-3: shutter sound stays on the flash ----------------
    want = (flash_full - 1) * 1600 + 3243
    P('VP3 shutter sample (F-1)*1600+3243 with F=%d ->' % flash_full, want, 'spec', snd['mix']['shutter'][0][1])
    E('VP-3', 'assert', 'sound.json', {'path': ['mix', 'shutter', 0, 1]}, want,
      'shutter stays locked to the flash (no photo shift); same relation as locked Unit 3 and spec-sound-fill.json')

    # ---------------- PS-2 + REFV5-3 + BT-3: the print is a WORLD object (v5 spot), settles by word end ----------------
    pr = 'B040 | Photograph'
    i3, i5 = L.oi(m3, pr), L.oi(m5, pr)
    ci3 = L.oi(m3, m3['camera_key_exact'])
    cam = [np.asarray(mw3[f - 1, ci3]) for f in range(696, 801)]
    drift = max(float(np.abs(c - cam[0]).max()) for c in cam)
    cam5 = [np.asarray(mw5[f - 1, L.oi(m5, m5['camera_key_exact'])]) for f in range(696, 801)]
    d35 = max(float(np.abs(a - b).max()) for a, b in zip(cam, cam5))
    P('PRINT camera drift f696-800 v3', drift, 'v3 vs v5 camera', d35)
    if drift > 1e-6 or d35 > 1e-6:
        raise L.Refused('camera not held / v3 != v5 over the print life')
    H = 750
    M5 = L.M4(mw5[H - 1, i5]); T5 = M5[:3, 3]; sc5 = np.linalg.norm(M5[:3, :3], axis=0); R5 = M5[:3, :3] / sc5
    ck = find(anim['channels'], pr, 'scale', 0)['keys']
    key_at_H = L.evalc(ck, H)
    K = float(sc5.mean() / key_at_H)
    P('PRINT v5 world loc', T5.tolist(), 'basis scale', sc5.tolist(), 'v3 key at f%d' % H, key_at_H, 'K', K)
    # world-constant check over the life in v5
    tdrift = max(float(np.abs(L.M4(mw5[f - 1, i5])[:3, 3] - T5).max()) for f in range(708, 792))
    P('PRINT v5 translation drift f708-791', tdrift)
    # XYZ euler (R = Rz Ry Rx), verified by reconstruction
    ry = math.asin(-R5[2, 0]); rx = math.atan2(R5[2, 1], R5[2, 2]); rz = math.atan2(R5[1, 0], R5[0, 0])
    def rot(x, y, z):
        cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
        Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]); return Rz @ Ry @ Rx
    rerr = float(np.abs(rot(rx, ry, rz) - R5).max())
    P('PRINT euler XYZ', [rx, ry, rz], 'reconstruction err', rerr)
    if rerr > 1e-5 or tdrift > 1e-5:
        raise L.Refused('print world pose not constant / euler not exact')
    lay_o = lay['objects'][pr]
    # U4-SPEC-MERGE already applied REFV5-3 (spec 20:32 UTC): assert the world pose = v5 dump instead of writing it
    P('PRINT spec layout', lay_o['parent'], lay_o['loc'], lay_o['rot_euler'], lay_o['scale'])
    want_layout = {'parent': None, 'loc': [float(x) for x in T5], 'rot_euler': [rx, ry, rz], 'rot_mode': 'XYZ'}
    for fld, val in want_layout.items():
        cur = lay_o[fld]
        ok = cur == val if not isinstance(val, list) else max(abs(a - b) for a, b in zip(cur, val)) < 1e-6
        if ok:
            E('PS-2', 'assert', 'layout.json', {'path': ['objects', pr, fld]}, cur,
              'REFV5-3 print-world (merged): equals dump-v5 f%d within 1e-6' % H)
        else:
            E('PS-2', 'set', 'layout.json', {'path': ['objects', pr, fld]}, val, 'REFV5-3 print-world from dump-v5 f%d' % H)
    cam_kids = sorted(n for n, o in lay['objects'].items() if o.get('parent') == cam_name)
    P('PS2 camera children in spec layout', cam_kids)
    for n in ('Photo | rim', 'Photo | paper', 'Photo | Full frame'):
        E('PS-2', 'assert', 'layout.json', {'path': ['objects', n, 'parent']}, pr, 'print parts ride the (world) print')
    for n in ('Tag | 02', 'Ink | 02', '02 | enamel'):
        E('PS-2', 'assert', 'layout.json', {'path': ['objects', n, 'parent']}, lay['objects'][n]['parent'],
          '02 counter is a child of the B040 viewfinder in v3 (drawn f682-701 with the corners, never with the print): it stays with the viewfinder, i.e. on camera; '
          'PS-2 wording "rides with the photograph" does not match the dump')
    derived['camera_children'] = cam_kids
    # BT-3: grow end key 719 -> 718 so the rim settles by word end 717; values x K for the world scale
    w_pic_end = None
    ws = wf['B040']['words']; pi = [k for k, (f, w) in enumerate(ws) if w.strip(',.').lower() == 'picture'][0]
    w_pic, w_pic_end = ws[pi][0], ws[pi + 1][0]   # word ends where 'of' starts (same rule as work/u4-beat-timing-audit: end 717)
    P('BT3 picture word', w_pic, 'word end (next onset, beat-timing-audit rule)', w_pic_end)
    for idx in range(3):
        c = find(anim['channels'], pr, 'scale', idx)
        k = c['keys']
        if [int(x['co'][0]) for x in k] != [707, 719, 778, 792]:
            raise L.Refused('print scale keys changed: %s' % [x['co'][0] for x in k])
        new = rescale_seg(k, 0, 1, 707, 718)
        for x in new:
            x['co'][1] = S.f32(x['co'][1] * K); x['hl'][1] = S.f32(x['hl'][1] * K); x['hr'][1] = S.f32(x['hr'][1] * K)
        v = copy.deepcopy(c); v['keys'] = new; v['source'] = 'U4-C2-ROWS'; v['fix'] = 'U4-C2-ROWS BT-3 + REFV5-3'
        E('BT-3', 'replace_channel', 'anim.json', {'owner': pr, 'path': 'scale', 'index': idx}, v,
          'grow end 719->718 (settle 717 <= word end %d); values x K=%.6f (world object at the v5 spot, same on-screen box)' % (w_pic_end, K))
    E('BT-3', 'add_difference', 'intended-differences.json', None, {
        'id': 'print-settle-on-word', 'pattern': 'emphasis lands on its spoken word', 'status': 'declared U4-C2-ROWS Dec 26 2026 from BT-3',
        'what': 'print grow ends f718 (was 719) so it settles by the end of "picture" (f717)', 'span': '707-719', 'objects': [pr],
        'proof': 'check_c2.py BT-3: settle (first frame >= 0.95 of hold) <= 717', 'known_bad': 'v3 settle f718', 'compare': 'judged, never exempted'})
    # print-world difference already declared (print-world, 708-791); record the spot
    E('PS-2', 'assert', 'leaders.json', {'path': ['print', 'parent']}, 'world (not camera)', 'REFV5-3 recorded in the print leader entry (merged)')
    derived['print'] = {'loc': [float(x) for x in T5], 'rot_euler': [rx, ry, rz], 'K': K, 'hold_frame': H, 'word_end': w_pic_end}

    # ---------------- IMG / U4-PHOTO-C2: capture frame from the v3 shutter-blade motion ----------------
    CPR.RIG_ROOTS = ('Flash', 'B040', pr)
    cf, table = CPR.derive_capture_frame(os.path.join(L.U4, 'dump/v3'), os.path.join(L.U4, 'dump/dump-v3.json'),
                                         os.path.join(L.U4, 'dump/geom-v3.json'))
    rig, _ = CPR.ref_rig(os.path.join(L.U4, 'dump/dump-v3.json'))
    P('IMG capture frame', cf, 'coverage table', table, 'rig', sorted(rig))
    E('IMG', 'set', 'photo.json', {'path': ['capture_frame']}, int(cf), 'TODO photo.json.capture_frame (owner U4-PHOTO-C2 -> U4-C2-ROWS)')
    E('IMG', 'set', 'photo.json', {'path': ['capture_source']},
      'derived from v3 shutter-blade motion by unit3-build/check_photo_reexpose.py derive_capture_frame with RIG_ROOTS '
      '(Flash, B040, B040 | Photograph) on unit4-build/dump v3 (last frame before the blades enter the view: 696-697 clear, 698 enter, '
      'full 701, clear 705); log work/u4-c2-rows/build.log', 'TODO photo.json.capture_source')
    for kind in ('draft', 'final'):
        E('IMG', 'set', 'photo.json', {'path': ['images', kind]}, 'B040-exposure-%s.png' % kind,
          'skeleton carried the Unit 3 name B033-exposure-*.png; Unit 4 exposure is B040')
    E('IMG', 'requirement', None, None, {'owner': 'U4-GEN-C2', 'requirement':
      'after the C2 blend builds and passes compare: port unit3-build/photo_reexpose.py to Unit 4 (RIG_ROOTS Flash, B040, B040 | Photograph; '
      'capture_frame %d; exposure_dir work/u4-photo-reexpose; images B040-exposure-draft/final.png), render the exposure from the GEN C2 blend, '
      'apply with kit/photo_apply.py, re-dump, and run the reexpose check (rig hidden at capture, pins <= 2 px). Photo | Full frame keeps its one UVMap.' % cf})
    derived['IMG'] = {'capture_frame': int(cf), 'table': table}

    # ---------------- NE-3 / NE-5: declare / keep ----------------
    E('NE-3', 'add_difference', 'intended-differences.json', None, {
        'id': 'question-stillness-b041', 'pattern': 'rhetorical question', 'status': 'declared U4-C2-ROWS Dec 26 2026 from NE-3',
        'what': 'B041 "Which two arrows still point almost the same way?" holds the picture still: the viewer is asked to look; B042 grow is its motion',
        'span': '%d-%d' % (b041, b042 - 1), 'objects': [], 'proof': 'no entrance in B041 (beat-timing audit: B041 total 4, exit only)',
        'known_bad': 'an animation added under the question', 'compare': 'judged, never exempted'})
    hb_runs = hide['objects']['Fleet | Houseboat.001']['runs']
    E('NE-5', 'assert', 'u4-hide-render.json', {'path': ['objects', 'Fleet | Houseboat.001', 'runs']}, hb_runs,
      'houseboat shape entrance f%d is the acknowledgement of "designed to be a home" (B044 houseboat word f%d): keep' % (hb_runs[0][0], L.word(wf, 'B044', 'houseboat')))

    # ---------------- NE-4: focus on the spoken words (houseboat, cutter); axis pulses on size/history/speed ----------------
    ra = L.J(os.path.join(L.U4, 'spec-rows-A-fill.json'))['values']
    FOC, CTX, CREAM, DIM, TR = ra['focus_rgb_linear'], ra['context_rgb_linear'], ra['tablet_cream'], ra['tablet_dim'], ra['transition_frames']
    w_hb42, w_cut42 = L.word(wf, 'B042', 'houseboat'), L.word(wf, 'B042', 'cutter')
    w_cut43, w_hb43 = L.word(wf, 'B043', 'cutter'), L.word(wf, 'B043', 'houseboat')
    w_size, w_hist, w_speed = L.word(wf, 'B043', 'size'), L.word(wf, 'B043', 'history'), L.word(wf, 'B043', 'speed')
    w_hb44 = L.word(wf, 'B044', 'houseboat')
    plan = {'houseboat': [(w_hb42, 'C'), (w_hb42 + TR, 'F'), (w_cut43, 'F'), (w_cut43 + TR, 'C'), (w_hb43, 'C'), (w_hb43 + TR, 'F')],
            'cutter': [(w_cut42, 'C'), (w_cut42 + TR, 'F'), (w_hb44, 'F'), (w_hb44 + TR, 'C')]}
    P('NE4 words houseboat B042', w_hb42, 'cutter B042', w_cut42, 'cutter B043', w_cut43, 'houseboat B043', w_hb43,
      'size/history/speed', w_size, w_hist, w_speed, 'houseboat B044', w_hb44)
    P('NE4 plan', plan)
    def keys_from(pairs):
        fs = [f for f, _ in pairs]
        out = []
        for i, (f, v) in enumerate(pairs):
            dl = (f - fs[i - 1]) / 3.0 if i else 1.0; dr = (fs[i + 1] - f) / 3.0 if i + 1 < len(fs) else 1.0
            out.append({'co': [float(f), float(v)], 'hl': [f - dl, float(v)], 'hr': [f + dr, float(v)], 'ipo': 'BEZIER',
                        'h1': 'AUTO_CLAMPED', 'h2': 'AUTO_CLAMPED'})
        return out
    nsplice = 0
    for b, pl in plan.items():
        mats = ['Map | %s | edge' % b, 'Map | %s | line' % b, 'Map | %s | line | glow C6' % b]
        for mat, (on, off) in [(x, (FOC, CTX)) for x in mats] + [('Map | %s | tablet' % b, (CREAM, DIM))]:
            for node in ('Body', 'Bounce'):
                path = 'nodes["%s"].inputs[0].default_value' % node
                for i in range(3):
                    find(look['params'], mat, path, i)
                    pairs = [(f, (on if r == 'F' else off)[i]) for f, r in pl]
                    pk = keys_from(pairs)
                    # U4-C2-ROWS-REDO (worker_build rule 10): carry the pinned baseline's events inside the window and the
                    # after-window hold (rule + rationale in work/u4-c2-rows-redo/ne4_carry.py; baseline spec-before, never live)
                    bk = NC.find(NC_BASE, mat, path, i)['keys']
                    ks, win, notes = NC.carry(pk, bk, L.C2[0], L.C2[1], '%s %s[%d]' % (mat, path, i))
                    reason = ('focus only while narration discusses the boat (BC-1 grammar, rows-A colours/ramp %d f): v3 turns houseboat+cutter focus at f901-938 '
                              'and holds it to the end (cutter before its word f%d)' % (TR, w_cut42))
                    ev = [n for n in notes if 'event' in n]; hd = [n for n in notes if 'hold' in n]
                    add = []
                    if ev:
                        add.append('v3 event(s) inside the window carried, re-based on the plan state (%s)' %
                                   ', '.join('f%d-%d' % tuple(map(int, n['event'])) for n in ev))
                    if hd:
                        add.append('C2/C3 boundary hold: f%d keeps the plan value, f%d returns to the v3 value (C3 colour is a C3 row, '
                                   'open question owned by U4-GEN-C2 until a U4-GEN-C3 job exists, then Hadi)' % tuple(map(int, hd[0]['hold'])))
                    if add:
                        reason += ' | U4-C2-ROWS-REDO: ' + '; '.join(add)
                    kw = {'window': win}
                    if notes:
                        kw['carried'] = notes
                    E('NE-4', 'splice_keys', 'look.json', {'owner': mat, 'path': path, 'index': i}, ks, reason, **kw)
                    P('NE4 carry', mat, path, i, 'window', win, 'events', [n['event'] for n in ev], 'hold', [n['hold'] for n in hd])
                    nsplice += 1
    P('NE4 splice entries', nsplice)
    E('NE-4', 'requirement', None, None, {'owner': 'U4-KIT-GRID-AXES', 'requirement':
      'NE-4 (C2 part of the NE-1 axis route you own, spec-rows-NE1-fill.json): the size, history and speed axes (+ SIZE/HISTORY titles) kept on per NE-1 pulse once each on '
      'B043 words size f%d, history f%d, speed f%d (peak on the word; Unit 3 locked tag pulse vocabulary 1 -> 1.12 -> 1, ~12-14 f each side, '
      'unit3-build/spec/anim.json Tag | SIZE/EARLIER/RECENT). Same channels as your NE-1 B038 pulses, so one writer: carry these three peaks in '
      'the same keys (or the kit route you name).' % (w_size, w_hist, w_speed)})
    derived['NE-4'] = {'plan': plan, 'axis_pulse_words': [w_size, w_hist, w_speed]}

    # ---------------- NE-6: colour emphasis judged on the built picture ----------------
    E('NE-6', 'requirement', None, None, {'owner': 'U4-GEN-C2', 'requirement':
      'run kit/look_census.py on the built C2 chunk (frames 681-1298) and judge colour emphasis there: houseboat focus from B042 "houseboat" '
      'f%d(+%d ramp), cutter focus from B042 "cutter" f%d, houseboat out of focus f%d-%d, both back per NE-4 plan' % (w_hb42, TR, w_cut42, w_cut43 + TR, w_hb43)})

    # ---------------- RD-C2C3: per-frame baked channels in C2 -> sparse eased keys (kit/sparse_keys.fit_keys) ----------------
    dense = [c for c in anim['channels'] if c.get('fix') == 'U4-BAKED-DENSE-PENDING' and c['keys']
             and min(k['co'][0] for k in c['keys']) >= L.C2[0] and max(k['co'][0] for k in c['keys']) <= L.C2[1]]
    P('RDC2C3 dense channels inside C2', [(c['owner'], c['path'], c['index'], len(c['keys'])) for c in dense])
    rd = []; FITC = {}
    for c in dense:
        k = c['keys']; f0, f1 = int(k[0]['co'][0]), int(k[-1]['co'][0])
        fr = list(range(f0, f1 + 1)); vals = [L.evalc(k, f) for f in fr]
        ck = (f0, f1, tuple(round(v, 9) for v in vals))
        if ck not in FITC:
            # breaks: frames where the stored key interpolation changes or the value holds start/stop (from the key list itself)
            FITC[ck] = S.fit_keys(fr, vals, tol=1e-4, max_deg=3)
        new, rep = copy.deepcopy(FITC[ck][0]), FITC[ck][1]
        err, wfm = S.max_error(new, fr, vals)
        P('RDC2C3', c['owner'], c['path'], c['index'], 'keys', len(k), '->', len(new), 'breaks', rep['breaks'], 'degrees', rep['degrees'], 'max err', err, '@', wfm)
        if err > 1e-4:
            raise L.Refused('sparse fit error %g > 1e-4 for %s' % (err, c['owner']))
        v = copy.deepcopy(c); v['keys'] = new; v['source'] = 'U4-C2-ROWS'; v['fix'] = 'U4-C2-ROWS RD-C2C3'
        E('RD-C2C3', 'replace_channel', 'anim.json', {'owner': c['owner'], 'path': c['path'], 'index': c['index']}, v,
          'per-frame baked keys (%d) -> %d sparse keys at the motion breaks (kit/sparse_keys.fit_keys, exact polynomial segments, err %.2g at integer frames)' % (len(k), len(new), err))
        rd.append((c['owner'], c['path'], c['index'], len(k), len(new), err))
    derived['RD-C2C3'] = rd

    # ---------------- RD-J16: cutter leader = kit leader item, no rod keys ----------------
    led = L.spec('leaders.json')
    li = [x for x in led['items'] + led.get('more_items', []) if 'cutter' in x['id'].lower()]
    rodkeys = [c['owner'] for c in anim['channels'] if 'cutter' in (c['owner'] or '').lower() and any(t in c['owner'] for t in ('Leader', 'leader', 'rod', 'Rod', 'Thread', 'Filament'))]
    P('RDJ16 cutter leader items', [x['id'] for x in li], 'anim channels on cutter leader/rod objects', rodkeys)
    lst = 'items' if li[0] in led['items'] else 'more_items'
    E('RD-J16', 'assert', 'leaders.json', {'path': [lst, [x['id'] for x in led[lst]].index(li[0]['id']), 'id']}, li[0]['id'],
      'cutter fine leader is a kit/leader_rig item (STRETCH_TO, no keys); 13 word labels on screen through C2 (leader-counts.csv 619-1289) = needed; anim.json has %d rod-key channels on it' % len(rodkeys))

    # ---------------- U4-G11-PATROL: cutter model clearance (v3 already clear; GEN re-proof) ----------------
    g = L.J(os.path.join(L.U4, 'dump/geom-v3.json'))['meshes']
    def corners(m, mw, n, f):
        e = g[n]['evaluated']; lo, hi = np.array(e['bbox_min']), np.array(e['bbox_max'])
        C = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        Mx = L.M4(mw[f - 1, L.oi(m, n)]); return C @ Mx[:3, :3].T + Mx[:3, 3]
    model = 'Fleet | Cutter'; mi = L.oi(m3, model)
    targets = [n for n in m3['keys'] if n.startswith(('Map pin | ', 'Head | ', 'Arrowhead'))]
    worst = (1e9, None, None)
    for f in range(L.C2[0], L.C2[1] + 1):
        if not p3[f - 1, mi] or np.linalg.norm(np.asarray(mw3[f - 1, mi])[:, :3], axis=0).max() < 1e-3:
            continue
        Pm = L.project(m3, mw3, ch3, f, corners(m3, mw3, model, f)); x0, y0 = Pm.min(0); x1, y1 = Pm.max(0)
        for n in targets:
            j = L.oi(m3, n)
            Mj = np.asarray(mw3[f - 1, j])
            if not p3[f - 1, j] or np.linalg.norm(Mj[:, :3], axis=0).max() < 1e-3:
                continue
            Q = L.project(m3, mw3, ch3, f, corners(m3, mw3, n, f) if g.get(n, {}).get('evaluated') else Mj[:, 3][None])
            a0, b0 = Q.min(0); a1, b1 = Q.max(0)
            dx = max(a0 - x1, x0 - a1, 0); dy = max(b0 - y1, y0 - b1, 0)
            gap = float(np.hypot(dx, dy)) if (dx > 0 or dy > 0) else -float(min(x1 - a0, a1 - x0, y1 - b0, b1 - y0))
            if gap < worst[0]:
                worst = (gap, f, n)
    # bound on the move of any head/pin from boats-u3-continuity + REFV5-1 rigid rotations about the hub
    b4 = L.spec('boats_map.json')['boats']; b3 = {r['boat']: r for r in L.J(os.path.join(L.PROJ, 'unit3-build/spec/boats_map.json'))['boats']}
    bf = {r['boat']: r for r in L.J(os.path.join(L.U4, 'spec-boats-map-fill.json'))['boats']}
    hub = np.array(L.J(os.path.join(L.U4, 'spec-hub-fill.json'))['hub']['point'])
    moves = []
    for r in b4:
        nb = r['boat']
        tgt = b3.get(nb) or ({'angle_deg': -60.5202, 'length': 0.709} if nb == 'cutter' else None)
        src = bf.get(nb, r)
        if tgt is None:
            continue
        a0r, a1r = math.radians(src['angle_deg']), math.radians(tgt['angle_deg'])
        p0 = np.array([math.cos(a0r), math.sin(a0r)]) * src['length']; p1 = np.array([math.cos(a1r), math.sin(a1r)]) * tgt['length']
        moves.append((float(np.linalg.norm(p1 - p0)) * 1.25, nb))     # x1.25: pins/heads sit up to 25% past the shaft length
    mv = max(moves)
    # px per world unit at the tray around the hub (largest over the hold frames)
    f = 1100; Ph = L.project(m3, mw3, ch3, f, np.array([hub, hub + [mv[0], 0, 0], hub + [0, mv[0], 0]]))
    px_move = float(max(np.linalg.norm(Ph[1] - Ph[0]), np.linalg.norm(Ph[2] - Ph[0])))
    P('PATROL v3 worst clearance px', worst, 'max head/pin move bound u', mv, 'px at hub f%d' % f, px_move, 'margin', worst[0] - px_move)
    E('U4-G11-PATROL', 'requirement', None, None, {'owner': 'U4-GEN-C2', 'requirement':
      'cutter model keeps v3 placement (no Delta offset): v3 clearance over C2 = %.1f px (bbox, worst f%s vs %s), bound on boat moves from '
      'boats-u3-continuity + REFV5-1 = %.1f px -> >= 8 px expected; re-prove on the GEN C2 dump with work/u4-c2-rows/check_c2.py --gen <dump dir> '
      '(clearance >= 8 px every frame the model is drawn); if it fails, search a Delta Transform offset then.' % (worst[0], worst[1], worst[2], px_move)})
    derived['PATROL'] = {'v3_worst': worst, 'move_bound_px': px_move}

    # ---------------- PA-3: cut window still in v3 (re-proof on GEN dump owned by U4-GEN-C2) ----------------
    mv13 = 0.0; flips = 0
    for f in range(1290, 1294):
        a = np.asarray(mw3[f - 1]); b = np.asarray(mw3[f])
        pa, pb = np.asarray(p3[f - 1]), np.asarray(p3[f])
        sa = np.linalg.norm(a[:, :, :3], axis=2).max(1) > 1e-3; sb = np.linalg.norm(b[:, :, :3], axis=2).max(1) > 1e-3
        vis = (pa == 1) & sa | (pb == 1) & sb
        flips += int(((pa == 1) & sa != (pb == 1) & sb).sum())
        mv13 = max(mv13, float(np.abs(a[vis] - b[vis]).max()) if vis.any() else 0.0)
    P('PA3 v3 f1290-1294 max matrix change of drawn objects', mv13, 'presence flips', flips)
    E('PA-3', 'requirement', None, None, {'owner': 'U4-GEN-C2', 'requirement':
      'retime edit [1290,-3] (drop 1291-1293) on the C2 chunk copy: re-prove stillness on the GEN C2 dump at 1290-1294 (v3: max matrix change %.3g, '
      'presence flips %d); the NE-1 axis exit (~f1300+, owner U4-C1-ROWS-B) must not start inside 1290-1294, else re-pick inside 1282-1300 '
      'by the min-jump rule (section_zero_unit_upgrade Checks by job type).' % (mv13, flips)})

    # ---------------- ROUNDTRIP rows (C2 part) ----------------
    E('ROUNDTRIP', 'requirement', None, None, {'owner': 'U4-GEN-C2', 'requirement':
      'camera.json.proof.worst_px and u4-hide-render.json.intended_diff_frames are post-build round-trip values (spec -> build -> dump -> compare); '
      'for C2 fill them from the GEN C2 compare. Known C2 intended hide-render difference from this fill: viewfinder family %s f682-691 '
      '(v3 drawn, GEN hidden).' % fam})

    out = {'job': 'U4-C2-ROWS', 'basis': '1962 frames (unit4-build/dump v3), chunk C2 681-1298; v5 facts from unit4-build/dump-v5',
           'status': 'code-done candidate; for U4-SPEC-MERGE (spec/ untouched)', 'ops': L.OPS,
           'kit_changes_needed': [], 'entries': entries, 'derived': derived}
    outp = os.environ.get('U4_C2_FILL_OUT', L.FILL)   # U4-C2-ROWS-REDO: reproduction runs write elsewhere
    with open(outp, 'w') as fh:
        json.dump(out, fh, indent=1, default=float)
    from collections import Counter
    P('wrote', outp, 'entries', len(entries), dict(Counter((e['row'], e['op']) for e in entries)))

if __name__ == '__main__':
    main()
