"""Measured text contrast on the delivered MP4 (WCAG 2.2 SC 1.4.3: 4.5:1, 3:1 for titles and 'number' type).
For each readable text element (from the renderer's QA log, qa/text.json) one frame is cut where it is fully
opaque and wholly in frame, in the middle of its read span (samples past a declared read window are left out). Inside its box, pixels close to the tier's colour are the text; the
rest of the box, at least 2 px away from any glyph pixel (anti-aliased edges are neither), is the local background. The worst case is used: the 75th-percentile background luminance for
light text, the 25th for dark text.   python3 tools/qa/contrast.py renders/x.mp4 [--out reviews/r4-contrast.md]"""
import json, os, subprocess, sys, io
import numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
mp4 = sys.argv[1]; out = sys.argv[sys.argv.index('--out')+1] if '--out' in sys.argv else None
V = json.load(open(os.path.join(ROOT, 'video.json'))); TY = V['style']['type']
def lin(c): c = c/255.0; return np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)
def lum(rgb): return 0.2126*lin(rgb[..., 0])+0.7152*lin(rgb[..., 1])+0.0722*lin(rgb[..., 2])
def hexrgb(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)
spans = {}
for s in json.load(open(os.path.join(ROOT, 'qa', 'text.json'))):
    for x in s['texts']:
        if x['alpha'] < 0.98 or x.get('after'): continue   # measured while it is to be read, not as it rides out with its object
        b = x['box']
        if b[0] < 0 or b[1] < 0 or b[0]+b[2] > 1920 or b[1]+b[3] > 1080: continue   # wholly in frame only
        k = (x['id'], x['text']); spans.setdefault(k, []).append((s['t'], x))
def frame(t):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(p)).convert('RGB')).astype(float)
rows = []; fails = 0
for (nid, text), L in sorted(spans.items(), key=lambda kv: kv[1][0][0]):
    t, x = L[len(L)//2]; tier = TY.get(x['tier'] or '', {}); col = tier.get('color')
    if not col or not col.startswith('#') or len(text.strip()) < 2: continue
    b = [int(round(v)) for v in x['box']]; F = frame(t)
    x0, y0 = max(0, b[0]-4), max(0, b[1]-4); x1, y1 = min(1920, b[0]+b[2]+4), min(1080, b[1]+b[3]+4)
    B = F[y0:y1, x0:x1]; c = hexrgb(col); D = np.linalg.norm(B - c, axis=2)
    near = D < 110                                   # glyph pixels and their anti-aliased edges
    for _ in range(2):                               # grow by 2 px: edge blends are neither text nor background
        g = near.copy(); g[1:] |= near[:-1]; g[:-1] |= near[1:]; g[:, 1:] |= near[:, :-1]; g[:, :-1] |= near[:, 1:]; near = g
    P = B.reshape(-1, 3); d = D.reshape(-1); txt = P[d < 40]; bg = B[~near]
    if len(bg) < 20: continue
    Lt = float(np.median(lum(txt))) if len(txt) >= 20 else float(lum(c)); Lb = lum(bg); light = Lt > float(np.median(Lb))   # Lt: the text as rendered (filters can shift it)
    Lb = float(np.percentile(Lb, 75 if light else 25)); r = (max(Lt, Lb)+0.05)/(min(Lt, Lb)+0.05)
    need = 3.0 if x['tier'] in ('title', 'number') else 4.5; ok = r >= need; fails += not ok
    rows.append(f"| {t:.2f} | {nid} | {text[:40]} | {x['tier']} | {r:.1f} | {need} | {'pass' if ok else 'FAIL'} |")
import time
TL = os.path.join(ROOT, 'qa', 'text.json')
txt = '\n'.join([f'# Contrast on {os.path.relpath(os.path.abspath(mp4), ROOT)}: {len(rows)} elements, {fails} failures', '', f'Frames cut from {os.path.relpath(os.path.abspath(mp4), ROOT)} (written {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(os.path.getmtime(mp4)))}); text boxes from qa/text.json (written {time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(os.path.getmtime(TL)))}).', '', '| t | id | text | tier | ratio | need | result |', '|---|---|---|---|---|---|---|'] + rows)
print(txt); open(out, 'w').write(txt+'\n') if out else None; sys.exit(1 if fails else 0)
