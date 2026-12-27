"""U4-GEN-C1-2: replay gate G11 on evaluated C1 dump with candidate card offsets.
Offset = world-space translation added to the Rim matrix, optionally ramped in/out
over frame windows. Reports worst settled/moving gap per failing pair, all frames."""
import sys, json, math, re
for p in ('unit4-build', 'kit', 'origin-grid/stability', 'unit3-build'):
    sys.path.insert(0, p)
import numpy as np
import gate_u4_gen as G
import spec_eval as E

meta, mw, pres, col, ch = G.load_dump('unit4-build/dump-gen-c01', 'gen')
mw = np.array(mw, dtype=np.float64)
d = G.Dump(meta, mw, pres, col, ch)
cfg = G.config(None)
boats = set(cfg['boats'])
covers = [(n.split(' | ', 1)[1], n) for n in d.keys
          if n.startswith('Rim | ') and n.split(' | ', 1)[1] in boats]
points = []
for n in d.keys:
    m = re.match(r'^(Map pin|Head) \| (?P<k>[^|]+)$', n)
    if m and m.group('k') in boats:
        points.append((m.group('k'), 'pin' if m.group(1) == 'Map pin' else 'head', n))
bboxes = G.bboxes_from_blends(['unit4-build/Picture-04-GEN-c01.blend', 'unit4-build/assets/u4_props.blend'],
                              [n for _, n in covers if d.drawn(n)[:680].any()])
cam = mw[:, d.idx[meta['camera_key_exact']]]
chans = list(meta['channels'])
lens = np.asarray(ch[:, chans.index('camera|lens')], dtype=np.float64)
sensor = np.asarray(ch[:, chans.index('camera|sensor_width')], dtype=np.float64)
NF = 680

def rects_for(cn, offset_fn):
    lo3, hi3 = [np.array(v, dtype=np.float64) for v in bboxes[cn]]
    corners = np.array([[x, y, z] for x in (lo3[0], hi3[0])
                        for y in (lo3[1], hi3[1]) for z in (lo3[2], hi3[2])])
    cmw = mw[:NF, d.idx[cn]]
    rects, centres = {}, {}
    for i in np.where(d.drawn(cn)[:NF])[0]:
        world = corners @ cmw[i, :, :3].T + cmw[i, :, 3] + offset_fn(i + 1)
        cm = np.vstack([cam[i], [0, 0, 0, 1]])
        px = [E.project(cm, p, lens[i], sensor[i]) for p in world]
        if any(p is None for p in px):
            continue
        px = np.array(px)
        rects[i] = (px[:, 0].min(), px[:, 1].min(), px[:, 0].max(), px[:, 1].max())
        centres[i] = px.mean(axis=0)
    return rects, centres

def judge(offsets):
    """offsets: {card_name: fn(frame)->world vec}. Returns (failing, flagged, pairs)."""
    failing, flagged, pairs = [], [], 0
    for ck, cn in covers:
        if cn not in bboxes:
            continue
        rects, centres = rects_for(cn, offsets.get(cn, lambda f: np.zeros(3)))
        if not rects:
            continue
        for pk, kind, pn in points:
            if kind == 'pin' and pk == ck:
                continue
            pdrawn = d.drawn(pn)[:NF]
            porig = d.origins(pn)[:NF]
            worst = {'settled': None, 'moving': None}
            for i, r in rects.items():
                if not pdrawn[i]:
                    continue
                cm = np.vstack([cam[i], [0, 0, 0, 1]])
                p = E.project(cm, porig[i], lens[i], sensor[i])
                if p is None:
                    continue
                dx = max(r[0] - p[0], p[0] - r[2], 0.0)
                dy = max(r[1] - p[1], p[1] - r[3], 0.0)
                gap = math.hypot(dx, dy)
                if dx == 0.0 and dy == 0.0:
                    gap = -min(p[0] - r[0], r[2] - p[0], p[1] - r[1], r[3] - p[1])
                speed = (float(np.linalg.norm(centres[i] - centres[i - 1]))
                         if i - 1 in centres else 0.0)
                cls = 'moving' if speed > 2.0 else 'settled'
                if worst[cls] is None or gap < worst[cls][0]:
                    worst[cls] = (gap, i + 1)
            if worst['settled'] is None and worst['moving'] is None:
                continue
            pairs += 1
            s, m = worst['settled'], worst['moving']
            if (s and s[0] < 8.0) or (m and m[0] < 0):
                failing.append((cn, pn, s, m))
            elif m and m[0] < 8.0:
                flagged.append((cn, pn, m))
    return failing, flagged, pairs

if __name__ == '__main__':
    for ck, cn in covers:
        dr = np.where(d.drawn(cn)[:NF])[0]
        if len(dr):
            print(cn, 'drawn f%d-%d (%d)' % (dr[0] + 1, dr[-1] + 1, len(dr)))
    f, fl, pairs = judge({})
    print('baseline pairs', pairs, 'failing', len(f), 'flagged', len(fl))
    for cn, pn, s, m in f:
        print(' FAIL', cn, 'vs', pn, 'settled', s, 'moving', m)
    # geometry at key frames
    for cn, frames in (('Rim | houseboat', (154, 293, 581, 602, 613)),
                       ('Rim | speedboat', (58, 154, 187, 215))):
        rects, _ = rects_for(cn, lambda f: np.zeros(3))
        for fr in frames:
            i = fr - 1
            print(cn, 'f%d rect' % fr, [round(x, 1) for x in rects[i]] if i in rects else None)
            for pk, kind, pn in points:
                if d.drawn(pn)[i]:
                    cm = np.vstack([cam[i], [0, 0, 0, 1]])
                    p = E.project(cm, d.origins(pn)[i], lens[i], sensor[i])
                    if p is not None:
                        print('   ', pn, [round(float(p[0]), 1), round(float(p[1]), 1)])
    # parent basis for Word cards (local delta -> world)
    lay = json.load(open('unit4-build/spec/layout.json'))['objects']
    for boat in ('houseboat', 'speedboat'):
        par = lay['Word | ' + boat]['parent']
        print('Word |', boat, 'parent', par, 'loc', lay['Word | ' + boat]['loc'])
        if par in d.idx:
            print('  parent basis f581\n', np.round(mw[580, d.idx[par], :, :3], 4))
            print('  parent origin f581', np.round(mw[580, d.idx[par], :, 3], 4))
