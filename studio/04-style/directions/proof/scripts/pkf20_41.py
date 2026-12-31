"""v4.1 (review-proof-v4 items 4-6) on the KF20 still (and v4's for comparison):
  cloud      width and belly gap come from the build (timings.json); here: the moonlit rim's luma against the body's
             (rim: the cloud's outer 2-5 px on its upper and right edges, where it turns to the moon; body: its inner
             core), both on the cloud's own mask (pixels that differ from the frame with the sky's row median)
  lines      the core's width (FWHM of the luma bump across the line, background-subtracted) on three lines, and its
             peak contrast over the land beside it, at 1080 and on the frame scaled to 390 px wide
  towns      single-pixel lights: local maxima 1-2 px wide over the land band (v4 dust count against v4.1)
usage: python3 pkf20_41.py"""
import json
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, maximum_filter, gaussian_filter, binary_erosion

P = '/home/claude/q4/wt/studio/04-style/directions/proof'


def L_of(p, w=None):
    im = Image.open(p).convert('RGB')
    if w:
        im = im.resize((w, int(round(im.height * w / im.width))), Image.LANCZOS)
    a = np.asarray(im).astype(float)
    return a @ np.array([0.2126, 0.7152, 0.0722]), a


# lines: (p0, p1) along a straight stretch of a lit line (1080 px); the profile is taken across it at its middle
LINES = {'left_star_east': ((520, 572), (820, 527)), 'left_star_south': ((300, 660), (280, 730)), 'right_coast_south': ((1740, 720), (1800, 820))}


def line_profile(L, p0, p1, scale=1.0, half=14):
    p0 = np.array(p0) * scale; p1 = np.array(p1) * scale
    m = (p0 + p1) / 2; t = (p1 - p0) / np.linalg.norm(p1 - p0); n = np.array([-t[1], t[0]])
    best = None
    for dm in np.linspace(-8 * scale, 8 * scale, 33):                   # the line's centre may sit a few px off
        c = m + n * dm
        s = np.arange(-half * scale, half * scale + 0.01, 0.25)
        pr = np.mean([map_coordinates(L, [c[1] + n[1] * s + t[1] * a, c[0] + n[0] * s + t[0] * a], order=1) for a in np.linspace(-6, 6, 7) * scale], 0)
        pk = pr[len(pr) // 2 - int(2 * scale / 0.25): len(pr) // 2 + int(2 * scale / 0.25) + 1].max()
        if best is None or pk > best[0]:
            best = (pk, pr, s)
    pk, pr, s = best
    bg = np.median(np.concatenate([pr[:12], pr[-12:]]))
    h = pr - bg
    above = s[h >= h.max() / 2]
    return dict(fwhm_px=round(float(above.max() - above.min()) / scale, 2) if len(above) else None, peak_over_bg=round(float(h.max()), 1), bg=round(float(bg), 1))


def dust(L):
    band = L[330:1080]
    lm = (band == maximum_filter(band, 5)) & (band - gaussian_filter(band, 3) > 18)
    return int(lm.sum())


def cloud_rim(L, a, box, mask=None):
    x0, y0, x1, y1 = box
    c = L[y0:y1, x0:x1]
    if mask is not None:
        m = mask[y0:y1, x0:x1]
    else:
        sky = np.median(L[y0:y1, x0 - 30:x0 - 5], 1)[:, None]
        m = np.abs(c - sky) > 10
    yy, xx = np.mgrid[0:c.shape[0], 0:c.shape[1]]
    ys = yy[m]; ytop, ybot = ys.min(), ys.max()
    # body: the cloud's core (10 px in from its outline) below its upper third; rim: the band 2-8 px in from the
    # outline over its upper half (the lobes' tops, where the moon is)
    core = binary_erosion(m, iterations=10) & (yy > ytop + (ybot - ytop) / 3)
    ring = binary_erosion(m, iterations=2) & ~binary_erosion(m, iterations=8)
    upper_right = ring & (yy < ytop + (ybot - ytop) / 2)
    return dict(rim_luma=round(float(np.median(c[upper_right])), 1), body_luma=round(float(np.median(c[core])), 1),
                rim_over_body=round(float(np.median(c[upper_right]) / np.median(c[core])), 2), n_rim=int(upper_right.sum()))


out = {}
for tag, p in (('v4', f'{P}/v4/P_KF20.png'), ('v41', f'{P}/renders/P_KF20.png')):
    L, a = L_of(p)
    L390, _ = L_of(p, 390)
    r = dict(lines_1080={k: line_profile(L, *v) for k, v in LINES.items()},
             lines_390={k: line_profile(L390, *v, scale=390 / 1920) for k, v in LINES.items()},
             dust_points=dust(L))
    out[tag] = r
tb = json.load(open(f'{P}/renders/timings.json'))['P_KF20']
L, a = L_of(f'{P}/renders/P_KF20.png')
cb = tb.get('cloud41') and None
out['v41']['cloud'] = dict(width_px=tb['cloud_width_px'], belly_v=tb['cloud_base_px'], city_top_v=tb['city_top_v'],
                           gap_px=round(tb['city_top_v'] - tb['cloud_base_px'], 1), lift_m=tb['cloud_lift_m'])
json.dump(out, open(f'{P}/renders/kf20_v41_checks.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
MK = np.asarray(Image.open(f'{P}/renders/kf20_cloud_mask_v41.png')) > 0
out['v41']['cloud'].update(cloud_rim(L, a, (1480, 470, 1690, 600), mask=MK))
out['v41']['cloud']['sky_beside_luma'] = round(float(np.median(L[470:560, 1440:1480])), 1)
L4, a4 = L_of(f'{P}/v4/P_KF20.png')
out['v4']['cloud'] = dict(width_px=113.1, **cloud_rim(L4, a4, (1467, 448, 1604, 604)))
json.dump(out, open(f'{P}/renders/kf20_v41_checks.json', 'w'), indent=1)
print('CLOUD', out['v41']['cloud'], out['v4']['cloud'])
from scipy.ndimage import median_filter
for tag, p in (('v4', f'{P}/v4/P_KF20.png'), ('v41', f'{P}/renders/P_KF20.png')):
    L_, _ = L_of(p)
    c = L_[405:470, 300:430]
    out[tag]['plume_top_grain_key'] = round(float((c - median_filter(c, 3)).std()), 2)
json.dump(out, open(f'{P}/renders/kf20_v41_checks.json', 'w'), indent=1)
print('GRAIN', out['v4']['plume_top_grain_key'], out['v41']['plume_top_grain_key'])
