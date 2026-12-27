import os, sys
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT, 'unit2-build/scratch/u2-compare-2'))
sys.path.insert(0, os.path.expanduser(
    '~/workspace/goals/section-zero-blender-film/hidden_files/ops'))
import work as C
from known_bad_shapes import probe, assert_all_fail

keys = ['Camera | Wide', 'Kept | box', 'Ink | label', 'Window wash',
        'Rail | curve', 'Geo | mesh']
types = {'Camera | Wide': 'CAMERA', 'Kept | box': 'MESH',
         'Ink | label': 'FONT', 'Window wash': 'LIGHT',
         'Rail | curve': 'CURVE', 'Geo | mesh': 'MESH'}
chans = list(C.CAMERA_INTRINSICS) + [
    'Ink | label|body_hash', 'Window wash|energy', 'Window wash|color0',
    'Window wash|color1', 'Window wash|color2', 'Rail | curve|bevel_start',
    'Rail | curve|bevel_end'] + ['Geo | mesh|geo|' + s
                                 for s in C.GEO_SUFFIXES]
base = dict(
    header=dict(eval_mode='depsgraph', not_evaluated=[], late_keys={},
                unreadable={}, sha256_before='0' * 64,
                sha256_after='0' * 64, keys=keys, types=types,
                channels=chans),
    n_key_cols=len(keys), n_ch_cols=len(chans))

def check(x):
    if not isinstance(x, dict):
        return False
    h = x.get('header')
    if not isinstance(h, dict):
        return False
    if C.provenance_problems(h, 'GEN'):
        return False
    if C.key_identity_problems(h, 'GEN', x.get('n_key_cols')):
        return False
    chans = h.get('channels')
    if not isinstance(chans, list) or len(chans) != x.get('n_ch_cols'):
        return False
    if len(set(chans)) != len(chans):
        return False
    keyset = set(h.get('keys') or [])
    for n in chans:
        if not isinstance(n, str):
            return False
        kind, _ = C.channel_identity(n, keyset, h.get('types') or {},
                                     set())
        if kind is None:
            return False
    if C.channel_group_problems(chans, 'GEN'):
        return False
    return True

print('base passes:', check(base))
rep = assert_all_fail(
    check, base,
    allow_not_applicable=(
        'duplicate_keep_last',   # no name-keyed entry list in identity
                                 # input; duplicate key/channel shapes
                                 # are selftest identity known-bads
        'one_side_only',         # helpers judge one dump; both sides
                                 # looped in compare, per-side selftest
        'boundary_and_span',     # no span in identity input; pacing/
                                 # fade span boundaries in selftest
        'timestamp_value',       # no timestamps in dump identity
        'matrix_improper',       # no matrices in identity input;
                                 # matrix judging in object loop
        'extent_vs_origin'),     # no extents in identity input
    allow_surviving={
        ('set_equality_both_ways', '<root> extra entry invented'):
            'equivalent: scenario wrapper field, not read by helpers',
        ('set_equality_both_ways', 'header extra entry invented'):
            'equivalent: dumper header carries label/shapes/res/'
            'camera_key beyond the identity fields judged here'})
for shape, r in sorted(rep.items()):
    print(shape, 'mutants', r['mutants'], 'survived', r['passed_wrong'],
          'crashed', r['crashed'], 'not_applicable', r['not_applicable'])
print('CATALOGUE assert_all_fail PASS')
