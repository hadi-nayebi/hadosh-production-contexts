"""Evidence frames for the review gate, cut from the delivered MP4 (not from previews).

  python3 tools/qa/gate_frames.py renders/quadrillion-claude-scale.mp4 reviews/r1-evidence

Writes:
  contact-NN.jpg     1 frame per second at 480x270 (25%), 4 columns, 40 frames a sheet
  phone-NN.jpg       the opening 15 s and every second with a label, at 390 px wide (phone view)
  seams.jpg          every shot change (a group or plate fading in) in the units: 0.2 s before, 0.4 s after
  frozen.txt         runs of 0.5 s or more with almost no change between frames (under 0.05 mean abs), opening and end card marked intended
"""
import json, os, subprocess, sys, glob
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
mp4, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

def frame(t, w):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', mp4, '-frames:v', '1', '-vf', f'scale={w}:-2',
                        '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, check=True).stdout
    import io; return Image.open(io.BytesIO(p)).convert('RGB')

dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mp4],
                           capture_output=True, text=True).stdout)

def sheet(times, w, cols, name, per=40):
    for k in range(0, len(times), per):
        ts = times[k:k+per]; ims = [frame(t, w) for t in ts]; h = ims[0].height
        rows = (len(ims)+cols-1)//cols; S = Image.new('RGB', (w*cols, (h+18)*rows), (20, 20, 20))
        for i, (t, im) in enumerate(zip(ts, ims)):
            x, y = (i % cols)*w, (i//cols)*(h+18); S.paste(im, (x, y+18)); ImageDraw.Draw(S).text((x+4, y+3), f'{t:.1f} s', fill=(255, 0, 255))
        S.save(os.path.join(out, f'{name}-{k//per:02d}.jpg'), quality=88)

# 1. contact sheet, 1 fps at 25 %
sheet([t+0.5 for t in range(int(dur))], 480, 4, 'contact')

# 2. phone view: the opening 15 s, then every second that shows readable text (from the renderer's QA log)
V = json.load(open(os.path.join(ROOT, 'video.json')))
lab_t = set(range(15))
for smp in json.load(open(os.path.join(ROOT, 'qa', 'text.json'))):
    if any(x['alpha'] >= 0.6 for x in smp['texts']): lab_t.add(int(smp['t']))
sheet([t+0.5 for t in sorted(lab_t) if t+0.5 < dur], 390, 5, 'phone', per=50)

# 3. seams: every group or plate that fades in (a shot change) in the units, in film time
cuts = []
def walk(n):
    if isinstance(n, dict):
        if n.get('type') in ('group', 'image', 'space3d') and isinstance(n.get('in'), dict) and isinstance(n['in'].get('at'), (int, float)): cuts.append(n['in']['at'])
        for x in n.values(): walk(x)
    elif isinstance(n, list):
        for x in n: walk(x)
for u in V['units']: walk(json.load(open(os.path.join(ROOT, u['src']))))
cuts = sorted(set(round(c, 2) for c in cuts if 0.3 < c < dur-0.3))
ims = [(c, frame(c-0.2, 480), frame(c+0.4, 480)) for c in cuts]
if ims:
    h = ims[0][1].height; S = Image.new('RGB', (960, (h+18)*len(ims)), (20, 20, 20))
    for i, (c, a, b) in enumerate(ims):
        y = i*(h+18); S.paste(a, (0, y+18)); S.paste(b, (480, y+18))
        ImageDraw.Draw(S).text((4, y+3), f'cut {c:.2f} s: -0.2 s | +0.4 s', fill=(255, 0, 255))
    S.save(os.path.join(out, 'seams.jpg'), quality=88)

# 4. frozen stretches: the mean absolute change between consecutive frames (192x108 grey, 0-255) per frame.
#    Moving shots measure 0.3-3. FROZEN is 0.25/255 (review 4: 0.05 was stricter than ffmpeg freezedetect at -60 dB and
#    missed real holds). Any run under FROZEN for HOLD s or more is listed. A run is intended only if it lies inside a hold
#    that video.json lists under "holds" with its reason (the opening and the end card are listed there too).
FROZEN, HOLD = 0.25, 0.5
import json
HOLDS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../video.json'))).get('holds', [])
def intended(a_, b_):
    for h in HOLDS:
        if a_ >= h['at'][0] - 0.2 and b_ <= h['at'][1] + 0.2: return 'intended: ' + h['why']
    return 'UNINTENDED'
import numpy as np
W, H = 192, 108
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', mp4, '-vf', f'scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
prev, dd = None, []
while True:
    buf = p.stdout.read(W*H)
    if len(buf) < W*H: break
    f = np.frombuffer(buf, np.uint8).astype(np.int16)
    if prev is not None: dd.append(float(np.abs(f-prev).mean()))
    prev = f
holds, st = [], None
for i, v in enumerate(dd + [99.0]):
    if v < FROZEN and st is None: st = i
    if v >= FROZEN and st is not None:
        a_, b_ = (st+1)/30, (i+1)/30
        if b_-a_ >= HOLD: holds.append((a_, b_, intended(a_, b_)))
        st = None
with open(os.path.join(out, 'frozen.txt'), 'w') as f:
    f.write(f'Runs of {HOLD} s or more where consecutive frames change by under {FROZEN} (mean abs, 192x108 grey, 0-255); moving shots measure 0.3-3:\n')
    for a_, b_, why in holds: f.write(f'{a_:.2f}\t{b_:.2f}\t{b_-a_:.2f} s\t{why}\n')
    if not holds: f.write('none\n')
print(f'{int(dur)} contact frames, {len(cuts)} seams, {sum(h[2]=='UNINTENDED' for h in holds)} unintended holds -> {out}')
