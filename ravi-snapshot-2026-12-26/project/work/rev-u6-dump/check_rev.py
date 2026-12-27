"""REV-U6-DUMP independent checks. Run from PROJ under cpulock:
render-slot/cpulock --job REV-U6-DUMP -- nice -n 15 python3 work/rev-u6-dump/check_rev.py"""
import hashlib, json, os
import numpy as np
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def load(p): return json.load(open(os.path.join(R, p)))
def sha(p):
    h = hashlib.sha256()
    with open(os.path.join(R, p), 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
fails = []
def chk(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail)
    if not cond: fails.append(name)

inv = load('work/u6-gen-inputs/inventory.json')
sk = load('work/u6-gen-inputs/scene-keys.json')
keepdoc = load('unit6-build/ref/build-objects.json')
head = load('unit6-build/dump/v5g.json')
invdump = load('unit6-build/dump/dump-v5g.json')
keep = keepdoc['keep']; items = inv['items']; cam = inv['camera']['name']

# census identity from scene-keys (independent of inventory drawn claim)
objs = sk['objects']; names = [o['name'] for o in objs]
grid = [o for o in objs if 'Origin grid' in o['colls']]
nongrid = [o for o in objs if 'Origin grid' not in o['colls']]
chk('census-sum', len(objs) == 11267 == len(grid) + len(nongrid),
    f"total={len(objs)} grid={len(grid)} nongrid={len(nongrid)} 501+10766={501+10766}")
chk('keep-identity', set(keep) == {o['name'] for o in nongrid} and len(keep) == 501
    and len(set(keep)) == 501, f"keep={len(keep)} symdiff={len(set(keep)^{o['name'] for o in nongrid})}")
chk('items-identity', {i['name'] for i in items} == set(keep) - {cam} and len(items) == 500)
chk('no-multi-coll', all(len(o['colls']) == 1 for o in objs),
    f"multi={sum(len(o['colls'])!=1 for o in objs)}")
chk('grid-only-grid-coll', all(o['colls'] == ['Origin grid'] for o in grid))
chk('source-sha', sha('unit6-ravi-v2/v5-prep/Direction-06-Ravi-v5g-baked.blend')
    == '9a607a80c86ff9dd0c1cb03eacb0d2cb534e106aba83726fd71e528aef53a382')
chk('extract-sha', sha('unit6-build/ref/u6-v5g-build-ref.blend')
    == head['sha256_before'] == head['sha256_after']
    == 'ba0ea40b57107945fb393d0e44c7dd88a253a76d6b8dc5490d1daff7dd7d0652')

# dump header / inventory dump identity
chk('header', head['frames'] == [1, 2346] and head['n_frames'] == 2346
    and len(head['keys']) == 617 and len(head['channels']) == 374
    and head['not_evaluated'] == [] and head['unreadable'] == {} and head['late_keys'] == {}
    and head['look_mode'] == 'auto' and head['eval_mode'] == 'depsgraph'
    and head['camera_key'] == cam, f"keys={len(head['keys'])} ch={len(head['channels'])}")
chk('invdump-identity', {o['name'] for o in invdump['objects']} == set(keep)
    and len(invdump['objects']) == 501 and len(invdump['collections']) == 10
    and all(not c['hide_render'] for c in invdump['collections']))
sc = invdump['scene']
chk('extract-look', (sc['view_transform'], sc['look'], sc['exposure'], sc['gamma'])
    == ('Standard', 'None', 0.0, 1.0), str({k: sc[k] for k in ('view_transform','look','exposure','gamma')}))

keys = head['keys']; kidx = {k: i for i, k in enumerate(keys)}
chk('keys-unique', len(kidx) == len(keys))
missing = [n for n in keep if n not in kidx]
extra = [k for k in keys if k not in set(keep)]
print('INFO keys missing-keep', len(missing), missing[:10])
print('INFO keys extra', len(extra), extra[:10])
# extra keys: instance members of a keep object?
owners = {}
for k in extra:
    cand = [n for n in keep if k.startswith(n + ' | ') or k.startswith(n + '/')]
    owners[k] = cand
print('INFO extra-key owner candidates', {k: v for k, v in list(owners.items())[:10]})
chk('every-keep-keyed-or-instanced', not missing or all(
    any(k.startswith(n + ' | ') for k in keys) for n in missing))

# presence vs inventory drawn spans
pres = np.memmap(os.path.join(R, 'unit6-build/dump/v5g.pres.u8'), dtype=np.uint8,
                 mode='r').reshape(2346, 617)
chk('pres-values', set(np.unique(pres).tolist()) <= {0, 1, 255},
    str(np.unique(pres, return_counts=True)))
bad_in, absent_key, drawn_frames = [], [], 0
for i in items:
    cols = [kidx[i['name']]] if i['name'] in kidx else \
           [kidx[k] for k in keys if k.startswith(i['name'] + ' | ')]
    if not cols:
        absent_key.append(i['name']); continue
    mask = np.zeros(2346, bool)
    for a, b in i['drawn']:
        assert 1 <= a <= b <= 2346, (i['name'], a, b)
        mask[a-1:b] = True
    drawn_frames += int(mask.sum())
    present = (pres[:, cols] == 1).any(axis=1)
    nbad = int((mask & ~present).sum())
    if nbad: bad_in.append((i['name'], nbad))
chk('drawn-implies-present', not bad_in and not absent_key,
    f"items={len(items)} drawn_item_frames={drawn_frames} bad={bad_in[:10]} absent={absent_key[:10]}")
# camera present all frames?
if cam in kidx:
    chk('camera-present', bool((pres[:, kidx[cam]] == 1).all()),
        f"present={int((pres[:,kidx[cam]]==1).sum())}/2346")

# finite evaluated data (full scan)
for fn, shape in (('v5g.mw.f32', (2346, 617, 12)), ('v5g.col.f32', (2346, 617, 4)),
                  ('v5g.ch.f32', (2346, 374))):
    a = np.memmap(os.path.join(R, 'unit6-build/dump', fn), dtype=np.float32,
                  mode='r').reshape(shape)
    chk('finite-' + fn, bool(np.isfinite(a).all()))
# channels owners are keep objects (or look)
ch_owners = {c.rsplit('|', 1)[0] for c in head['channels']}
print('INFO channel owners', len(ch_owners), 'outside keep',
      sorted(ch_owners - set(keep))[:10])
print('REVCHECK', 'FAIL ' + ','.join(fails) if fails else 'ALL PASS')
raise SystemExit(1 if fails else 0)
