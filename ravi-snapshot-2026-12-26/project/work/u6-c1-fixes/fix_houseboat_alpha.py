"""U6-C1-HOUSEBOAT-ALPHA: repair Head|Shaft houseboat alpha refit (channels
1440/1441 in unit6-build/spec/anim.json) from the v5g dump, and sweep every
channel with the same source 'v5g eval (refit) U6-ARROWS' for the same error
class. Run from PROJ: python3 work/u6-c1-fixes/fix_houseboat_alpha.py

Root cause: v5g houseboat alpha is 1.0 until GEN ~1361, fades to 0.86 by
GEN ~1410, holds, then exit-fades from GEN 2046. The refit collapsed the
first segment: one key (1, 0.86) then the exit keys from 2046, so GEN showed
0.86 from frame 1. Fix: rebuild keys GEN 1..2100 (drawn run) from retime-mapped v5g
alpha (corner keys, LINEAR, exact at integer frames); the 2323 hold key
is kept. Idempotent.
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'unit6-build'))
import compare_u6 as C

ANIM = os.path.join(ROOT, 'unit6-build/spec/anim.json')
SRC = 'v5g eval (refit) U6-ARROWS'


def refname(owner):
    kind, _, ident = owner.partition(' | ')
    if ident == 'mean':
        return 'Mean \u2022 %s' % kind.lower()
    if ident == 'step original':
        return 'Step \u2022 original \u2022 %s' % kind.lower()
    if ident == 'house mean':
        return 'House mean \u2022 %s' % kind.lower()
    if ident.startswith('house '):
        return 'House %s \u2022 %s' % (ident[6:], kind.lower())
    return owner


def main():
    rh, rmw, rcol, rpres = C.load_dump(os.path.join(ROOT, 'unit6-build/dump/v5g'))
    src = C.gen2src(2323)
    ridx = np.array([src[g - 1] - 1 for g in range(1, 2324)])
    anim = json.load(open(ANIM))
    arrows = json.load(open(os.path.join(ROOT, 'unit6-build/spec/arrows.json')))
    runs = {t['id']: t['drawn_runs'] for t in arrows['tip_arrows']['items']}
    frames = np.arange(1, 2324.)

    # --- sweep: every same-source channel vs retime-mapped v5g, judged on
    # drawn_runs frames (alpha) / drawn + ref alpha>0.01 (RGB; ref RGB is
    # zeroed when alpha is 0, which is not a colour error).
    rows = []
    for i, c in enumerate(anim['channels']):
        if c.get('source') != SRC:
            continue
        ident = c['owner'].split(' | ', 1)[1]
        drawn = np.zeros(2323, bool)
        for a, b in runs[ident]:
            drawn[a - 1:b] = True
        j = rh['keys'].index(refname(c['owner']))
        ref = rcol[ridx, j, c['index']]
        vis = drawn if c['index'] == 3 else drawn & (rcol[ridx, j, 3] > 0.01)
        xs = np.array([k['co'][0] for k in c['keys']])
        ys = np.array([k['co'][1] for k in c['keys']])
        d = np.where(vis, np.abs(np.interp(frames, xs, ys) - ref), 0.0)
        rows.append((float(d.max()), i, c['owner'], c['index'],
                     int((d > 1e-4).sum()), int(d.argmax() + 1)))
    rows.sort(reverse=True)
    big = [r for r in rows if r[0] > 0.01]
    mf3 = [r for r in big if ' | house' in r[2] and 'houseboat' not in r[2]]
    other = [r for r in big if r not in mf3]
    print('sweep same-source channels %d, worst>0.01 %d, MF3 house alpha '
          'shift (intended) %d, other %d' % (len(rows), len(big), len(mf3), len(other)))
    for r in other:
        print('  OTHER %.6f ch%d %s idx%d frames>1e-4 %d worstgen %d' % r)
    rest = [r for r in rows if r[0] <= 0.01]
    print('sweep remaining worst %.6f (refit tolerance)' % max(r[0] for r in rest))

    # --- fix channels 1440/1441 (assert identity, never index alone)
    for idx, owner in ((1440, 'Shaft | houseboat'), (1441, 'Head | houseboat')):
        c = anim['channels'][idx]
        assert (c['owner'], c['path'], c['index'], c['source']) == \
            (owner, 'color', 3, SRC), (idx, c['owner'], c['path'], c['index'])
        j = rh['keys'].index(owner)
        ref = rcol[ridx, j, 3]                       # mapped v5g alpha, GEN 1..2323
        keep = [k for k in c['keys'] if k['co'][0] > 2100]  # 2323 hold key
        xs = np.array([k['co'][0] for k in c['keys']])
        ys = np.array([k['co'][1] for k in c['keys']])
        drawn = frames <= 2100          # houseboat drawn_runs [[1, 2100]]
        before = np.where(drawn, np.abs(np.interp(frames, xs, ys) - ref), 0.0)
        # corner keys GEN 1..2100: endpoints + every frame where the slope
        # changes, so LINEAR interpolation is exact at integer frames
        seg = ref[:2100]
        corner = [0, 2099] + [i for i in range(1, 2099)
                              if abs(seg[i + 1] - 2 * seg[i] + seg[i - 1]) > 1e-12]
        keys = []
        for i in sorted(set(corner)):
            x, y = float(i + 1), float(seg[i])
            keys.append({'co': [x, y],
                         'hl': [float(np.float32(x - 1 / 3)), y],
                         'hr': [float(np.float32(x + 1 / 3)), y],
                         'ipo': 'LINEAR', 'h1': 'FREE', 'h2': 'FREE'})
        c['keys'] = keys + keep
        xs = np.array([k['co'][0] for k in c['keys']])
        ys = np.array([k['co'][1] for k in c['keys']])
        after = np.where(drawn, np.abs(np.interp(frames, xs, ys) - ref), 0.0)
        print('ch%d %s keys %d (rebuilt 1..2100: %d, kept >2100: %d) '
              'alpha GEN1 %.6f GEN702 %.6f max|spec-v5g| before %.6f after %.3e '
              'frames>1e-4 before %d after %d'
              % (idx, owner, len(c['keys']), len(keys), len(keep),
                 float(np.interp(1, xs, ys)), float(np.interp(702, xs, ys)),
                 before.max(), after.max(),
                 int((before > 1e-4).sum()), int((after > 1e-4).sum())))
        assert after.max() <= 1e-6, (idx, after.max())
    with open(ANIM, 'w') as fh:
        json.dump(anim, fh, indent=1, ensure_ascii=False)
    print('wrote', ANIM)
    return 0


if __name__ == '__main__':
    sys.exit(main())
