"""Unit 2 v1 label QA, video side (needs logs/qa_labels_scene.json from qa_labels_scene.py and the rebuilt mp4).
1. spelling: every word of every on-screen label vs the locked transcript (Words.csv, all units) - numerals checked
   against the spoken number words.
2. sync: each flying label's touchdown frame vs its spoken word (±1 frame), word frames moved by the pause edits.
3. contrast: WCAG ratio between the text ink and its plate, measured on the rendered frame (2-cluster luminance
   inside the text box); flag < 3:1.
4. size: glyph height in px at 720p; flag < 20 px (tiny on a phone), note < 24 px (kit minimum)."""
import json, csv, re, subprocess as sp, numpy as np
from PIL import Image
H = '/home/hatch/workspace/projects/section-zero-blender/'; W = H + 'unit2-ravi-v1/'
V = W + 'Unit-02-Ravi-v1.mp4'
PAUSES = [(575, 13), (775, 16), (1020, 16), (1355, -70), (1900, -9), (2182, 15), (2445, -5), (2700, -10)]
def shift(f): return f + sum(d for p, d in PAUSES if f > p)
L = json.load(open(W + 'logs/qa_labels_scene.json'))
A = json.load(open(W + 'logs/apply_u2v1.json'))
words = list(csv.DictReader(open(H + 'work/cut13/Guide/Words.csv', encoding='utf-8-sig')))
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
vocab = {norm(w['Word']) for w in words}
NUM = {'1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '8': 'eight', '16': 'sixteen', '1600': '1600'}
def frame(f):
    raw = sp.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % ((f - 1) / 30 + .005), '-i', V, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE).stdout
    return np.frombuffer(raw, np.uint8).reshape(720, 1280, 3)
def rel_lum(rgb):
    c = rgb / 255.0; c = np.where(c <= .03928, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    return .2126 * c[..., 0] + .7152 * c[..., 1] + .0722 * c[..., 2]
out = dict(labels=[], sync=[])
for n, r in sorted(L.items(), key=lambda kv: kv[1]['first']):
    body = r['body']; toks = [t for t in re.split(r'\s+', body) if t]
    spell = []
    for t in toks:
        k = norm(t)
        if not k: continue
        ok = k in vocab or NUM.get(k, '') in vocab or k == '1600'
        spell.append((t, ok))
    b = r['best']; x0, y0, x1, y1 = [max(0, v) for v in b['box']]; x1 = min(1280, x1); y1 = min(720, y1)
    con = None
    if x1 - x0 > 3 and y1 - y0 > 3:
        im = frame(b['frame'] + 6 if b['frame'] + 6 <= r['last'] else b['frame'])[y0:y1, x0:x1].reshape(-1, 3).astype(float)
        lum = rel_lum(im); t = np.median(lum)
        for _ in range(20):
            lo, hi = lum[lum <= t], lum[lum > t]
            if len(lo) == 0 or len(hi) == 0: break
            t = (np.percentile(lo, 50) + np.percentile(hi, 50)) / 2
        lo, hi = lum[lum <= t], lum[lum > t]
        if len(lo) and len(hi):
            Ld, Ll = np.percentile(lo, 20), np.percentile(hi, 80)
            con = round((Ll + .05) / (Ld + .05), 2)
    gp = b['glyph_px']
    out['labels'].append(dict(object=n, text=body, visible_frames='%d-%d' % (r['first'], r['last']), measured_at=b['frame'], box=b['box'],
                              spelling='PASS' if all(ok for _, ok in spell) else 'FLAG ' + ','.join(t for t, ok in spell if not ok),
                              glyph_px=gp, size='FLAG tiny (<20 px)' if gp < 20 else ('NOTE under 24 px' if gp < 24 else 'PASS'),
                              contrast=con, contrast_verdict=('FLAG <3:1' if con is not None and con < 3 else ('PASS' if con else 'n/a'))))
# sync: flying labels' touchdown vs spoken word
CUE = {'ID | print canoe': ('canoe', 57), 'ID | print yacht': ('yacht', 92), 'ID | print galleon': ('galleon', 126),
       'B013 | Card galleon': ('galleon', 724), 'B013 | Card yacht': ('yacht?', 754), 'B013 | Card canoe': (None, None),
       'Rank | canoe': (None, None), 'Rank | yacht': (None, None), 'Rank | galleon': (None, None),
       'B017 | Era ticket': ('era.', 1792), 'B010 | Carry the four': ('four', 197)}
u2 = [w for w in words if w['Unit'] == '2']
for n, f in A['flights'].items():
    if n not in CUE: continue
    w, wf = CUE[n]
    land_new = shift(f['C']) if n != 'B010 | Carry the four' or f['C'] == 196 else shift(f['C'])
    if w is None:
        out['sync'].append(dict(label=n, lands=land_new, word=None, verdict='n/a (no spoken cue; arrival kept from Cut 13 order)')); continue
    cand = [x for x in u2 if norm(x['Word']) == norm(w) and abs(int(x['Local frame']) - wf) <= 2]
    wl = shift(int(cand[0]['Local frame'])) if cand else None
    d = None if wl is None else land_new - wl
    out['sync'].append(dict(label=n, lands=land_new, word=w, word_frame=wl, diff=d, verdict='PASS' if d is not None and abs(d) <= 1 else 'FLAG'))
json.dump(out, open(W + 'logs/qa_labels.json', 'w'), indent=1, ensure_ascii=False)
for x in out['labels']: print(x['text'][:24].ljust(24), x['visible_frames'], x['spelling'], x['glyph_px'], x['size'], x['contrast'], x['contrast_verdict'])
for x in out['sync']: print(x)
