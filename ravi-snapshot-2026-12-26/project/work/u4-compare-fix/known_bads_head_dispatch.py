#!/usr/bin/env python3
"""U4-COMPARE-FIX known-bads: every declared-head GEN-name shape is judged or
refused by name, never a crash, never silently skipped.

From PROJ: python3 work/u4-compare-fix/known_bads_head_dispatch.py
GEN = v3 dump slice f58-70 (Arrowhead, the B036 speed-axis head, is drawn);
fixture spec declares Arrowhead under arrow-world-size with a planted
built_names GEN name per case. Throwaway copies under kb/ only.
"""
import json, os, shutil, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(ROOT, 'unit4-build', 'dump', 'v3')
CMP = os.path.join(ROOT, 'unit4-build', 'compare_gen_u4.py')
KB = os.path.join(HERE, 'kb')
LO, HI = 58, 70


def load_ref():
    h = json.load(open(REF + '.json'))
    NF, NO, NC = h['n_frames'], len(h['keys']), len(h['channels'])
    d = {'mw': np.fromfile(REF + '.mw.f32', '<f4').reshape(NF, NO, 12),
         'col': np.fromfile(REF + '.col.f32', '<f4').reshape(NF, NO, 4),
         'pres': np.fromfile(REF + '.pres.u8', 'u1').reshape(NF, NO),
         'ch': np.fromfile(REF + '.ch.f32', '<f4').reshape(NF, NC)}
    return h, d


def write_case(tag, h, d, built, arrows, boats, rename=None):
    dst = os.path.join(KB, tag)
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(os.path.join(dst, 'spec'))
    decl = {'built_names': built, 'replaced_by': {}, 'differences': [
        {'id': 'arrow-world-size', 'objects': ['Arrowhead'], 'span': '1-1962'}]}
    files = {'intended-differences.json': decl,
             'leaders.json': {'items': [], 'more_items': []},
             'arrows.json': arrows,
             'boats_map.json': {'boats': boats},
             'sets.json': {'grid': {'instance': {'origin': [0.0, 0.0, 0.0]}}},
             'look.json': {'params': []}}
    for fn, v in files.items():
        json.dump(v, open(os.path.join(dst, 'spec', fn), 'w'))
    gh = dict(h); gh['frames'] = [LO, HI]; gh['n_frames'] = HI - LO + 1
    if rename:
        keys = [rename.get(k, k) for k in h['keys']]
        gh['keys'] = keys
        gh['types'] = {k: h['types'][o] for k, o in zip(keys, h['keys'])}
    json.dump(gh, open(os.path.join(dst, 'gen.json'), 'w'))
    sl = slice(LO - h['frames'][0], HI - h['frames'][0] + 1)
    for key, suf in (('mw', '.mw.f32'), ('col', '.col.f32'),
                     ('pres', '.pres.u8'), ('ch', '.ch.f32')):
        np.ascontiguousarray(d[key][sl]).tofile(os.path.join(dst, 'gen' + suf))
    return dst


def run(dst, tag):
    out = os.path.join(dst, 'proof.json')
    r = subprocess.run([sys.executable, CMP, dst, '--gen', 'gen', '--ref', REF,
                        '--out', out, '--spec', os.path.join(dst, 'spec')],
                       capture_output=True, text=True)
    assert 'Traceback' not in r.stderr, (tag, r.stderr[-500:])
    p = json.load(open(out))
    shutil.rmtree(dst, ignore_errors=True)
    return r.returncode, p


def expect(tag, rc, p, kind, name, detail_part):
    assert rc == 1 and p['verdict'] == 'FAIL', (tag, rc, p['fails'][:3])
    hit = [f for f in p['fails'] if f[2] == kind and f[1] == name
           and detail_part in str(f[3])]
    assert hit, (tag, 'expected', kind, name, detail_part, 'got', p['fails'][:5])
    print(tag, '-> FAIL by name:', hit[0], flush=True)


EMPTY_ARROWS = {'history_axis': [], 'history_axis_placement': {},
                'map_arrows': {'items': []}}
ROD_ARROWS = {'history_axis': [{'id': 'B023 EARLIER', 'shaft_d': 0.018,
                                'length': 0.852, 'surface_z': 0.083}],
              'history_axis_placement': {}, 'map_arrows': {'items': []}}
BOAT_ARROWS = {'history_axis': [], 'history_axis_placement': {},
               'map_arrows': {'items': [{'id': 'galleon', 'shaft_d': 0.018,
                                         'length': 1.355, 'surface_z': 0.083}]}}


def main():
    shutil.rmtree(KB, ignore_errors=True)
    h, d = load_ref()
    cases = [
        # (tag, built_names, arrows, boats, rename, kind, name, detail part)
        ('no-pipe-same-name', {}, EMPTY_ARROWS, [], None,
         'head-geometry-refused', 'Arrowhead', "GEN name 'Arrowhead'"),
        ('unknown-suffix', {'Arrowhead': 'Arrowhead | nosuch'}, EMPTY_ARROWS, [],
         {'Arrowhead': 'Arrowhead | nosuch'},
         'head-geometry-refused', 'Arrowhead', "suffix 'nosuch'"),
        ('empty-suffix', {'Arrowhead': 'Arrowhead | '}, EMPTY_ARROWS, [],
         {'Arrowhead': 'Arrowhead | '},
         'built-name-shape', 'Arrowhead', "'Arrowhead | '"),
        ('padded-suffix', {'Arrowhead': 'Arrowhead |  galleon'}, BOAT_ARROWS,
         [{'boat': 'galleon', 'angle_deg': 0.0}],
         {'Arrowhead': 'Arrowhead |  galleon'},
         'head-geometry-refused', 'Arrowhead', "suffix ' galleon'"),
        ('wrong-prefix', {'Arrowhead': 'History | Arrowhead'}, EMPTY_ARROWS, [],
         {'Arrowhead': 'History | Arrowhead'},
         'head-geometry-refused', 'Arrowhead', "GEN name 'History | Arrowhead'"),
        ('missing-head', {'Arrowhead': 'Arrowhead | galleon'}, BOAT_ARROWS,
         [{'boat': 'galleon', 'angle_deg': 0.0}],
         {'Arrowhead': 'ZZZ missing head plant'},
         'missing-in-gen', 'Arrowhead', 'Arrowhead | galleon'),
        ('missing-rod', {'Arrowhead': 'Arrowhead | B023 EARLIER'}, ROD_ARROWS, [],
         {'Arrowhead': 'Arrowhead | B023 EARLIER'},
         'head-geometry-refused', 'Arrowhead', "'Rod | B023 EARLIER' missing"),
        ('missing-boats-map', {'Arrowhead': 'Arrowhead | galleon'}, BOAT_ARROWS, [],
         {'Arrowhead': 'Arrowhead | galleon'},
         'head-geometry-refused', 'Arrowhead', "boat 'galleon' missing finite angle_deg"),
        ('missing-boat-shaft', {'Arrowhead': 'Arrowhead | galleon'}, BOAT_ARROWS,
         [{'boat': 'galleon', 'angle_deg': 0.0}],
         {'Arrowhead': 'Arrowhead | galleon', 'Shaft | galleon': 'ZZZ no shaft'},
         'head-geometry-refused', 'Arrowhead', "'Shaft | galleon' missing"),
        ('built-name-not-string', {'Arrowhead': 123}, EMPTY_ARROWS, [], None,
         'built-name-shape', 'Arrowhead', '123'),
    ]
    for tag, built, arrows, boats, rename, kind, name, part in cases:
        dst = write_case(tag, h, d, built, arrows, boats, rename)
        rc, p = run(dst, tag)
        expect(tag, rc, p, kind, name, part)
    # honest rod shape: rod present -> judged (geometry may fail on v3 data),
    # but never refused and never a crash
    dst = write_case('rod-shape-judged', h, d,
                     {'Arrowhead': 'Arrowhead | B023 EARLIER'}, ROD_ARROWS, [],
                     {'Arrowhead': 'Arrowhead | B023 EARLIER',
                      'Scale notch': 'Rod | B023 EARLIER'})
    rc, p = run(dst, 'rod-shape-judged')
    refused = [f for f in p['fails'] if f[2] == 'head-geometry-refused']
    assert not refused, refused
    assert p['judged']['head_geometry'] == HI - LO + 1, p['judged']
    print('rod-shape-judged -> judged head_geometry', p['judged']['head_geometry'],
          'frames, no refusal, verdict', p['verdict'], flush=True)
    print('SUMMARY', len(cases) + 1, 'probes all as expected')
    shutil.rmtree(KB, ignore_errors=True)


if __name__ == '__main__':
    main()
