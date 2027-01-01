"""Compose cloud-sheet.jpg from the rendered panels (run after lcloud_sheet.py panels and lpaint.py)."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lsheet as SH  # noqa: E402

R = SH.R
t = SH.times()


def cap(key, text):
    s = t.get(key, {}).get('seconds')
    return '%s  (%s s/frame, 1920x1080, 16 spp)' % (text, s) if s else text


def p(n):
    return os.path.join(R, n)


rows = [
    dict(kind='panels', items=[(p('cloud_street.png'), cap('cloud_street', 'From the street, 1.3 km')),
                               (p('cloud_eye.png'), cap('cloud_eye', 'Eye level, 2 km')),
                               (p('cloud_sea.png'), cap('cloud_sea', 'From the sea, 8 km'))]),
    dict(kind='panels', items=[(p('cloud_above.png'), cap('cloud_above', 'From above, 4.3 km up')),
                               (p('cloud_night.png'), cap('cloud_night', 'Night (moon key, city bounce)')),
                               (p('cloud_kf16.png'), cap('cloud_kf16', 'Film camera KF16 (film scale)'))]),
    dict(kind='text', lines=['Comparison with the painted targets (same cloud, one fixed size: about 1.8 km across, crown 1,456 m)']),
    dict(kind='panels', items=[(p('cmp_kf36_cloud.png'), 'Concept KF36, top left (target)'),
                               (p('cloud_kf36look_sky.png'), cap('cloud_kf36look_sky', 'Ours v2, KF36-like framing, painted sky streaks')),
                               (p('cloud_kf36look_sky_paint.png'), 'Same + painted finish (Kuwahara + dabs + canvas, 2.1 s)')]),
    dict(kind='panels', items=[(p('cmp_kf20_cloud.png'), 'Concept KF20, the cloud by the coast (target)'),
                               (p('cmp_kf07.png'), 'Concept KF07 (the clearest cumulus target)'),
                               (p('cloudv1_eye.png'), 'Ours v1 (yesterday): 777 lobes, grey, lit rim only')]),
    dict(kind='390', items=[(p('cloud_street.png'), 'street'), (p('cloud_eye.png'), '2 km'), (p('cloud_kf36look.png'), 'KF36 framing'),
                            (p('cloud_kf16.png'), 'KF16'), (p('cloud_night.png'), 'night')]),
    dict(kind='crops', size=540, items=[(p('cloud_kf36look_sky.png'), (140, 60, 680, 600), 'v2 render, 1:1'),
                                        (p('cloud_kf36look_sky_paint.png'), (140, 60, 680, 600), 'v2 + painted finish, 1:1'),
                                        (p('cmp_kf07.png'), (560, 60, 1100, 600), 'KF07 concept, 1:1'),
                                        (p('cloud_street.png'), (560, 480, 1100, 1020), 'v2 base from the street, 1:1')]),
    dict(kind='text', lines=[
        'What changed (v1 -> v2): 61 heads (8 masses, 32 first-generation, 13 second-generation above 480 m) instead of 777; gentle billows; a painter\'s key',
        '(every head lit on its sun side across its own terminator, softly occluded by the mass) indexing a ramp sampled from KF07/KF36: mauve shadow -> rose -> peach -> cream.',
        'Key direction 215 deg / 38 deg (the bright western arc as the film cameras see it, bearings 296-321); the setting sun (255 / 20) still gives the forward-scatter rim.',
        'Render: Cycles, emission + absorption only (no lights sampled), biased volume at step rate 0.2, 16 spp, no denoiser. Step 0.3 saves 22 % but shows grain at 1:1.',
        'Budget: 25 s/frame. Framings where the cloud is small or mid (KF16 11 s, sea 13 s, above 14 s, night 21 s) pass; cloud filling the frame (street 31 s, eye 38 s, quay 29 s) is over.',
        'Painted finish (lpaint.py, compositor): Kuwahara anisotropic size 10 over an underpainting of short horizontal dabs (0.26) + canvas grain (0.08): reads closer',
        'to the paintings on sky and cloud (directional strokes, scalloped rims); at 0.35 with round dabs it was a camouflage mottle (rejected). 2-3 s per frame. Kept.',
        'Weakest points: heads are still similar in size along the crown (the targets vary more); the volume reads softer than the paintings\' crisp rims at 1:1; base shows faint slice striation up close.',
    ]),
]
out = os.path.join(SH.LOOK, 'cloud-sheet.jpg')
SH.sheet(out, 'Look development: THE cloud, v2 (pre-lit volume, painted ramp)',
         '2027-01-01. One cumulus, one size, six views, against concepts KF36, KF20 and KF07. Painted finish tested on the KF36 framing.',
         rows)
print(out)
