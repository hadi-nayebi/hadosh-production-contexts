"""Evidence frames for the review gate, cut from the delivered MP4 (not from previews).

  python3 tools/qa/gate_frames.py renders/quadrillion-claude-scale.mp4 reviews/r1-evidence

Writes:
  contact-NN.jpg     1 frame per second at 480x270 (25%), 4 columns, 40 frames a sheet
  phone-NN.jpg       the opening 15 s and every second with a label, at 390 px wide (phone view)
  seams.jpg          every unit boundary and every shot change in video.json / direction.json:
                     the frames 0.2 s before and 0.2 s after, full width 960
  frozen.txt         stretches where consecutive frames are identical (unintended holds show up here)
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

# 2. phone view: the opening 15 s, then every second that shows a label
V = json.load(open(os.path.join(ROOT, 'video.json')))
lab_t = set(range(15))
for u in V['units']:
    for L in json.load(open(os.path.join(ROOT, 'qa', f"labels-{u['id']}.json")))['labels']:
        a, b = L['t']; b = 151 if b is None else b; lab_t.update(range(int(a+0.6), int(min(b, 150.9))+1))
sheet([t+0.5 for t in sorted(lab_t) if t+0.5 < dur], 390, 5, 'phone', per=50)

# 3. seams: unit boundaries plus every shot start recorded by the authoring scripts
cuts = sorted({u['start'] for u in V['units'][1:]})
for u in V['units']:                       # every stage (shot) start inside a unit, in film time
    D = json.load(open(os.path.join(ROOT, u['src'])))
    for n in D['root'].get('children', []):
        if n.get('type') == 'stage' and 'time' in n: cuts.append(u['start'] + n['time'][0])
cuts = sorted(set(round(c, 2) for c in cuts if 0.3 < c < dur-0.3))
ims = [(c, frame(c-0.2, 480), frame(c+0.2, 480)) for c in cuts]
if ims:
    h = ims[0][1].height; S = Image.new('RGB', (960, (h+18)*len(ims)), (20, 20, 20))
    for i, (c, a, b) in enumerate(ims):
        y = i*(h+18); S.paste(a, (0, y+18)); S.paste(b, (480, y+18))
        ImageDraw.Draw(S).text((4, y+3), f'cut {c:.2f} s: -0.2 s | +0.2 s', fill=(255, 0, 255))
    S.save(os.path.join(out, 'seams.jpg'), quality=88)

# 4. frozen stretches (mpdecimate keeps only frames that differ; gaps > 0.5 s are holds)
log = subprocess.run(['ffmpeg', '-v', 'info', '-i', mp4, '-vf', 'mpdecimate=hi=64*4:lo=64*2:frac=0.33,showinfo', '-an', '-f', 'null', '-'],
                     capture_output=True, text=True).stderr
ts = [float(l.split('pts_time:')[1].split()[0]) for l in log.splitlines() if 'pts_time:' in l]
holds = [(a, b) for a, b in zip(ts, ts[1:]) if b-a > 0.5]
with open(os.path.join(out, 'frozen.txt'), 'w') as f:
    f.write('Stretches longer than 0.5 s with no visible change (start s, end s):\n')
    for a, b in holds: f.write(f'{a:.2f}\t{b:.2f}\t{b-a:.2f} s\n')
print(f'{int(dur)} contact frames, {len(cuts)} seams, {len(holds)} holds > 0.5 s -> {out}')
