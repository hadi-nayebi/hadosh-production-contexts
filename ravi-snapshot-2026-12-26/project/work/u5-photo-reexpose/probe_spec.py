"""Plain-Python probes on unit5-build/spec/photo.json (U5-PHOTO-REEXPOSE)."""
import json, sys, copy, hashlib
sys.path.insert(0, 'kit'); import photo_apply as pa
s = json.load(open('unit5-build/spec/photo.json'))
def strip(p): return {k: v for k, v in p.items() if k not in ('name', 'gen_frames')}
ok = 0
for p in s['prints']:
    q = strip(p); pa.validate_spec(q)
    for t, f in q['images'].items():
        m = json.load(open(q['exposure_dir'] + '/' + q['manifest']))
        assert hashlib.sha256(open(q['exposure_dir'] + '/' + f, 'rb').read()).hexdigest() == m['images'][t]['sha256'], f
        assert 'v2' not in f and 'v5' not in f, 'v7 capture still referenced: ' + f
    ok += 1
print('prints valid', ok, 'of', len(s['prints']))
m4 = json.load(open('work/u5-photo-reexpose/manifest-B040.json'))
print('B040 capture', m4['capture_frame'], 'sign', m4['sign_proof']['sign_vertices_unoccluded'], 'corners', m4['sign_proof']['bbox_corners_in_frame'])
for shape, mut in (('missing material', lambda q: q.pop('material')), ('absolute exposure_dir', lambda q: q.__setitem__('exposure_dir', '/tmp/x')),
                   ('unknown key', lambda q: q.__setitem__('bogus', 1))):
    q = strip(copy.deepcopy(s['prints'][1])); mut(q)
    try: pa.validate_spec(q); print('NOT REFUSED', shape)
    except pa.PhotoApplyError as e: print('refused', shape, '->', str(e)[:120])
