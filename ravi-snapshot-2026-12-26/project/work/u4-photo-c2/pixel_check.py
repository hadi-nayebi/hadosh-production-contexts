"""Pixel proof that the print in a rendered still shows the GEN exposure,
not the old packed picture (U4-PHOTO-C2-REDO, REV-U4-PHOTO-C2 must-fix 2).

Measure: shading-invariant. The warped print and each candidate are
downsampled and compared by per-channel Pearson correlation (zero-mean
normalised cross-correlation, ZNCC), which is invariant to the affine
brightness change print shading / DOF / draft noise apply (a*I + b per
channel). Mean-abs-diff is printed for information only and never judged:
the reviewer's probe (correct print blurred + darkened 0.75 vs a similar
old picture shifted 12px at 0.92 brightness) fails any MAD-ratio rule
while ZNCC separates it cleanly (see --selftest).

Judge (calibrated below, not invented): PASS iff
  corr_vs_exposure >= 0.70  AND  corr_vs_exposure >= corr_vs_old + 0.10
Calibration on a real applied print (Unit 3 C5, same 'Photo | Full frame'
asset and bbox): draft still draft/u3/c05/f_3010.png, quad derived by
quad_from_dump.py from unit3-build/dump-gen-c05/gen at f3010, exposure
work/u3-photo-reexpose/B033-exposure-draft.png gives corr 0.865; the
wrong-picture candidate (B040 exposure) gives -0.072; flipped-quad
orientations give at most 0.602. The 0.70 floor sits between the real
applied print and every wrong orientation; the 0.10 margin sits between
the synthetic correct-print margin (+0.222) and the old-showing margin
(-0.219) in --selftest.

Usage: python3 work/u4-photo-c2/pixel_check.py STILL EXPOSURE OLD_PACKED \
           --quad x1,y1;x2,y2;x3,y3;x4,y4   (print corners in STILL pixels,
           TL,TR,BR,BL, from quad_from_dump.py -- never invented)
--selftest: real Unit 3 calibration + reviewer synthetic probe both ways.
Exit 0 PASS, 1 FAIL/REFUSE by name.
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

CORR_FLOOR = 0.70
CORR_MARGIN = 0.10
ZNCC_SIZE = (128, 72)


class PixelRefuse(Exception):
    pass


def warp(img, quad, size):
    """PIL perspective warp of quad (TL,TR,BR,BL in img pixels) to size."""
    if len(quad) != 4 or any(len(p) != 2 or not all(math.isfinite(v) for v in p)
                             for p in quad):
        raise PixelRefuse('quad must be 4 finite (x,y) corners TL,TR,BR,BL, got %r' % (quad,))
    area = 0.5 * abs(sum(quad[k][0] * quad[(k + 1) % 4][1]
                         - quad[(k + 1) % 4][0] * quad[k][1] for k in range(4)))
    if area < 100.0:
        raise PixelRefuse('quad area %.1f px2 is degenerate (print too small to judge)' % area)
    w, h = size
    dst = [(0, 0), (w, 0), (w, h), (0, h)]
    A, b = [], []
    for (x, y), (u, v) in zip(dst, quad):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    coef = np.linalg.solve(np.array(A, float), np.array(b, float))
    return img.transform(size, Image.PERSPECTIVE, coef, Image.BILINEAR)


def mad(a, b):
    return float(np.abs(np.asarray(a, float) - np.asarray(b, float)).mean())


def zncc(a, b):
    """Mean per-channel Pearson correlation after downsampling both to
    ZNCC_SIZE. Invariant to per-channel affine brightness (shading).
    A constant image has no correlation: refuse by name, never NaN-pass."""
    def small(im):
        return np.asarray(im.convert('RGB').resize(ZNCC_SIZE), float)
    x, y = small(a), small(b)
    corrs = []
    for c in range(3):
        xc = x[:, :, c].ravel() - x[:, :, c].mean()
        yc = y[:, :, c].ravel() - y[:, :, c].mean()
        denom = float(np.linalg.norm(xc) * np.linalg.norm(yc))
        if denom <= 0.0 or not math.isfinite(denom):
            raise PixelRefuse('constant/degenerate image channel %d: correlation undefined' % c)
        corrs.append(float(xc @ yc / denom))
    return float(np.mean(corrs)), corrs


def _open(path, what):
    if not os.path.isfile(path):
        raise PixelRefuse('%s missing: %s' % (what, path))
    return Image.open(path).convert('RGB')


def judge(still, exposure, old, quad):
    exp = _open(exposure, 'exposure image')
    old_im = _open(old, 'old packed image').resize(exp.size)
    got = warp(_open(still, 'still'), quad, exp.size)
    corr_exp, per_exp = zncc(got, exp)
    corr_old, per_old = zncc(got, old_im)
    print('corr_vs_exposure %.3f %s corr_vs_old_packed %.3f %s margin %+.3f'
          % (corr_exp, [round(c, 3) for c in per_exp],
             corr_old, [round(c, 3) for c in per_old], corr_exp - corr_old))
    print('mad_vs_exposure %.3f mad_vs_old_packed %.3f (information only, never judged)'
          % (mad(got, exp), mad(got, old_im)))
    ok = corr_exp >= CORR_FLOOR and corr_exp >= corr_old + CORR_MARGIN
    print('PIXEL-CHECK', 'PASS print shows exposure' if ok else
          'FAIL print does not show exposure (floor %.2f, margin %.2f)'
          % (CORR_FLOOR, CORR_MARGIN))
    return ok


def _shaded(im):
    """Print shading stand-in: blur (DOF/draft) + 0.75 darkening."""
    return Image.fromarray(
        (np.asarray(im.filter(ImageFilter.GaussianBlur(2)), float) * 0.75).astype('uint8'))


def selftest():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import quad_from_dump as qd
    results = []

    def case(name, got, want):
        results.append(got == want)
        print('SELFTEST-CASE', name, 'judge', got, 'want', want,
              'OK' if got == want else 'MISMATCH')

    # Real applied print calibration (Unit 3 C5): quad derived from the
    # evaluated dump, orientation TL=(-x,+y) etc. (quad_from_dump).
    record = qd.calibration_record(
        os.path.join(root, 'unit3-build/dump/geom-v6.json'),
        os.path.join(root, 'unit3-build/dump-gen-c05/gen'))
    quad = qd.derive_quad(os.path.join(root, 'unit3-build/dump-gen-c05/gen'),
                          record, 3010, (512, 288))
    print('calibration quad f3010', [(round(x, 1), round(y, 1)) for x, y in quad])
    still = os.path.join(root, 'draft/u3/c05/f_3010.png')
    exp3 = os.path.join(root, 'work/u3-photo-reexpose/B033-exposure-draft.png')
    wrong = os.path.join(root, 'work/u5-photo-reexpose/B040-exposure-draft.png')
    case('real-u3-applied-print', judge(still, exp3, wrong, quad), True)
    # Orientation known-bads: flipped quads must not pass the floor.
    for name, q in (('flip-y', [quad[3], quad[2], quad[1], quad[0]]),
                    ('flip-x', [quad[1], quad[0], quad[3], quad[2]]),
                    ('rot180', [quad[2], quad[3], quad[0], quad[1]])):
        case('real-u3-' + name, judge(still, exp3, wrong, q), False)

    # Reviewer synthetic probe, both directions (non-degenerate old: the
    # same workshop shifted 12px at 0.92 brightness, not the exposure).
    exp4 = _open(os.path.join(root, 'work/u5-photo-reexpose/B040-exposure-draft.png'),
                 'exposure image')
    old = Image.new('RGB', exp4.size)
    old.paste(exp4.transform(exp4.size, Image.AFFINE, (1, 0, -12, 0, 1, 0)), (0, 0))
    old = Image.fromarray((np.asarray(old, float) * 0.92).astype('uint8'))
    tmp = '/tmp/u4-photo-c2-pixel-selftest'
    os.makedirs(tmp, exist_ok=True)
    paths = {}
    for name, im in (('exp', exp4), ('old', old),
                     ('still-correct', _shaded(exp4)), ('still-old', _shaded(old)),
                     ('constant', Image.new('RGB', exp4.size, (128, 128, 128)))):
        paths[name] = os.path.join(tmp, name + '.png')
        im.save(paths[name])
    full = [(0, 0), (512, 0), (512, 288), (0, 288)]
    case('synthetic-correct-shaded', judge(paths['still-correct'], paths['exp'],
                                           paths['old'], full), True)
    case('synthetic-old-showing', judge(paths['still-old'], paths['exp'],
                                        paths['old'], full), False)
    case('degenerate-old-equals-exposure', judge(paths['still-correct'], paths['exp'],
                                                 paths['exp'], full), False)
    for name, fn in (('missing-old', lambda: judge(paths['still-correct'], paths['exp'],
                                                   paths['old'] + '.absent', full)),
                     ('constant-old', lambda: judge(paths['still-correct'], paths['exp'],
                                                    paths['constant'], full)),
                     ('degenerate-quad', lambda: judge(paths['still-correct'], paths['exp'],
                                                       paths['old'],
                                                       [(0, 0), (1, 0), (1, 1), (0, 1)]))):
        try:
            fn()
            case(name, 'accepted', 'refused')
        except PixelRefuse as e:
            print('refused by name:', e)
            case(name, 'refused', 'refused')
    ok = all(results)
    print('SELFTEST', 'PASS' if ok else 'FAIL', len(results), 'cases',
          'floor', CORR_FLOOR, 'margin', CORR_MARGIN)
    return ok


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='*')
    ap.add_argument('--quad')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    try:
        if a.selftest:
            sys.exit(0 if selftest() else 1)
        if len(a.paths) != 3 or not a.quad:
            ap.error('STILL EXPOSURE OLD_PACKED --quad x1,y1;x2,y2;x3,y3;x4,y4 required')
        quad = [tuple(map(float, p.split(','))) for p in a.quad.split(';')]
        sys.exit(0 if judge(a.paths[0], a.paths[1], a.paths[2], quad) else 1)
    except (PixelRefuse, ValueError) as e:
        print('PIXEL-CHECK REFUSE:', e)
        sys.exit(1)
