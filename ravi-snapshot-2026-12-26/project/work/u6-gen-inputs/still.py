"""Which v5g frames inside each proposed pause cut are picture-still (no drawn item changes alpha/scale)?
Lesson REV-U4-GEN-INPUTS MF1: a retime cut through moving picture is a visible snap; P must lie in a still span.
Limit: only alpha/scale keys are stored in full (scene-keys.json); location/rotation and the camera are judged
from first/last change only -> the builder proves the final P on the built dump.
Run (cwd PROJ): render-slot/cpulock --job U6-GEN-INPUTS -- nice -n 15 python3 work/u6-gen-inputs/still.py
"""
import json, os, sys, bisect
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, 'scene-keys.json')))
rt = json.load(open(os.path.join(HERE, 'retime.json')))


def ev(full, f):
    xs, ys = full
    i = bisect.bisect_right(xs, f) - 1
    if i < 0: return ys[0]
    if i >= len(xs) - 1: return ys[-1]
    t = (f - xs[i]) / (xs[i + 1] - xs[i]); return ys[i] + t * (ys[i + 1] - ys[i])


items = [o for o in d['objects'] if 'Origin grid' not in o['colls'] and o['type'] != 'CAMERA']
cam = [o for o in d['objects'] if o['type'] == 'CAMERA'][0]
out = []
for c in rt['map_B']['cuts']:
    s0, s1 = c['silence']; n = c['frames']
    moving = [0] * (s1 - s0 + 2)
    names = {}
    for o in items:
        for fc in o['fcurves']:
            full = fc.get('full')
            if full:
                for k, f in enumerate(range(s0, s1 + 1)):
                    if abs(ev(full, f + 1) - ev(full, f)) > 1e-4:
                        moving[k] += 1; names.setdefault(f, set()).add(o['name'].split(' | ')[0][:28])
            elif fc['first_change'] is not None and fc['first_change'] <= s1 and fc['last_change'] >= s0 and fc['path'] in ('location', 'rotation_quaternion', 'rotation_euler'):
                pass  # unknown inside span (keys not stored); counted below
    loc_unknown = sorted({o['name'].split(' | ')[0][:28] for o in items for fc in o['fcurves'] if not fc.get('full') and fc['first_change'] is not None
                          and fc['path'] in ('location', 'rotation_quaternion', 'rotation_euler') and fc['first_change'] <= s1 and fc['last_change'] >= s0})
    camc = any(fc['first_change'] is not None and fc['first_change'] <= s1 and fc['last_change'] >= s0 for fc in cam['fcurves'] if fc['path'] != '["interior"]')
    # longest still run (alpha/scale) inside the silence
    best, run, start = (0, None), 0, None
    for k, f in enumerate(range(s0, s1 + 1)):
        if moving[k] == 0:
            run += 1; start = f if run == 1 else start
            if run > best[0]: best = (run, start)
        else:
            run = 0
    still = best[0]
    verdict = ('cut fits in alpha/scale-still run f%d-%d' % (best[1], best[1] + still - 1)) if still >= n else (
        'NO still run of %d f (longest %d): picture moves; build keeps the motion and lets it run under the next line' % (n, still))
    busy = sorted({x for f in range(s0, s1 + 1) for x in names.get(f, ())})[:8]
    out.append(dict(cut=c['remove'], frames=n, silence=c['silence'], after=c['after'], longest_still=still,
                    still_start=best[1], camera_keys_in_span=camc, loc_rot_curves_in_span=len(loc_unknown), busy=busy, verdict=verdict))
    print('CUT f%d-%d (%d f) silence f%d-%d after %r: longest alpha/scale-still run %d f%s; camera changing in span: %s; '
          'items with loc/rot keys spanning it: %d -> %s' % (c['remove'][0], c['remove'][1], n, s0, s1, c['after'], still,
          (' from f%d' % best[1]) if best[1] else '', camc, len(loc_unknown), verdict))
    print('   moving alpha/scale items:', busy)
json.dump(out, open(os.path.join(HERE, 'still.json'), 'w'), indent=1)
print('STILL OK cuts', len(out))
