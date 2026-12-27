#!/usr/bin/env python3
"""Plain-Python tests for chunk_stills.py (U3-CHUNK-STILLS).

Synthetic dumps prove the choice rule (settled beats mid-flight/fade/grow/
partial-bevel; chunk bounds respected; refusals named); the real Unit 2 GEN
dump proves it on live data for all 4 chunks. No Blender.
"""
import json
import os
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chunk_stills as CS

FAIL = []


def check(name, cond, detail=''):
    print('%s %s %s' % ('PASS' if cond else 'FAIL', name, detail))
    if not cond:
        FAIL.append(name)


def write_dump(folder, n=60):
    """60 frames: label A settled 10-50; label B flies 20-30 then settled;
    label C grows (scale 0.03) 40-60; curve D bevel_end 0.5 until 45;
    label E sz_fade 0.5 until 48. Busiest settled frame should be in 49-50
    (A,B,D,E = 4; C never full scale). Camera moves 1-30, still after."""
    keys = ['Cam', 'A', 'B', 'C', 'D', 'E']
    types = {'Cam': 'CAMERA', 'A': 'FONT', 'B': 'FONT', 'C': 'FONT',
             'D': 'CURVE', 'E': 'FONT'}
    pres = np.zeros((n, len(keys)), dtype=np.uint8)
    mw = np.zeros((n, len(keys), 12), dtype=np.float32)
    col = np.ones((n, len(keys), 4), dtype=np.float32)

    def place(f, j, x=0.0, s=1.0):
        m = np.eye(3, dtype=np.float32) * s
        mw[f, j] = [m[0, 0], m[0, 1], m[0, 2], x,
                    m[1, 0], m[1, 1], m[1, 2], 0,
                    m[2, 0], m[2, 1], m[2, 2], 0]
        pres[f, j] = 1

    for f in range(n):
        place(f, 0, x=min(f, 30) * 0.1)                    # camera
        if 9 <= f < 50:
            place(f, 1, x=1.0)                             # A settled
        if 19 <= f < 60:
            place(f, 2, x=2.0 + max(0, 30 - f) * 0.1)      # B flies till f30
        if 39 <= f < 60:
            place(f, 3, x=3.0, s=0.03 if f < 55 else 1.0)  # C dot, full at 56+
        if 9 <= f < 60:
            place(f, 4, x=4.0)                             # D curve
            place(f, 5, x=5.0)                             # E fading
    channels = ['D|bevel_end', 'look|obj-prop|E|["sz_fade"]|0']
    ch = np.ones((n, 2), dtype=np.float32)
    ch[:45, 0] = 0.5
    ch[:48, 1] = 0.5
    head = {'eval_mode': 'depsgraph', 'frames': [1, n], 'keys': keys,
            'types': types, 'channels': channels, 'camera_key': 'Cam',
            'shapes': {'pres.u8': list(pres.shape), 'mw.f32': list(mw.shape),
                       'col.f32': list(col.shape), 'ch.f32': list(ch.shape)}}
    prefix = os.path.join(folder, 'syn')
    json.dump(head, open(prefix + '.json', 'w'))
    pres.tofile(prefix + '.pres.u8')
    mw.tofile(prefix + '.mw.f32')
    col.tofile(prefix + '.col.f32')
    ch.tofile(prefix + '.ch.f32')
    return prefix


def refuses(name, fn, needle):
    try:
        fn()
    except CS.Refuse as e:
        check(name, needle in str(e), str(e))
        return
    check(name, False, 'no refusal')


def main():
    with tempfile.TemporaryDirectory() as td:
        prefix = write_dump(td)
        head, dump = CS.load_dump(prefix)
        counts, cam_still = CS.settled_counts(head, dump)
        frame, n_settled, still_cam = CS.choose_frame(counts, cam_still, 1, 1, 60)
        # A+B+D+E=4 at f49-50; B+C+D+E=4 at f58-60 (C full+settled only
        # after f57, A gone) -- longest run wins, middle f59.
        check('synthetic busiest settled =4, longest run middle f59',
              n_settled == 4 and frame == 59, 'f%d n=%d' % (frame, n_settled))
        check('f45: D partial bevel + E fading excluded (A+B=2)',
              int(counts[44]) == 2, 'n=%d' % counts[44])
        check('f25: B mid-flight excluded (A only... D/E also out =1)',
              int(counts[24]) == 1, 'n=%d' % counts[24])
        check('synthetic camera still at chosen frame', still_cam)
        f2, n2, _ = CS.choose_frame(counts, cam_still, 1, 1, 30)
        check('chunk bound respected (only A settled in 1-30, B flying)',
              f2 <= 30 and n2 == 1, 'f%d n=%d' % (f2, n2))
        refuses('chunk outside dump refused by name',
                lambda: CS.choose_frame(counts, cam_still, 1, 50, 99), 'outside dump')
        # Empty evidence: best settled count 0 refuses by chunk name, never
        # a silent middle frame (REV-U3-CHUNK-STILLS hole).
        refuses('all-zero counts refused by chunk name',
                lambda: CS.choose_frame(np.zeros(60, dtype=int),
                                        np.ones(60, dtype=bool), 1, 1, 60,
                                        chunk_id='U9-C1'),
                'U9-C1 frames 1-60: best settled count is 0')
        # Camera unknown: no usable camera key refuses by name, never
        # "camera still" for every frame (same review hole).
        for label, mutate in (
                ('no camera keys', lambda h: (h.pop('camera_key', None),
                                              h.pop('camera_key_exact', None))),
                ('camera_key names missing object',
                 lambda h: h.update(camera_key='Nope')),
                ('camera_key_exact names missing object',
                 lambda h: h.update(camera_key_exact='Nope')),
                ('camera_key names a FONT object',
                 lambda h: h.update(camera_key='A'))):
            bad_head = dict(head)
            mutate(bad_head)
            refuses('camera unknown refused by name (%s)' % label,
                    lambda bh=bad_head: CS.settled_counts(bh, dump),
                    'camera unknown')
        # Non-finite camera evidence: NaN/inf matrix must refuse by name,
        # never read "camera still" (REV-U3-CHUNK-STILLS-2 hole).
        for label, rows, value, needle in (
                ('NaN camera every frame', slice(None), np.nan,
                 "camera 'Cam' has a non-finite world matrix (NaN/inf) "
                 'at 60 frame(s), first f1'),
                ('inf camera one frame', slice(29, 30), np.inf,
                 'at 1 frame(s), first f30'),
                ('-inf camera one element', slice(41, 42), -np.inf,
                 'at 1 frame(s), first f42')):
            bad_dump = dict(dump)
            bad_mw = np.array(dump['mw.f32'])
            if label == '-inf camera one element':
                bad_mw[rows, 0, 3] = value
            else:
                bad_mw[rows, 0, :] = value
            bad_dump['mw.f32'] = bad_mw
            refuses('non-finite camera refused by name (%s)' % label,
                    lambda bd=bad_dump: CS.settled_counts(head, bd), needle)
        refuses('missing dump refused by name',
                lambda: CS.load_dump(os.path.join(td, 'nope')), 'nope.json')
        os.remove(prefix + '.mw.f32')
        refuses('missing dump file refused by name',
                lambda: CS.load_dump(prefix), 'syn.mw.f32')

        chunks_path = os.path.join(td, 'CHUNKS.json')
        json.dump({'units': [{'unit': 2, 'chunks': [
            {'chunk': 'U2-C1', 'frame_start': 1, 'frame_end': 60}]}]},
            open(chunks_path, 'w'))
        check('chunk loads', len(CS.load_chunks(chunks_path, 2)) == 1)
        refuses('missing unit refused by name',
                lambda: CS.load_chunks(chunks_path, 3), 'unit 3')
        refuses('missing chunk refused by name',
                lambda: CS.load_chunks(chunks_path, 2, 'U2-C9'), 'U2-C9')

        # Live table wins over stale plan (DRAFT-CHUNKS-JSON-STALE known-bad:
        # plan U3-C2 end 1300, live draft/u3/chunks.json end 1302).
        json.dump({'units': [{'unit': 3, 'chunks': [
            {'chunk': 'U3-C1', 'frame_start': 1, 'frame_end': 842},
            {'chunk': 'U3-C2', 'frame_start': 843, 'frame_end': 1300}]}]},
            open(chunks_path, 'w'))
        os.makedirs(os.path.join(td, 'u3'))
        live_path = os.path.join(td, 'u3', 'chunks.json')
        json.dump({'unit': 'u3', 'frames': 1302, 'chunks': [
            {'id': 'c01', 'start': 1, 'end': 842},
            {'id': 'c02', 'start': 843, 'end': 1302}]}, open(live_path, 'w'))
        got = CS.load_chunks(chunks_path, 3, 'U3-C2')[0]
        check('live table range wins over stale plan (1302 not 1300)',
              got['frame_start'] == 843 and got['frame_end'] == 1302, str(got))
        refuses('chunk absent from live table refused by name',
                lambda: CS.load_chunks(chunks_path, 3, 'U3-C9'), 'U3-C9')
        json.dump({'unit': 'u3', 'frames': 1302, 'chunks': [
            {'id': 'c01', 'start': 1, 'end': 842},
            {'id': 'c02', 'start': 900, 'end': 1302}]}, open(live_path, 'w'))
        refuses('malformed live table refused, no plan fallback',
                lambda: CS.load_chunks(chunks_path, 3), 'live chunk table')
        open(live_path, 'w').write('not json')
        refuses('unreadable live table refused by name',
                lambda: CS.load_chunks(chunks_path, 3), 'unreadable')
        os.remove(live_path)
        got = CS.load_chunks(chunks_path, 3, 'U3-C2')[0]
        check('no live table: plan ranges used (units 4-6 pre-GEN)',
              got['frame_end'] == 1300, str(got))

    # Integrated all-fading chunk: every label alpha 0 in a real dump shape,
    # so settled_counts is all zero and choose_frame must refuse by name.
    with tempfile.TemporaryDirectory() as td:
        prefix = write_dump(td)
        col = np.fromfile(prefix + '.col.f32', dtype=np.float32).reshape(60, 6, 4)
        col[:, 1:, 3] = 0.0
        col.tofile(prefix + '.col.f32')
        head, dump = CS.load_dump(prefix)
        counts, cam_still = CS.settled_counts(head, dump)
        check('all-fading dump settled counts all zero',
              int(counts.max()) == 0, 'max=%d' % counts.max())
        refuses('all-fading chunk refused by chunk name',
                lambda: CS.choose_frame(counts, cam_still, 1, 1, 60,
                                        chunk_id='U9-C2'),
                'U9-C2 frames 1-60: best settled count is 0')

    still, cmd = CS.render_command(3, 'U3-C2', 1234, 'unit3-build/x.blend')
    check('still path draft/u3/c02/still_1234.png',
          still == 'draft/u3/c02/still_1234.png', still)
    check('command: flock + final preset + -f frame + PNG',
          'flock -n' in cmd and 'render_preset.apply' in cmd
          and '-f 1234' in cmd and '-F PNG' in cmd and 'still_####' in cmd, cmd)
    check('command: film gate first (SYS-DRAFT-FILM-GATE), stops before mkdir/Blender on refusal',
          cmd.startswith('python3 ') and cmd.split(' && ')[0].endswith('draft/film_gate.py still u3 U3-C2')
          and cmd.index('film_gate.py') < cmd.index('flock -n'), cmd[:160])

    # Real Unit 2 GEN dump, all 4 chunks.
    proj = CS.PROJECT
    chunks = CS.load_chunks(os.path.join(proj, 'draft/CHUNKS.json'), 2)
    head, dump = CS.load_dump(os.path.join(proj, 'unit2-build/dump/gen'))
    counts, cam_still = CS.settled_counts(head, dump)
    first = int(head['frames'][0])
    expect = {'U2-C1': 402, 'U2-C2': 1015, 'U2-C3': 1852, 'U2-C4': 2227}
    for c in chunks:
        frame, n_settled, still_cam = CS.choose_frame(
            counts, cam_still, first, c['frame_start'], c['frame_end'])
        again, _, _ = CS.choose_frame(counts, cam_still, first,
                                      c['frame_start'], c['frame_end'])
        check('U2 %s still inside chunk, settled labels, deterministic' % c['chunk'],
              c['frame_start'] <= frame <= c['frame_end'] and n_settled > 0
              and frame == again and frame == expect[c['chunk']],
              'f%d n=%d cam_still=%s' % (frame, n_settled, still_cam))
        # Independent recount at the chosen frame: present FONT/CURVE with
        # matrix identical 2 frames each side must be >= the reported count
        # (reported also excludes fading/growing/partial, so <= this).
        keys, types = head['keys'], head['types']
        cols = [i for i, k in enumerate(keys) if types.get(k) in ('FONT', 'CURVE')]
        r = frame - first
        pres = np.asarray(dump['pres.u8'][:, cols]) == 1
        mw = np.asarray(dump['mw.f32'][:, cols, :], dtype=np.float64)
        still = pres[r] & (np.abs(mw[r] - mw[r - 2]).max(axis=1) <= CS.EPS) \
            & (np.abs(mw[r] - mw[r + 2]).max(axis=1) <= CS.EPS)
        check('U2 %s independent still-count >= reported' % c['chunk'],
              int(still.sum()) >= n_settled,
              'indep=%d reported=%d' % (int(still.sum()), n_settled))

    print('ALL PASS' if not FAIL else 'FAILURES: %s' % FAIL)
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main())
