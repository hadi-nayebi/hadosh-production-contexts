"""Moving test 2 (review-proof-v1 G8): the KF20 region move in depth with the web's wave on "multiplied", 60 frames
(frames/kf20/f001..f060.png, film 75.40-77.37 s). Checks:
  times        mean / max / min render seconds a frame (budget 25 s)
  sky          mean absolute frame-to-frame change in the sky band (8-bit levels): flicker shows above ~1 level
  speck energy the summed luminance of small bright points (town lights, farms, road lamps) in the land band per frame,
               its frame-to-frame relative change and its second difference: shimmer shows as jumps that do not follow
               the move (the wave brightens the towns from frame 14 to 31 by design, a smooth rise)
  point flicker the 2.3 px lights' high-pass energy frame to frame in a land window that holds no wave (the inland
               north, lit before the move starts)
Writes renders/moving_test_kf20.json and the 720p / 1080p encodes.
usage: python3 panalyze20.py"""
import os
import json
import subprocess
import numpy as np
from PIL import Image

PROOF = '/home/claude/q4/wt/studio/04-style/directions/proof'
FD = f'{PROOF}/frames/kf20'


def lum8(a):
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def box_mean(a, r=2):
    k = 2 * r + 1
    p = np.pad(a, r, mode='edge')
    c = np.cumsum(np.cumsum(p, 0), 1)
    c = np.pad(c, ((1, 0), (1, 0)))
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def main():
    times = json.load(open(f'{FD}/times.json'))
    tv = np.array([times[k] for k in sorted(times, key=int)])
    files = sorted(f for f in os.listdir(FD) if f.startswith('f') and f.endswith('.png'))
    Lm = [lum8(np.asarray(Image.open(f'{FD}/{f}').convert('RGB')).astype(np.float32)) for f in files]
    sky = [l[20:220, 100:1820] for l in Lm]
    sky_d = [float(np.mean(np.abs(sky[i + 1] - sky[i]))) for i in range(len(sky) - 1)]
    spk = []
    for l in Lm:
        c = l[330:1060, 0:1920]
        m = c - box_mean(c, 3)
        spk.append(float(np.sum(np.clip(m - 20.0, 0, None))))
    spk = np.array(spk)
    rel = np.abs(np.diff(spk)) / np.maximum(spk[:-1], 1.0)
    d2 = np.abs(np.diff(spk, 2)) / np.maximum(spk[1:-1], 1.0)
    far = []
    for l in Lm:
        c = l[330:420, 100:1100]                         # the far inland band (lit before the wave, small points)
        m = c - box_mean(c, 2)
        far.append(float(np.sum(np.clip(m - 15.0, 0, None))))
    far = np.array(far)
    far_rel = np.abs(np.diff(far)) / np.maximum(far[:-1], 1.0)
    for (name, extra) in (('moving_test_kf20_720p.mp4', ['-vf', 'scale=1280:720:flags=lanczos', '-crf', '23']), ('moving_test_kf20_1080p.mp4', ['-crf', '18'])):
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{FD}/f%03d.png'] + extra[:-2] + ['-c:v', 'libx264'] + extra[-2:] +
                       ['-preset', 'slow', '-pix_fmt', 'yuv420p', f'{PROOF}/renders/{name}'], check=False)
    mp4 = f'{PROOF}/renders/moving_test_kf20_720p.mp4'
    kbps = round(os.path.getsize(mp4) * 8 / 1000 / (len(files) / 30.0), 0) if os.path.exists(mp4) else None
    out = dict(frames=len(files), film_s=[75.40, 77.37],
               render_s=dict(mean=round(float(tv.mean()), 2), max=float(tv.max()), min=float(tv.min()), total_min=round(float(tv.sum()) / 60, 1)),
               sky_change_levels=dict(mean=round(float(np.mean(sky_d)), 3), max=round(float(np.max(sky_d)), 3)),
               speck_energy_rel_step=dict(mean=round(float(np.mean(rel)), 4), max=round(float(np.max(rel)), 4)),
               speck_energy_second_diff=dict(mean=round(float(np.mean(d2)), 4), max=round(float(np.max(d2)), 4)),
               far_points_rel_step=dict(mean=round(float(np.mean(far_rel)), 4), max=round(float(np.max(far_rel)), 4)),
               h264_720p_crf23_kbps=kbps)
    json.dump(dict(summary=out, sky_change=sky_d, speck=spk.tolist(), far=far.tolist(), times=tv.tolist()),
              open(f'{PROOF}/renders/moving_test_kf20.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
