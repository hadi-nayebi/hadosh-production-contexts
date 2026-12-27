"""KIT-SDNA-GEN-BLEND: the SDNA geometry reader parses GEN-saved blends and the
props library (DNA alignment relative to the DNA1 block), and truncated/corrupt
files are refused by name, never silently empty geometry.

Run from the project root: python3 unit3-build/test_blendread_sdna.py
Heavy-ish (parses three real blends): run under render-slot/cpulock.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(PROJ, 'unit2-build'))

import sdna_u3 as S  # noqa: E402
import screen_floors_geom as G  # noqa: E402
import gate_u3_gen as Gate  # noqa: E402
from blendread import Blend, BlendError  # noqa: E402

GEN = os.path.join(HERE, 'Picture-03-GEN-c01.blend')
PROPS = os.path.join(HERE, 'assets', 'u3_props.blend')
V6 = os.path.join(PROJ, 'unit3-ravi-v3', 'work', 'project', 'opening', 'Picture-03-Ravi-v6.blend')
RIMS = ['Rim | %s' % b for b in ('canoe', 'carrack', 'coracle', 'galleon', 'houseboat',
                                 'hovercraft', 'kayak', 'longship', 'runabout',
                                 'speedboat', 'trireme', 'yacht')]

fails = []


def ok(cond, label, detail=''):
    print(('PASS ' if cond else 'FAIL ') + label + ((' -- ' + str(detail)) if detail else ''))
    if not cond:
        fails.append(label)


def refused(label, fn, needle):
    try:
        fn()
    except (BlendError, S.ExtractError, G.GeomError, Gate.GateError) as e:
        ok(needle in str(e), label, e)
        return
    except Exception as e:  # bare assert/struct error is the old failure shape
        ok(False, label, 'wrong exception %s: %s' % (type(e).__name__, e))
        return
    ok(False, label, 'no refusal')


def main():
    # Both scratch dirs live on the shared 512 MB /tmp tmpfs (decompressed blends,
    # ~40 MB per known-bad copy): removed when main ends, errors included
    # (KIT-SDNA-GEN-BLEND-2; one leaked run took /tmp to 100%).
    with tempfile.TemporaryDirectory(prefix='sdna-test-') as scratch, \
            tempfile.TemporaryDirectory(prefix='sdna-bad-') as tmp:
        return _main(scratch, tmp)


def _main(scratch, tmp):
    counts = {}
    for label, path in (('GEN c01', GEN), ('u3_props', PROPS), ('v6', V6)):
        B = S.open_blend(path, scratch)
        objs = S.objects(S.Reader(B))
        counts[label] = len(objs)
        ok(len(objs) > 100, '%s parses, objects read' % label, len(objs))
        ok(len(B.structs) > 100 and 'Object' in B.sidx, '%s SDNA structs read' % label,
           len(B.structs))

    # The consumer that was blocked: G11 card bboxes from GEN + library blends.
    bb = Gate.bboxes_from_blends([GEN, PROPS], RIMS)
    ok(sorted(bb) == sorted(RIMS), 'G11 bboxes for all 12 Rim cards', sorted(bb))
    for n in RIMS:
        lo, hi = bb[n]
        ok(all(hi[k] > lo[k] for k in range(3)), '%s bbox has extent' % n, (lo, hi))

    # Cross-check against the accepted v6 SDNA extract (dump/sdna-v6.json):
    # the same card meshes must give byte-equal bboxes through the fixed reader.
    import json
    ref = json.load(open(os.path.join(HERE, 'dump', 'sdna-v6.json')))['meshes']
    for n in RIMS:
        ok(bb[n][0] == ref[n]['bbox_min'] and bb[n][1] == ref[n]['bbox_max'],
           '%s bbox equals accepted v6 extract' % n)

    # Screen-floors geometry from the library that used to refuse.
    geom = G.extract(PROPS, scratch, ['Rim | galleon'])
    ok(len(geom['Rim | galleon']['verts']) > 0, 'screen-floors geom from u3_props',
       len(geom['Rim | galleon']['verts']))

    # Known-bads on temp copies only: truncated, corrupt, garbage.
    raw = subprocess.check_output(['zstd', '-dc', PROPS])

    def put(name, data):
        p = os.path.join(tmp, name)
        with open(p, 'wb') as fh:
            fh.write(data)
        return p

    refused('truncated raw blend refused by name',
            lambda: Blend(put('trunc.blend', raw[:len(raw) // 2])), 'trunc.blend')
    refused('header-only blend refused by name',
            lambda: Blend(put('head.blend', raw[:12])), 'head.blend')
    refused('garbage file refused by name',
            lambda: Blend(put('junk.blend', b'not a blend at all, honestly')), 'junk.blend')
    bad = bytearray(raw)
    i = bad.index(b'SDNANAME')
    bad[i + 8:i + 12] = b'XXXX'          # corrupt the NAME tag inside DNA1
    refused('corrupt SDNA tag refused by name',
            lambda: Blend(put('corrupt.blend', bytes(bad))), 'malformed SDNA')
    bad2 = bytearray(raw)
    j = bad2.index(b'TYPE', i)
    bad2[j:j + 4] = b'TYPF'              # the tag absolute alignment used to miss
    refused('corrupt TYPE tag refused by name',
            lambda: Blend(put('corrupt2.blend', bytes(bad2))), 'TYPE')
    z = open(PROPS, 'rb').read()
    refused('truncated zstd blend refused by name',
            lambda: S.open_blend(put('truncz.blend', z[:len(z) // 3]), scratch),
            'truncz.blend')
    refused('missing object geometry refused by name',
            lambda: G.extract(PROPS, scratch, ['Rim | no-such-boat']), 'no-such-boat')
    refused('gate: no geometry anywhere refused by name',
            lambda: Gate.bboxes_from_blends([PROPS], ['Rim | no-such-boat']),
            'no geometry')

    print('objects:', counts)
    print('SELFTEST %s (%d failures)' % ('FAIL' if fails else 'PASS', len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
