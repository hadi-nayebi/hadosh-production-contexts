"""Derive the print quad (TL,TR,BR,BL still pixels) from the evaluated dump
(U4-PHOTO-C2-REDO, REV-U4-PHOTO-C2 must-fix 2: quad derivation/orientation
scripted, never invented by the builder).

Inputs, all bound: the evaluated dump of the blend the still was rendered
from (basis numbering; a retimed still uses the basis dump at the mapped
basis frame -- retiming only renumbers, proven by hash_check.py), and the
surface record extract_old_packed.py wrote from the pristine pre-apply
blend (surface local bbox + UV orientation proof + blend sha256, which must
equal the dump header sha256_before). Camera matrix/lens/sensor/shift and
the surface world matrix come from the dump at the still frame; projection
is unit3-build/check_photo_reexpose.py project() (the reviewed one).

Orientation: image TL = local (-x,+y), TR = (+x,+y), BR = (+x,-y),
BL = (-x,-y) of the surface bbox. Proven two ways: extract_old_packed.py
asserts the mesh UVs put (0,1) at (-x,+y) etc. in the actual blend, and
pixel_check.py --selftest calibrates it on the real Unit 3 applied print
(corr 0.865 this orientation, at most 0.602 flipped).

Refuses by name: frame outside dump, surface missing/not drawn at the
frame, record/dump blend sha mismatch, missing/degenerate/non-flat bbox,
nonzero camera shift (project() does not model it; live census shift
0.0 at U3 f3010 and U4 f750), corner behind camera, quad outside the
still frame (the current GEN C2 dump does exactly this -- print off-frame
-- and must stop the pixel step, not be worked around), degenerate area.

Usage (from PROJ):
  python3 work/u4-photo-c2/quad_from_dump.py \
      --dump-prefix unit4-build/dump-gen-whole/gen \
      --surface-record work/u4-photo-reexpose/old-packed.json \
      --frame 750 --still work/u4-photo-reexpose/still-0750.png
Prints one line: quad x1,y1;x2,y2;x3,y3;x4,y4  (feed to pixel_check.py)
Exit 0 derived, 1 refused by name.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'unit3-build'))
import check_photo_reexpose as cpr  # noqa: E402


class QuadRefuse(Exception):
    pass


def calibration_record(geom_path, dump_prefix, surface='Photo | Full frame'):
    """Surface record from a geom dump + dump header, for calibration on
    already-built units (Unit 3) where no extraction record exists. The
    whole-unit build uses extract_old_packed.py's record instead."""
    geom = json.load(open(geom_path))['meshes'].get(surface)
    if not geom or not geom.get('evaluated'):
        raise QuadRefuse('no evaluated bbox for %r in %s' % (surface, geom_path))
    header = json.load(open(dump_prefix + '.json'))
    return {'blend_sha256': header.get('sha256_before'),
            'surface': {'name': surface,
                        'bbox_min': geom['evaluated']['bbox_min'],
                        'bbox_max': geom['evaluated']['bbox_max']}}


def _finite3(v, what):
    if (not isinstance(v, (list, tuple)) or len(v) != 3
            or any(not isinstance(x, (int, float)) or isinstance(x, bool)
                   or not math.isfinite(x) for x in v)):
        raise QuadRefuse('%s must be 3 finite numbers, got %r' % (what, v))
    return [float(x) for x in v]


def derive_quad(dump_prefix, record, frame, still_size):
    if not isinstance(record, dict):
        raise QuadRefuse('surface record must be a JSON object, got %r'
                         % type(record).__name__)
    surf = record.get('surface')
    if not isinstance(surf, dict) or not surf.get('name'):
        raise QuadRefuse('surface record names no surface: %r' % (surf,))
    name = surf['name']
    lo = _finite3(surf.get('bbox_min'), 'surface bbox_min')
    hi = _finite3(surf.get('bbox_max'), 'surface bbox_max')
    if hi[0] - lo[0] <= 0 or hi[1] - lo[1] <= 0:
        raise QuadRefuse('surface %r bbox degenerate: min %r max %r' % (name, lo, hi))
    if abs(hi[2] - lo[2]) > 0.05 * min(hi[0] - lo[0], hi[1] - lo[1]):
        raise QuadRefuse('surface %r bbox not a flat XY plate: min %r max %r'
                         % (name, lo, hi))
    if not isinstance(frame, int) or isinstance(frame, bool):
        raise QuadRefuse('frame must be an int, got %r' % (frame,))
    w, h = still_size
    if not (isinstance(w, int) and isinstance(h, int) and w > 0 and h > 0):
        raise QuadRefuse('still size must be positive ints, got %r' % (still_size,))

    header, mw, pres, idx = cpr.load_dump(dump_prefix)
    if record.get('blend_sha256') != header.get('sha256_before'):
        raise QuadRefuse('surface record blend_sha256 %r != dump sha256_before %r '
                         '(record and dump are of different blends)'
                         % (str(record.get('blend_sha256'))[:12],
                            str(header.get('sha256_before'))[:12]))
    f0, f1 = header['frames']
    if not (f0 <= frame <= f1):
        raise QuadRefuse('frame %d outside dump range %d-%d' % (frame, f0, f1))
    if name not in idx:
        raise QuadRefuse('surface %r not in dump %s' % (name, dump_prefix))
    res = header.get('res')
    if not (isinstance(res, list) and len(res) == 2 and res[0] > 0 and res[1] > 0):
        raise QuadRefuse('dump header res unusable: %r' % (res,))
    if abs(w / h - res[0] / res[1]) > 0.01:
        raise QuadRefuse('still aspect %dx%d != dump res %r' % (w, h, res))

    i = idx[name]
    M = np.vstack([np.asarray(mw[frame - f0, i], float), [0, 0, 0, 1]])
    scale = float(np.linalg.norm(M[:3, :3], axis=0).max())
    if pres[frame - f0, i] != 1 or scale <= 1e-3:
        raise QuadRefuse('surface %r not drawn at f%d (presence %r, scale %.4f)'
                         % (name, frame, int(pres[frame - f0, i]), scale))
    ch = np.memmap(dump_prefix + '.ch.f32', dtype='<f4', mode='r').reshape(
        header['n_frames'], len(header['channels']))

    def channel(cname):
        if cname not in header['channels']:
            raise QuadRefuse('dump has no channel %r' % cname)
        return float(ch[frame - f0, header['channels'].index(cname)])

    shift = (channel('camera|shift_x'), channel('camera|shift_y'))
    if shift != (0.0, 0.0):
        raise QuadRefuse('camera shift %r nonzero at f%d: projection does not '
                         'model shift, quad unproven' % (shift, frame))
    cam = np.vstack([np.asarray(mw[frame - f0, idx[header['camera_key_exact']]],
                                 float), [0, 0, 0, 1]])
    z = 0.5 * (lo[2] + hi[2])
    corners = [(lo[0], hi[1], z), (hi[0], hi[1], z),
               (hi[0], lo[1], z), (lo[0], lo[1], z)]  # TL, TR, BR, BL
    quad = []
    for label, c in zip(('TL', 'TR', 'BR', 'BL'), corners):
        world = (M @ np.append(c, 1.0))[:3]
        p = cpr.project(cam, channel('camera|lens'),
                        channel('camera|sensor_width'), world)
        if p is None:
            raise QuadRefuse('print corner %s behind camera at f%d' % (label, frame))
        quad.append((p[0] * w / res[0], p[1] * h / res[1]))
    outside = [(label, round(x, 1), round(y, 1))
               for label, (x, y) in zip(('TL', 'TR', 'BR', 'BL'), quad)
               if not (0 <= x <= w and 0 <= y <= h)]
    if outside:
        raise QuadRefuse('print quad outside still frame %dx%d at f%d: %r '
                         '(print not in frame; pixel proof cannot run)'
                         % (w, h, frame, outside))
    area = 0.5 * abs(sum(quad[k][0] * quad[(k + 1) % 4][1]
                         - quad[(k + 1) % 4][0] * quad[k][1] for k in range(4)))
    if area < 100.0:
        raise QuadRefuse('print quad area %.1f px2 at f%d is degenerate' % (area, frame))
    return quad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dump-prefix', required=True)
    ap.add_argument('--surface-record', required=True)
    ap.add_argument('--frame', required=True, type=int)
    ap.add_argument('--still', required=True)
    a = ap.parse_args()
    try:
        if not os.path.isfile(a.still):
            raise QuadRefuse('still missing: %s' % a.still)
        with Image.open(a.still) as im:
            size = im.size
        try:
            record = json.load(open(a.surface_record))
        except (OSError, ValueError) as e:
            raise QuadRefuse('surface record unreadable: %s (%s)'
                             % (a.surface_record, e))
        quad = derive_quad(a.dump_prefix, record, a.frame, size)
    except QuadRefuse as e:
        print('QUAD REFUSE:', e)
        return 1
    print('quad ' + ';'.join('%.2f,%.2f' % p for p in quad))
    print('corners TL,TR,BR,BL still %dx%d frame %d surface %r'
          % (size[0], size[1], a.frame, record['surface']['name']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
