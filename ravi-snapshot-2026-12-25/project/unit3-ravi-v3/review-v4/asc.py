import numpy as np, json, sys
from PIL import Image
from scipy import ndimage as nd
D = '/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v3/'
cards = json.load(open(D + 'handoff/u3-f4084-cards.json'))['boat_cards']
ASC = {'houseboat': 'hb', 'coracle': 'l', 'carrack': 'k', 'hovercraft': 'hf', 'runabout': 'b', 'longship': 'lh',
       'trireme': 't', 'kayak': 'k', 'canoe': '', 'galleon': 'l', 'speedboat': 'db', 'yacht': 'ht'}


def measure(img, box, thr):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    a = np.asarray(Image.open(img).convert('L').crop((x0 - 4, y0 - 6, x1 + 4, y1 + 6))).astype(int)
    m = a < thr
    lab, n = nd.label(m)
    comps = []
    for i, s in enumerate(nd.find_objects(lab), 1):
        h = s[0].stop - s[0].start
        if (lab[s] == i).sum() < 6: continue
        comps.append((s[0].start, s[0].stop - 1, s[1].start, h))
    if not comps: return None
    bottoms = np.array([c[1] for c in comps])
    base = int(np.median(bottoms))
    tops_on_base = [c[0] for c in comps if abs(c[1] - base) <= 1]
    tops_all = [c[0] for c in comps]
    xh = int(np.median(tops_on_base))
    asc_top = min(tops_on_base)
    return {'asc': base - asc_top + 1, 'xheight': base - xh + 1, 'ncomp': len(comps)}


def frame_report(img, label):
    out = {}
    for w, c in cards.items():
        box = c['ink']['screen_box_px']
        if not ASC.get(w): continue
        r90 = measure(img, box, 90)
        a = np.asarray(Image.open(img).convert('L')).astype(int)
        out[w] = {'thr90': r90}
    return out


if __name__ == '__main__':
    res = {}
    for f in sys.argv[1:]:
        res[f] = frame_report(D + 'review-v4/fr/%s.png' % f, f)
        print(f, {w: (v['thr90'] or {}).get('asc') for w, v in res[f].items()},
              {w: (v['thr90'] or {}).get('xheight') for w, v in res[f].items()})
    json.dump(res, open(D + 'review-v4/asc.json', 'w'), indent=1)
