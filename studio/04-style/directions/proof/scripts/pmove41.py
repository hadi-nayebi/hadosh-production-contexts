"""v4.1 (review-proof-v4 items 5 and 6) on moving test 4.1 (frames/kf20, the same 60-frame layout move as v4;
v4's frames kept in frames/kf20_v4):
  plume grain   the left plume's top, per frame: a box tracked from the inland station's screen point and scaled by
                its distance (the camera path is the same in v4 and v4.1, so the boxes match); grain = std of
                (luma - 3x3 median) inside the box; v4 and v4.1 frames 41-60 (the dive, where v4's top stippled)
  line read     at 390 px wide (the 720p encode decoded and scaled, as the client's phone): the warm web's pixels
                (R - B > 18 and R > 70 on the 390 px frame) counted per frame, v4 and v4.1: the wave must read as a
                growth of warm light out from the stations, not a faint warming
  render times  mean / max a frame
Writes renders/moving_test_kf20_v41.json; encodes renders/moving_test_kf20_720p.mp4 and _1080p.mp4 (v4's in v4/).
usage: python3 pmove41.py"""
import os, json, subprocess
import numpy as np
from PIL import Image
from scipy.ndimage import median_filter

P = '/home/claude/q4/wt/studio/04-style/directions/proof'
FD, FD4 = f'{P}/frames/kf20', f'{P}/frames/kf20_v4'


def lum(a):
    return a @ np.array([0.2126, 0.7152, 0.0722])


def plume_box(c, ref):
    u, v = c['stations_px'][1]
    p = np.array(c['pos']); s0 = np.array([-27000.0, 0.0])
    d = np.linalg.norm(p - np.array(ref['pos'])) * 0 + 1.0
    # scale by the station's distance from the camera (key / this frame)
    st = np.array(STATION1 + [0.0])
    k = np.linalg.norm(np.array(ref['pos']) - st) / np.linalg.norm(p - st)
    return [int(u + (-10) * k), int(v - 250 * k), int(u + 190 * k), int(v - 120 * k)]


def grain(img, box):
    L = lum(np.asarray(Image.open(img).convert('RGB')).astype(float))
    x0, y0, x1, y1 = [int(q) for q in box]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(L.shape[1], x1), min(L.shape[0], y1)
    c = L[y0:y1, x0:x1]
    if c.size < 50:
        return None
    return float((c - median_filter(c, 3)).std())


def warm390(mp4, n):
    out = []
    tmp = '/tmp/pf/dec390'
    os.makedirs(tmp, exist_ok=True)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', mp4, '-vf', 'scale=390:-2:flags=lanczos', f'{tmp}/d%03d.png'], check=True)
    for i in range(1, n + 1):
        a = np.asarray(Image.open(f'{tmp}/d{i:03d}.png').convert('RGB')).astype(float)
        out.append(int(((a[..., 0] - a[..., 2] > 18) & (a[..., 0] > 70)).sum()))
    return out


b = json.load(open(f'{FD}/build.json'))
STATION1 = [-27000.0, float(b.get('station1_y', 0.0))]
import sys
sys.path.insert(0, f'{P}/scripts')
STATION1 = [float(v) for v in b['stations_world'][1]] if 'stations_world' in b else STATION1
ref = b['cams'][30]
res = dict(plume=[], frames=list(range(41, 61)))
for f in range(41, 61):
    c = b['cams'][f - 1]
    bx = plume_box(c, ref)
    g4 = grain(f'{FD4}/f{f:03d}.png', bx); g41 = grain(f'{FD}/f{f:03d}.png', bx)
    res['plume'].append(dict(f=f, box=bx, v4=None if g4 is None else round(g4, 2), v41=None if g41 is None else round(g41, 2)))
ok = [r for r in res['plume'] if r['v4'] and r['v41']]
res['plume_grain_median'] = dict(v4=round(float(np.median([r['v4'] for r in ok])), 2), v41=round(float(np.median([r['v41'] for r in ok])), 2))
for (name, extra) in (('moving_test_kf20_720p.mp4', ['-vf', 'scale=1280:720:flags=lanczos', '-crf', '23']), ('moving_test_kf20_1080p.mp4', ['-crf', '18'])):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{FD}/f%03d.png'] + extra[:-2] + ['-c:v', 'libx264'] + extra[-2:] +
                   ['-preset', 'slow', '-pix_fmt', 'yuv420p', f'{P}/renders/{name}'], check=True)
res['warm390_v4'] = warm390(f'{P}/v4/moving_test_kf20_720p.mp4', 60)
res['warm390_v41'] = warm390(f'{P}/renders/moving_test_kf20_720p.mp4', 60)
t = json.load(open(f'{FD}/times.json'))
tv = np.array([t[str(f)] for f in range(1, 61) if str(f) in t])
res['render_s'] = dict(mean=round(float(tv.mean()), 2), max=float(tv.max()), n=int(len(tv)))
json.dump(res, open(f'{P}/renders/moving_test_kf20_v41.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ('plume',)}, indent=1))
