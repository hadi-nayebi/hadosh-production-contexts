"""Text printed on objects in a plate moves with the stage camera. labels-<u>.json measures each such
label at one camera (ref_cam); this follows the authored camera over every frame the label is visible and
checks that it stays inside title-safe and above its tier's minimum size the whole time.
usage: python3 tools/qa/drift.py u1 u2 u3 u4"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SAFE = (96, 54, 1824, 1026); MIN = {'primary': 63, 'secondary': 48, 'title': 80}
def ease_free(keys, t):            # linear between keys: every easing used is monotonic, so extremes match
    if t <= keys[0][0]: return keys[0][1]
    for (ta, a, *_), (tb, b, *_) in zip(keys, keys[1:]):
        if ta <= t <= tb: f = (t-ta)/((tb-ta) or 1); return [a[i]+(b[i]-a[i])*f for i in range(3)]
    return keys[-1][1]
bad = 0
for u in sys.argv[1:]:
    d = json.load(open(os.path.join(ROOT, 'units', u, 'direction.json'))); fs = d['film_start']
    stages = sorted([c['tracks']['cam'] for c in d['root'].get('children', []) if 'cam' in c.get('tracks', {})], key=lambda k: k[0][0])
    L = json.load(open(os.path.join(ROOT, 'qa', f'labels-{u}.json')))['labels']; n = 0
    for lb in L:
        if 'ref_cam' not in lb or lb.get('tier') == 'texture': continue
        t0, t1 = lb['t'][0]-fs, (lb['t'][1] or d['duration']+fs)-fs
        keys = [k for k in stages if k[0][0] <= t0+1e-6][-1]
        ax, ay, az = lb['ref_cam']; worst = None
        f = t0
        while f <= t1:
            cx, cy, z = ease_free(keys, f)
            bx = [((v-960)/az + 960 + ax - 960 - cx)*z + 960 for v in (lb['box'][0], lb['box'][2])]
            by = [((v-540)/az + 540 + ay - 540 - cy)*z + 540 for v in (lb['box'][1], lb['box'][3])]
            size = lb['size']*z/az
            out = max(SAFE[0]-bx[0], bx[1]-SAFE[2], SAFE[1]-by[0], by[1]-SAFE[3], 0); small = MIN.get(lb['tier'], 0) - size
            if out > 0.5 or small > 0.5:
                worst = worst or (round(f+fs, 2), round(out, 1), round(size, 1))
            f += 1/30
        n += 1
        if worst: bad += 1; print(f"FAIL {u} '{lb['text']}' at {worst[0]} s: {worst[1]} px outside title-safe, size {worst[2]} px")
    print(f'{u}: {n} object-printed labels followed frame by frame')
print('drift: PASS' if not bad else f'drift: {bad} FAIL'); sys.exit(1 if bad else 0)
