"""Measure GEN/ref norm ratios per declared pair + residual details, GEN 1-702.
Source: unit6-build/dump-gen/gen vs unit6-build/dump/v5g retime-mapped,
declarations unit6-build/spec/intended-differences.json."""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit6-build'))
import compare_u6 as C

gh, gmw, gcol, gpres = C.load_dump(os.path.join(ROOT, 'unit6-build/dump-gen/gen'))
rh, rmw, rcol, rpres = C.load_dump(os.path.join(ROOT, 'unit6-build/dump/v5g'))
src = C.gen2src(702)
ridx = np.array([src[g-1]-rh['frames'][0] for g in range(1, 703)])
rmw, rcol, rpres = rmw[ridx], rcol[ridx], rpres[ridx]
gpos = {k: i for i, k in enumerate(gh['keys'])}
rpos = {k: i for i, k in enumerate(rh['keys'])}
gdraw, _ = C.drawn(gmw, gpres); rdraw, _ = C.drawn(rmw, rpres)
entries = json.load(open(os.path.join(
    ROOT, 'unit6-build/spec/intended-differences.json')))['entries']

out = {'pairs': [], 'presence': []}
for e in entries:
    ch = e.get('channel')
    if ch not in ('kit-geometry', 'presence-scale') or e.get('kind') != 'intended':
        continue
    lo, hi = e['span_gen']
    span = np.array([lo <= g <= hi for g in range(1, 703)])
    gj, rj = gpos[e['object']], rpos[e['ref_object']]
    both = span & gdraw[:, gj] & (rpres[:, rj] == 1)
    if ch == 'kit-geometry':
        gn = np.linalg.norm(gmw[:, gj, :, e['axis_gen']], axis=1)
        rn = np.linalg.norm(rmw[:, rj, :, e['axis_ref']], axis=1)
    else:
        gn = np.linalg.norm(gmw[:, gj, :, :3], axis=1).mean(axis=1)
        rn = np.linalg.norm(rmw[:, rj, :, :3], axis=1).mean(axis=1)
    if not both.any():
        print(ch, e['object'], 'n 0 (span outside GEN 1-702)'); continue
    ratio = gn[both] / rn[both]
    med = float(np.median(ratio))
    reldev = np.abs(ratio / med - 1)
    out['pairs'].append({
        'object': e['object'], 'channel': ch, 'span_gen': e['span_gen'],
        'frames_both': int(both.sum()), 'ratio_median': med,
        'ratio_min': float(ratio.min()), 'ratio_max': float(ratio.max()),
        'max_rel_dev_from_median': float(reldev.max()),
        'gen_norm_median': float(np.median(gn[both])),
        'ref_norm_median': float(np.median(rn[both])),
        'worst_frame': int(np.nonzero(both)[0][reldev.argmax()] + 1)})
    print(ch, e['object'], 'n', int(both.sum()), 'ratio %.9g' % med,
          'min %.9g max %.9g maxreldev %.3g worstf %d' % (
              ratio.min(), ratio.max(), reldev.max(),
              np.nonzero(both)[0][reldev.argmax()] + 1))

proof = json.load(open(os.path.join(ROOT, 'work/u6-c1-fixes/compare-proof.json')))
for f in proof['failures']:
    if f['kind'] != 'presence-mismatch':
        continue
    k = f['object']; gj, rj = gpos[k], rpos[k]
    mask = gdraw[:, gj] != rdraw[:, rj]
    fr = (np.nonzero(mask)[0] + 1).tolist()
    rec = {'object': k, 'frames': fr,
           'gen_drawn': gdraw[mask, gj].tolist(),
           'ref_drawn': rdraw[mask, rj].tolist(),
           'gen_alpha': gcol[mask, gj, 3].tolist(),
           'ref_alpha': rcol[mask, rj, 3].tolist(),
           'gen_pres': gpres[mask, gj].tolist(),
           'ref_pres': rpres[mask, rj].tolist()}
    out['presence'].append(rec)
    print('PRESENCE', json.dumps(rec))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 'measured.json'), 'w'), indent=1)
kit = [p for p in out['pairs'] if p['channel'] == 'kit-geometry']
ps = [p for p in out['pairs'] if p['channel'] == 'presence-scale']
print('SUMMARY pairs', len(out['pairs']), 'kit', len(kit), 'presence-scale', len(ps),
      'kit max reldev %.3g' % max(p['max_rel_dev_from_median'] for p in kit),
      'presence-scale max reldev %.3g' % max(p['max_rel_dev_from_median'] for p in ps))
print('SUMMARY presence residuals', len(out['presence']),
      'max frames', max(len(p['frames']) for p in out['presence']),
      'max ref alpha %.6g' % max(max(p['ref_alpha']) for p in out['presence']),
      'max gen alpha %.6g' % max(max(p['gen_alpha']) for p in out['presence']))
