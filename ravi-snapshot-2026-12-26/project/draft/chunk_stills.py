#!/usr/bin/env python3
"""Pick one full-size still frame per draft chunk (U3-CHUNK-STILLS, H148).

Drafts render at 512x288, so line weight and 16 px labels cannot be judged
from them. Each chunk draft goes to Hadi with one still at 100% (1280x720,
kit final preset). This tool chooses the frame and prints the exact Blender
command; it never runs Blender itself (Ravi admits Blender sessions). The printed command
starts with draft/film_gate.py, which only logs the code-test state and admits (KIT-BUILD-NO-CI-GATE, Hadi 21:19).

Choice rule, from the unit's evaluated per-frame dump (depsgraph dump:
<prefix>.json + .pres.u8 + .mw.f32 + .col.f32 [+ .ch.f32]):
  a label/line (FONT or CURVE object) counts at frame f when it is
    - present (pres == 1),
    - at (near) full world scale (>= 75% of its largest present scale, so a
      3% grow dot or a shrink exit never counts),
    - not fading (object colour alpha >= 0.99 and, when the dump carries a
      sz_fade channel for it, sz_fade >= 0.99),
    - fully drawn for curves with bevel channels (bevel_end >= 0.99),
    - settled: its world matrix is unchanged from f-2 to f+2 (not flying,
      growing, bouncing or camera-tracking).
  The still frame maximises that count inside the chunk; ties prefer a
  still camera, then the middle of the longest run at the maximum (so the
  frame sits inside a settled stretch, not at its edge).

Set dressing (keyboard print, ivy) is constant across a chunk and does
not move the argmax: on Unit 2 GEN the story-only recount picks the
identical four frames (checked Dec 25, 2026).

Refuses by name: missing dump files, a dump that is not depsgraph-evaluated,
unit/chunk absent from CHUNKS.json, chunk range outside the dump, a chunk
whose best settled count is 0 (everything fading/moving: empty evidence is
never presented as a chosen still), a dump with no usable camera key or a
non-finite (NaN/inf) camera world matrix in any frame (camera stillness is
never claimed without usable camera evidence), and an already-existing still
file (never overwrite).
"""
import argparse
import json
import os
import shlex
import sys

import numpy as np

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER = os.path.expanduser('~/workspace/tools/blender-4.3.2/blender')
SETTLE = 2            # frames each side the world matrix must be unchanged
EPS = 1e-5            # world-matrix element tolerance for "unchanged"
FULL_SCALE = 0.75     # fraction of the object's largest present scale
ALPHA_MIN = 0.99


class Refuse(Exception):
    pass


def _live_chunks(path, unit, chunk_id):
    """Live per-unit table draft/u<unit>/chunks.json beside CHUNKS.json, or None.

    One table, one truth (DRAFT-CHUNKS-JSON-STALE): CHUNKS.json is the
    CHUNK-MAP-2 plan; once a unit has a live table (draft_core validates it,
    re-snapped boundaries), stills read that, never the plan's stale ranges
    (U3-C2 plan end 1300 vs live 1302). A live table that exists but is
    malformed refuses by name; it never falls back to the plan.
    """
    live = os.path.join(os.path.dirname(os.path.abspath(path)),
                        'u%d' % unit, 'chunks.json')
    if not os.path.isfile(live):
        return None
    try:
        with open(live) as fh:
            table = json.load(fh)
    except ValueError as e:
        raise Refuse('live chunk table %s unreadable: %s' % (live, e))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import draft_core
    n = table.get('frames') if isinstance(table, dict) else None
    bad = draft_core.validate_chunks(table, n, 'u%d' % unit)
    if bad:
        raise Refuse('live chunk table %s REFUSED: %s' % (live, '; '.join(bad)))
    chunks = [{'chunk': 'U%d-C%d' % (unit, i + 1),
               'frame_start': c['start'], 'frame_end': c['end']}
              for i, c in enumerate(table['chunks'])]
    if chunk_id is not None:
        for c in chunks:
            if c['chunk'] == chunk_id:
                return [c]
        raise Refuse('chunk %s not in %s for unit %d (have %s)'
                     % (chunk_id, live, unit,
                        ', '.join(c['chunk'] for c in chunks)))
    return chunks


def load_chunks(path, unit, chunk_id=None):
    if os.path.basename(path) == 'CHUNKS.json':
        live = _live_chunks(path, unit, chunk_id)
        if live is not None:
            return live
    if not os.path.isfile(path):
        raise Refuse('chunks file missing: %s' % path)
    with open(path) as fh:
        data = json.load(fh)
    units = data.get('units') if isinstance(data, dict) else None
    if not isinstance(units, list):
        raise Refuse('%s: no "units" list' % path)
    for u in units:
        if u.get('unit') == unit:
            chunks = u.get('chunks') or []
            if not chunks:
                raise Refuse('unit %d in %s has no chunks' % (unit, path))
            if chunk_id is not None:
                for c in chunks:
                    if c.get('chunk') == chunk_id:
                        return [c]
                raise Refuse('chunk %s not in %s for unit %d (have %s)'
                             % (chunk_id, path, unit,
                                ', '.join(str(c.get('chunk')) for c in chunks)))
            return chunks
    raise Refuse('unit %d not in %s (have %s)'
                 % (unit, path, ', '.join(str(u.get('unit')) for u in units)))


def load_dump(prefix):
    """Return (header, pres, mw, alpha, channels) memmaps/arrays for a dump prefix."""
    head_path = prefix + '.json'
    if not os.path.isfile(head_path):
        raise Refuse('dump header missing: %s' % head_path)
    with open(head_path) as fh:
        head = json.load(fh)
    if head.get('eval_mode') != 'depsgraph':
        raise Refuse('dump %s eval_mode %r, not depsgraph-evaluated'
                     % (head_path, head.get('eval_mode')))
    shapes = head.get('shapes') or {}
    out = {}
    for suffix, dtype in (('pres.u8', np.uint8), ('mw.f32', np.float32),
                          ('col.f32', np.float32), ('ch.f32', np.float32)):
        shape = shapes.get(suffix)
        path = '%s.%s' % (prefix, suffix)
        if shape is None:
            if suffix == 'ch.f32':
                out[suffix] = None
                continue
            raise Refuse('dump %s header has no shape for %s' % (head_path, suffix))
        if not os.path.isfile(path):
            raise Refuse('dump file missing: %s' % path)
        want = int(np.prod(shape)) * np.dtype(dtype).itemsize
        got = os.path.getsize(path)
        if got != want:
            raise Refuse('dump file %s is %d bytes, header shape %s needs %d'
                         % (path, got, shape, want))
        out[suffix] = np.memmap(path, dtype=dtype, mode='r').reshape(shape)
    return head, out


def _channel(head, ch, name):
    """Per-frame values of one dump channel, or None if the dump lacks it."""
    if ch is None:
        return None
    names = head.get('channels') or []
    if name not in names:
        return None
    return np.asarray(ch[:, names.index(name)], dtype=np.float64)


def settled_counts(head, dump):
    """Per-frame count of settled labels/lines, plus per-frame camera-still flag.

    Frames are 0-based rows; frame number = row + head['frames'][0].
    """
    keys, types = head['keys'], head['types']
    cols = [i for i, k in enumerate(keys) if types.get(k) in ('FONT', 'CURVE')]
    if not cols:
        raise Refuse('dump has no FONT/CURVE objects to judge labels/lines by')
    pres = np.asarray(dump['pres.u8'][:, cols]) == 1
    mw = np.asarray(dump['mw.f32'][:, cols, :], dtype=np.float64)
    alpha = np.asarray(dump['col.f32'][:, cols, 3], dtype=np.float64)
    n = mw.shape[0]

    # World scale = largest basis-column norm of the 3x4 row-major matrix.
    basis = mw.reshape(n, len(cols), 3, 4)[:, :, :, :3]
    scale = np.linalg.norm(basis, axis=2).max(axis=2)
    max_scale = np.where(pres, scale, 0.0).max(axis=0)
    full = (max_scale > 0) & (scale >= FULL_SCALE * max_scale)

    ok = pres & full & (alpha >= ALPHA_MIN)
    ch = dump['ch.f32']
    for j, i in enumerate(cols):
        name = keys[i]
        fade = _channel(head, ch, 'look|obj-prop|%s|["sz_fade"]|0' % name)
        if fade is not None:
            ok[:, j] &= fade >= ALPHA_MIN
        bevel = _channel(head, ch, '%s|bevel_end' % name)
        if bevel is not None:
            ok[:, j] &= bevel >= ALPHA_MIN

    # Settled: matrix unchanged SETTLE frames each side (edges use what exists
    # inside the dump; a frame at the very edge can still be settled).
    moved = np.zeros((n, len(cols)), dtype=bool)
    for d in range(1, SETTLE + 1):
        diff = np.abs(mw[d:] - mw[:-d]).max(axis=2) > EPS
        moved[d:] |= diff
        moved[:-d] |= diff
    counts = (ok & ~moved).sum(axis=1)

    cam_key = head.get('camera_key_exact') or head.get('camera_key')
    if cam_key not in keys:
        raise Refuse('dump has no camera key in its objects '
                     '(camera_key_exact=%r, camera_key=%r): camera unknown, '
                     'refusing to claim camera still'
                     % (head.get('camera_key_exact'), head.get('camera_key')))
    if types.get(cam_key) != 'CAMERA':
        raise Refuse('dump camera key %r is a %r object, not CAMERA: camera '
                     'unknown, refusing to claim camera still'
                     % (cam_key, types.get(cam_key)))
    cmw = np.asarray(dump['mw.f32'][:, keys.index(cam_key), :], dtype=np.float64)
    # Non-finite camera evidence: abs(NaN-NaN) > EPS is False, so a NaN/inf
    # matrix would read "still" on every frame. Refuse by name instead.
    finite = np.isfinite(cmw).all(axis=1)
    if not finite.all():
        bad = np.flatnonzero(~finite)
        first = int(head['frames'][0]) if head.get('frames') else 1
        raise Refuse('dump camera %r has a non-finite world matrix '
                     '(NaN/inf) at %d frame(s), first f%d: camera unknown, '
                     'refusing to claim camera still'
                     % (cam_key, len(bad), first + int(bad[0])))
    cam_still = np.ones(n, dtype=bool)
    for d in range(1, SETTLE + 1):
        diff = np.abs(cmw[d:] - cmw[:-d]).max(axis=1) > EPS
        cam_still[d:] &= ~diff
        cam_still[:-d] &= ~diff
    return counts, cam_still


def choose_frame(counts, cam_still, first_frame, start, end, chunk_id=None):
    """Best frame number in [start, end]; first_frame is frame number of row 0."""
    lo, hi = start - first_frame, end - first_frame
    if lo < 0 or hi >= len(counts) or lo > hi:
        raise Refuse('chunk %d-%d outside dump frames %d-%d'
                     % (start, end, first_frame, first_frame + len(counts) - 1))
    seg = counts[lo:hi + 1]
    best = int(seg.max())
    if best <= 0:
        raise Refuse('%s frames %d-%d: best settled count is %d (every '
                     'label/line fading or moving); refusing to choose a '
                     'still on empty evidence'
                     % (chunk_id or 'chunk', start, end, best))
    cand = [lo + i for i in range(len(seg)) if seg[i] == best]
    still = [r for r in cand if cam_still[r]]
    if still:
        cand = still
    # Middle of the longest consecutive run of candidates.
    runs, run = [], [cand[0]]
    for r in cand[1:]:
        if r == run[-1] + 1:
            run.append(r)
        else:
            runs.append(run)
            run = [r]
    runs.append(run)
    longest = max(runs, key=len)
    row = longest[len(longest) // 2]
    return first_frame + row, best, bool(cam_still[row])


def chunk_folder(unit, chunk_id):
    """U2-C1 -> draft/u2/c01 (the folder render_chunk.sh uses)."""
    tail = chunk_id.rsplit('-', 1)[-1].lower()          # c1
    if not (tail.startswith('c') and tail[1:].isdigit()):
        raise Refuse('chunk id %r does not end in -C<N>' % chunk_id)
    return os.path.join('draft', 'u%d' % unit, 'c%02d' % int(tail[1:]))


def render_command(unit, chunk_id, frame, blend):
    folder = chunk_folder(unit, chunk_id)
    still = os.path.join(folder, 'still_%04d.png' % frame)
    if os.path.exists(os.path.join(PROJECT, still)):
        raise Refuse('still already exists, not overwriting: %s' % still)
    expr = ("import bpy, sys; sys.path.insert(0, %r); import render_preset; "
            "rows = render_preset.apply(bpy.context.scene); "
            "bad = [r for r in rows if not r[1]]; "
            "assert not bad, bad" % os.path.join(PROJECT, 'kit'))
    argv = ['flock', '-n', os.path.join(PROJECT, 'render-slot/blender.lock'),
            BLENDER, '-b', blend, '-t', '2', '--python-exit-code', '2',
            '--python-expr', expr,
            '-o', os.path.join(PROJECT, folder, 'still_####'),
            '-F', 'PNG', '-f', str(frame)]
    # KIT-BUILD-NO-CI-GATE (Hadi's yes 21:19 Dec 25): the printed command still calls film_gate.py first, which now
    # only logs the code-test state and admits - Blender never waits on code tests; the refusal is at delivery.
    gate = ['python3', os.path.join(PROJECT, 'draft', 'film_gate.py'), 'still', 'u%d' % unit, chunk_id]
    return still, '%s && mkdir -p %s && %s' % (
        ' '.join(shlex.quote(a) for a in gate),
        shlex.quote(os.path.join(PROJECT, folder)),
        ' '.join(shlex.quote(a) for a in argv))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--unit', type=int, required=True)
    ap.add_argument('--dump', required=True, help='dump prefix, e.g. unit2-build/dump/gen')
    ap.add_argument('--blend', required=True, help='blend the still renders from')
    ap.add_argument('--chunks', default=os.path.join(PROJECT, 'draft/CHUNKS.json'))
    ap.add_argument('--chunk', help='one chunk id, e.g. U2-C1 (default: all)')
    args = ap.parse_args(argv)
    try:
        if not os.path.isfile(args.blend):
            raise Refuse('blend missing: %s' % args.blend)
        chunks = load_chunks(args.chunks, args.unit, args.chunk)
        head, dump = load_dump(args.dump)
        counts, cam_still = settled_counts(head, dump)
        first = int(head['frames'][0])
        for c in chunks:
            frame, n_settled, still_cam = choose_frame(
                counts, cam_still, first, c['frame_start'], c['frame_end'],
                chunk_id=c['chunk'])
            still, cmd = render_command(args.unit, c['chunk'], frame, args.blend)
            print('%s frames %d-%d: still f%d (%d settled labels/lines, camera %s)'
                  % (c['chunk'], c['frame_start'], c['frame_end'], frame,
                     n_settled, 'still' if still_cam else 'moving'))
            print('  %s' % still)
            print('  %s' % cmd)
    except Refuse as e:
        print('REFUSED: %s' % e, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
