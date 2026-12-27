"""U4-HOUSEBOAT-GLOW-NAN fill+proof on a COPY. Live spec untouched.
Root cause: spec/arrows.json houseboat shaft/head = 'Map | houseboat | line' (plain),
but v3 Shaft|houseboat + Arrowhead (parent Head|houseboat) use
'Map | houseboat | line | glow C6' (unit4-build/dump/dump-v3.json objects).
chunk_scope.unused_materials therefore drops the glow material's 6 look params
(+2 anim static) from every chunk-scoped spec; L5 keys 547/553; the material is
never linked into the GEN blend, so gen_proof_dump look_reader finds no material
(mats empty -> fn None -> NaN) for all 6 channels, all frames. Cutter (glow in
arrows.json) is kept and pulses. Fix: houseboat shaft+head -> glow C6, as v3.
Run from PROJ: python3 work/u4-houseboat-glow-nan/fill_proof.py
"""
import hashlib, json, os, shutil, sys
PROJ = '/home/hatch/workspace/projects/section-zero-blender'
W = os.path.join(PROJ, 'work/u4-houseboat-glow-nan')
LIVE = os.path.join(PROJ, 'unit4-build/spec')
GLOW = 'Map | houseboat | line | glow C6'
PLAIN = 'Map | houseboat | line'
sys.path.insert(0, os.path.join(PROJ, 'kit'))
import chunk_scope

def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
live_before = {f: sha(os.path.join(LIVE, f)) for f in ('arrows.json', 'look.json')}

def make_copy(name, shaft, head):
    dst = os.path.join(W, name)
    if os.path.exists(dst): shutil.rmtree(dst)
    shutil.copytree(LIVE, dst, ignore=shutil.ignore_patterns('__pycache__', '*.lock'))
    p = os.path.join(dst, 'arrows.json'); a = json.load(open(p))
    hits = [it for it in a['map_arrows']['items'] if it.get('id') == 'houseboat']
    assert len(hits) == 1, hits
    hits[0]['material'] = {'shaft': shaft, 'head': head}
    json.dump(a, open(p, 'w'), indent=1)
    return dst

def check_spec(spec_dir):
    """The fill check: both houseboat arrow materials are the glow material (v3 users)."""
    a = json.load(open(os.path.join(spec_dir, 'arrows.json')))
    it = [x for x in a['map_arrows']['items'] if x.get('id') == 'houseboat'][0]
    bad = [k for k in ('shaft', 'head') if it['material'].get(k) != GLOW]
    return bad

def scoped(spec_dir, out_name):
    out = os.path.join(W, out_name)
    if os.path.exists(out): shutil.rmtree(out)
    dump = os.path.join(PROJ, 'unit4-build/dump')  # copy lives in work/, default_dump would look beside it
    scoped_dir, rep = chunk_scope.scope_spec(spec_dir, 681, 1298, dump, out_dir=out)
    look = json.load(open(os.path.join(scoped_dir, 'look.json')))
    glow = [p['prop'] for p in look['params'] if p['owner'] == GLOW]
    return rep, len(look['params']), glow

# --- fill on copy
copy = make_copy('spec-copy', GLOW, GLOW)
assert check_spec(copy) == []
# diff vs live: exactly houseboat material shaft+head
la = json.load(open(os.path.join(LIVE, 'arrows.json'))); ca = json.load(open(os.path.join(copy, 'arrows.json')))
diffs = []
for li, ci in zip(la['map_arrows']['items'], ca['map_arrows']['items']):
    if li != ci: diffs.append((li['id'], li.get('material'), ci.get('material')))
print('copy_diff_items', diffs)
assert diffs == [('houseboat', {'shaft': PLAIN, 'head': PLAIN}, {'shaft': GLOW, 'head': GLOW})]
rep, nlook, glow = scoped(copy, 'scoped-c02')
print('filled_unbuilt_materials', rep['unbuilt_materials'])
print('filled_scoped_look_params', nlook, 'houseboat_glow_params', len(glow))
assert GLOW not in rep['unbuilt_materials'] and nlook == 553 and len(glow) == 6

# --- known-bad 1: unfilled (live shape) reproduces the bug
bad1 = make_copy('spec-bad-unfilled', PLAIN, PLAIN)
assert check_spec(bad1) == ['shaft', 'head'], check_spec(bad1)
rep1, n1, g1 = scoped(bad1, 'scoped-bad-unfilled')
print('known_bad_unfilled_unbuilt', rep1['unbuilt_materials'], 'scoped_look', n1, 'glow', len(g1))
assert GLOW in rep1['unbuilt_materials'] and n1 == 547 and len(g1) == 0
print('known_bad_unfilled CAUGHT')

# --- known-bad 2: shaft only (head plain) -- scope would keep material, check must still refuse
bad2 = make_copy('spec-bad-shaft-only', GLOW, PLAIN)
assert check_spec(bad2) == ['head'], check_spec(bad2)
print('known_bad_shaft_only CAUGHT (head)')

# --- known-bad 3: head only
bad3 = make_copy('spec-bad-head-only', PLAIN, GLOW)
assert check_spec(bad3) == ['shaft'], check_spec(bad3)
print('known_bad_head_only CAUGHT (shaft)')

live_after = {f: sha(os.path.join(LIVE, f)) for f in ('arrows.json', 'look.json')}
print('live_unchanged', live_before == live_after, live_after)
assert live_before == live_after
print('FILL_PROOF PASS')
