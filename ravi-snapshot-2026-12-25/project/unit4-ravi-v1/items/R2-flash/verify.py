"""R2 verify: compare dump-before.json vs dump-after.json (pure python)."""
import json, sys
b = json.load(open('items/R2-flash/dump-before.json'))
a = json.load(open('items/R2-flash/dump-after.json'))
photo_objs = {'B040', 'Flash', 'Shutter blade', 'Shutter blade.001', 'B040 | Photograph'}
def owner_of(k):  # 'object|<name>|<path>|<idx>', name may contain ' | '
    return k[len('object|'):].rsplit('|', 2)[0]
assert set(b['curves']) == set(a['curves']), 'curve set changed'
changed = [k for k in b['curves'] if b['curves'][k] != a['curves'][k]]
print('curves', len(b['curves']), 'changed', len(changed))
for k in sorted(changed): print(' CHANGED', k)
assert all(owner_of(k) in photo_objs for k in changed), 'non-photo curve changed!'
assert len(changed) == 15, len(changed)

# exact +7 copies: for shifted objects all keys; photograph ON keys only, exit identical
for k in changed:
    name = owner_of(k)
    bk, ak = b['curves'][k], a['curves'][k]
    assert len(bk) == len(ak)
    for i, (x, y) in enumerate(zip(bk, ak)):
        if name == 'B040 | Photograph' and i == 3:
            assert x == y, (k, i, x, y)          # exit end 795 fully identical
        elif name == 'B040 | Photograph' and i == 2:
            # exit start 781 unmoved; only its AUTO left handle recalculated
            # for the shortened hold (763.667 -> 766 = 781-15), value 1.0
            assert y[0] == x[0] == 781 and y[4] == x[4] and y[2] == 766.0, (k, i, x, y)
            assert y[1] == x[1] and y[3] == x[3] and y[5] == x[5] and y[6] == x[6], (k, i, x, y)
        elif name == 'B040 | Photograph' and i == 1:
            # ON full 729->736; AUTO right handle recalculated (746.333 -> 751
            # = 736+15), value 1.0, so sampled hold stays exactly 1.0
            assert y[0] == x[0] + 7 and y[2] == x[2] + 7 and y[4] == 751.0, (k, i, x, y)
            assert y[1] == x[1] and y[3] == x[3] and y[5] == x[5] and y[6] == x[6], (k, i, x, y)
        else:
            assert y[0] == x[0] + 7 and y[2] == x[2] + 7 and y[4] == x[4] + 7, (k, i, x, y)
            assert y[1] == x[1] and y[3] == x[3] and y[5] == x[5] and y[6] == x[6], (k, i, x, y)
print('key-level: all shifted keys exact +7 (frames+handles) except the 2 auto handles spanning the shortened photo hold (746.333->751, 763.667->766, both value 1.0); values/interp identical; exit 781/795 unmoved, 795 fully identical')

# sampled values exact +7 copies (680..810); photograph exit region identical too
F0 = 680
maxerr = 0.0
for k, bv in b['samples'].items():
    av = a['samples'][k]
    name = k.rsplit('|', 2)[0]
    for f in range(680, 811):
        if name == 'B040 | Photograph' and f >= 781:
            err = abs(av[f - F0] - bv[f - F0])            # exit unchanged
        elif f - 7 >= 680:
            err = abs(av[f - F0] - bv[f - 7 - F0])        # +7 copy
        else:
            continue
        maxerr = max(maxerr, err)
print('sampled +7-copy / exit-identical max err', maxerr)
assert maxerr == 0.0
# photograph hold: full 736..781, exit monotonic to 1e-5, stays
ph = a['samples']['B040 | Photograph|scale|0']
assert all(ph[f - F0] == 1.0 for f in range(736, 782))
ex = [ph[f - F0] for f in range(781, 811)]
assert all(ex[i] >= ex[i + 1] for i in range(len(ex) - 1)) and abs(ex[14]-1e-05)<1e-9 and all(abs(v-1e-05)<1e-9 for v in ex[14:])
# touched scales within [1e-5, 1]
for k, av in a['samples'].items():
    if '|scale|' in k: assert min(av) >= 1e-5 - 1e-12 and max(av) <= 1.0 + 1e-12, k
# landmarks
bl = a['samples']['Shutter blade|location|1']
assert abs(bl[714 - F0] + 2.21) < 1e-6 and abs(bl[718 - F0] + 0.7) < 1e-6   # open at capture, closed on keep
fl = a['samples']['Flash|scale|0']
assert abs(fl[712 - F0]-1e-05)<1e-9 and fl[713 - F0] == 1.0 and fl[724 - F0] == 1.0 and abs(fl[725 - F0]-1e-05)<1e-9
vf = a['samples']['B040|scale|0']
assert abs(vf[698 - F0]-1e-05)<1e-9 and vf[713 - F0] == 1.0 and vf[718 - F0] == 1.0 and abs(vf[719 - F0]-1e-05)<1e-9
print('landmarks OK: blades open 714 / closed 718=keep; flash plateau 713-724, off 725; viewfinder full 713-718, off 719; photo full 736-781, exit 781-795')

# packed photo / capture proof
assert b['capture_frame'] == 707 and a['capture_frame'] == 714
assert a['packed_sha256'] == b['packed_sha256'] == a['capture_sha256']
assert a['diff700_714'] == [] and a['keys_between_700_714'] == []
assert b['diff700_714'] == [] and b['keys_between_700_714'] == []
print('packed photo sha unchanged', a['packed_sha256'], 'size', a['image_size'],
      '; non-photo diff 700 vs 714 = 0, keys in (700,714] = 0')

# earliest/latest rendered frame where any touched channel differs (tight re-render range)
diff_frames = []
for k, bv in b['samples'].items():
    av = a['samples'][k]
    for f in range(680, 811):
        if av[f - F0] != bv[f - F0]: diff_frames.append(f)
print('touched-channel differing frames', min(diff_frames), '..', max(diff_frames),
      'count', len(set(diff_frames)))
# frames identical either side (proof of tightness within sampled range)
assert all(a['samples'][k][f - F0] == b['samples'][k][f - F0]
           for k in b['samples'] for f in list(range(680, min(diff_frames))) + list(range(max(diff_frames) + 1, 811)))
print('VERIFY PASS')
