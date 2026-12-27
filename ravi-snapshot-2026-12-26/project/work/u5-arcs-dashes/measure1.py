import json, numpy as np, sys
sys.path.insert(0, 'kit'); import timing
inv = json.load(open('unit5-build/dump/dump-v7.json')); ev = json.load(open('unit5-build/dump/v7.json'))
K = ev['keys']; ix = {n: i for i, n in enumerate(K)}; F1 = 3236; NK = len(K)
mw = np.fromfile('unit5-build/dump/v7.mw.f32', np.float32).reshape(F1, NK, 3, 4).astype(np.float64)
col = np.fromfile('unit5-build/dump/v7.col.f32', np.float32).reshape(F1, NK, 4).astype(np.float64)
pres = np.fromfile('unit5-build/dump/v7.pres.u8', np.uint8).reshape(F1, NK)
def pos(n, f): return mw[f-1, ix[n], :3, 3]
def scl(n, f): return np.linalg.norm(mw[f-1, ix[n], :3, :3], axis=0)
for n in ['Axis size + 0', 'Axis history + 0', 'Axis speed + 0', 'Mean • shaft', 'Mean • head', 'Common run', 'Glow run | canoe']:
    if n not in ix: print(n, 'ABSENT'); continue
    for f in [800, 1800, 2500, 3200]:
        if pres[f-1, ix[n]]: print(n, f, 'pos', np.round(pos(n, f), 4), 'scl', np.round(scl(n, f), 5), 'col', np.round(col[f-1, ix[n]], 3))
boats = 'canoe carrack coracle cutter galleon houseboat hovercraft kayak longship runabout speedboat trireme yacht'.split()
for f in [2400, 2600, 3000]:
    mt = np.mean([pos('Head | ' + b, f) for b in boats], axis=0)
    hp = pos('Mean • head', f); M = mw[f-1, ix['Mean • head'], :3, :3]
    print('mean f', f, 'boatmean', np.round(mt, 4), 'headpos', np.round(hp, 4), 'headpos+z', np.round(hp + M[:, 2], 4),
          'shaftend', np.round(pos('Mean • shaft', f) + mw[f-1, ix['Mean • shaft'], :3, 2], 4))
O = np.array([3.792702221, 2.224240564, 1.026971817]); FARv = np.array([3.9355, 2.8962, 1.7850])
for f in range(1743, 1792, 6):
    c = np.mean([pos('Arc | canoe %d' % i, f) for i in range(32)], axis=0)
    frac = np.dot(c - FARv, O - FARv) / np.dot(O - FARv, O - FARv)
    print('bend', f, 'frontfrac', round(float(frac), 3), 'commonlen', round(float(scl('Common run', f)[2]), 3),
          'commonrad', round(float(scl('Common run', f)[0]), 5), 'commoncol', np.round(col[f-1, ix['Common run']], 3))
for f in [1542, 1550, 1560, 1570, 1583]:
    tip = pos('Head | canoe', f); g = pos('Glow run | canoe', f)
    print('glow', f, 'frac', round(float(np.dot(g - FARv, tip - FARv) / np.dot(tip - FARv, tip - FARv)), 3),
          'len', round(float(scl('Glow run | canoe', f)[2]), 4), 'rad', round(float(scl('Glow run | canoe', f)[0]), 5),
          'col', np.round(col[f-1, ix['Glow run | canoe']], 3))
retime = json.load(open('work/u5-gen-inputs/retime.json'))
W = timing.remap_fn([tuple(e) for e in retime['edits']])
for v in [1542, 1583, 1644, 1701, 1743, 1785, 1820, 1871, 2084, 2375, 3075, 3136]:
    print('remap', v, W(v))
# arc colour vs shaft colour, mean colour profile, glow all boats drawn window
for f in [1750, 1900, 2084]:
    print('arccol', f, np.round(col[f-1, ix['Arc | canoe 32']], 3), 'shaftcol', np.round(col[f-1, ix['Shaft | canoe']], 3),
          'headcol', np.round(col[f-1, ix['Head | canoe']], 3))
for f in [2375, 2400, 2600, 3100, 3200, 3236]:
    print('meancol', f, 'shaft', np.round(col[f-1, ix['Mean • shaft']], 3), 'head', np.round(col[f-1, ix['Mean • head']], 3),
          'shaftscl', np.round(scl('Mean • shaft', f), 5), 'headscl', np.round(scl('Mean • head', f), 5))
