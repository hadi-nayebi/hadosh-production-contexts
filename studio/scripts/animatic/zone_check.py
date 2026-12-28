"""Animatic v6-v7 (shot plan revision 8.1, R81-1): the clear-zone patch check on the drawn frames.

For every logged frame where the hero line, "hamburger" at rest or "river" is measured, runs zonekit.patch_free (the
reference-free patch check: is the underside round the text darker, smoother or rain-free against the underside beside
it at the same rows?) and zonekit.ring (the reviewer's ring contrast) on the frame, with the box and em from the frame
logs. Run: python3 zone_check.py [--out ../../03-animatic/logs/zone_v7]   (writes OUT.json and OUT.txt)
"""
import os, sys, json, glob
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import zonekit as Z

D = '/home/claude/q4/wt/studio/03-animatic'
FR = os.path.join(D, 'frames')
NAMES = ('hero line', 'hamburger at rest', 'river')


def main():
    out = os.path.join(D, 'logs', 'zone_v7')
    if '--out' in sys.argv:
        out = sys.argv[sys.argv.index('--out')+1]
    rows = {}
    for p in sorted(glob.glob(os.path.join(FR, 'log_part*_of*_*.jsonl')), key=os.path.getmtime):
        for ln in open(p):
            r = json.loads(ln)
            rows[r['frame']] = r
    res = []
    for fr in sorted(rows):
        r = rows[fr]
        ms = [m for m in r.get('measures', []) if m['name'] in NAMES and m.get('box')]
        if not ms:
            continue
        img = Image.open(os.path.join(FR, f'f_{fr:05d}.jpg'))
        for m in ms:
            rg = Z.ring(img, m['box'])
            pf = Z.patch_free(img, m['box'], m['em'], rain_check=r['t'] > 139.7)
            res.append(dict(t=r['t'], name=m['name'], em=m['em'], ring=round(rg[0], 2) if rg else None, **pf))
    json.dump(res, open(out+'.json', 'w'), indent=0)
    L = ['Animatic v7: the clear-zone patch check (zonekit.patch_free) and ring contrast on every logged frame of the',
         'hero line, "hamburger" at rest and "river". A patch: mean_ratio < 0.97 (darker round the text), tex_ratio < 0.8',
         '(smoothed), rain_ratio < 0.7 ("river" after "turn": a rain-free column).', '']
    for nm in NAMES:
        rr = [x for x in res if x['name'] == nm]
        if not rr:
            continue
        def rng(k):
            v = [x[k] for x in rr if x.get(k) is not None]
            return f'{min(v):.3f}-{max(v):.3f}' if v else 'n/a'
        pt = [x['t'] for x in rr if x['patch']]
        L.append(f'{nm}: {len(rr)} frames {rr[0]["t"]:.1f}-{rr[-1]["t"]:.1f} s; ring {rng("ring")}:1; mean_ratio {rng("mean_ratio")}; '
                 f'tex_ratio {rng("tex_ratio")}; rain_ratio {rng("rain_ratio")}; patch in {len(pt)} frames'
                 + (f' ({", ".join(f"{t:.1f}" for t in pt[:12])})' if pt else ''))
    open(out+'.txt', 'w').write('\n'.join(L)+'\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
