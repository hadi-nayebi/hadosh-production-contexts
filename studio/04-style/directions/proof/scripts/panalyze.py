"""Condition 6 checks on the moving test's frames (frames/kf02/f001..f060.png): times, temporal artefacts and type.
  times        mean / max / min render seconds per frame (frames/kf02/times.json)
  sky noise    mean absolute frame-to-frame change in the sky band (8-bit levels); the sky is far, so a moving
               camera changes it slowly: anything above ~1 level is sample noise or flicker
  water noise  the river's high-pass energy per frame (pixel minus its 5x5 mean, std, 8-bit) and its frame-to-frame
               spread: denoiser flicker would show as the high-pass level jumping between frames
  speck energy the summed luminance of small bright points (lit windows, lamps, tokens) in the city band per frame and
               its frame-to-frame relative change: shimmer shows as jumps, steady motion as a smooth curve
  type         each frame's text measured as the reviewers measure (box from text_geo.json)
Also writes a 720p H.264 encode of the clip (CRF 23) with its bitrate.
usage: python3 panalyze.py"""
import os
import json
import subprocess
import numpy as np
from PIL import Image
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PROOF = '/home/claude/q4/wt/studio/04-style/directions/proof'
FD = f'{PROOF}/frames/kf02'


def lum8(a):
    return (0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2])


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
    F = [np.asarray(Image.open(f'{FD}/{f}').convert('RGB')).astype(np.float32) for f in files]
    L = [lum8(a) for a in F]
    sky = [l[20:200, 200:1700] for l in L]
    sky_d = [float(np.mean(np.abs(sky[i + 1] - sky[i]))) for i in range(len(sky) - 1)]
    wat = [l[880:1060, 60:420] for l in L]
    hp = [float(np.std(w - box_mean(w, 2))) for w in wat]
    city = [l[600:690, 0:1900] for l in L]          # the skyline band above the line: far windows, tower lights, lamps
    spk = []
    for c in city:
        m = c - box_mean(c, 3)
        spk.append(float(np.sum(np.clip(m - 25.0, 0, None))))
    spk = np.array(spk)
    spk_rel = np.abs(np.diff(spk)) / np.maximum(spk[:-1], 1.0)
    # type on every frame
    import pkit_measure as PM
    geo = json.load(open(f'{FD}/text_geo.json'))
    typ = {}
    for i, f in enumerate(files):
        fr = int(f[1:4])
        g = geo[str(fr)]
        m = PM.type_measure(f'{FD}/{f}', g['box'])
        m['em_px'] = g['em']
        m['crossings'] = g['crossings']
        typ[fr] = m
    ratios = [typ[k]['ratio'] for k in typ]
    halos = [typ[k]['halo_ratio'] for k in typ]
    ems = [typ[k]['em_px'] for k in typ]
    # 720p H.264 encode
    mp4 = f'{PROOF}/renders/moving_test_kf02_720p.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{FD}/f%03d.png', '-vf', 'scale=1280:720:flags=lanczos',
                    '-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-pix_fmt', 'yuv420p', mp4], check=False)
    mp4f = f'{PROOF}/renders/moving_test_kf02_1080p.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', f'{FD}/f%03d.png', '-c:v', 'libx264', '-crf', '18',
                    '-preset', 'slow', '-pix_fmt', 'yuv420p', mp4f], check=False)
    kbps = None
    if os.path.exists(mp4):
        kbps = round(os.path.getsize(mp4) * 8 / 1000 / (len(files) / 30.0), 0)
    out = dict(frames=len(files), render_s=dict(mean=round(float(tv.mean()), 2), max=float(tv.max()), min=float(tv.min()), total_min=round(float(tv.sum()) / 60, 1)),
               sky_change_levels=dict(mean=round(float(np.mean(sky_d)), 3), max=round(float(np.max(sky_d)), 3)),
               water_highpass=dict(mean=round(float(np.mean(hp)), 3), spread=round(float(np.std(hp)), 3), max_step=round(float(np.max(np.abs(np.diff(hp)))), 3)),
               speck_energy_rel_step=dict(mean=round(float(np.mean(spk_rel)), 4), max=round(float(np.max(spk_rel)), 4)),
               type=dict(ratio_min=min(ratios), ratio_mean=round(float(np.mean(ratios)), 2), halo_min=min(halos), em_min=min(ems), em_max=max(ems),
                         title_safe_all=all(typ[k]['title_safe'] for k in typ), crossings_any=any(typ[k]['crossings'] for k in typ)),
               h264_720p_crf23_kbps=kbps)
    json.dump(dict(summary=out, per_frame_type=typ, sky_change=sky_d, water_hp=hp, speck=spk.tolist()), open(f'{PROOF}/renders/moving_test.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
