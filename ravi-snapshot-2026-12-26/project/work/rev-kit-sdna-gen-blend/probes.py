"""REV-KIT-SDNA-GEN-BLEND reviewer probes (own, not builder evidence).
Read-only on live blends; all plants are copies in a temp dir.
Run from project root under render-slot/cpulock."""
import os, sys, json, struct, subprocess, tempfile, shutil, random
HERE = os.path.join(os.getcwd(), 'unit3-build')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.getcwd(), 'unit2-build'))
import sdna_u3 as S
import screen_floors_geom as G
import gate_u3_gen as Gate
from blendread import Blend, BlendError

GEN = 'unit3-build/Picture-03-GEN-c01.blend'
PROPS = 'unit3-build/assets/u3_props.blend'
V6 = 'unit3-ravi-v3/work/project/opening/Picture-03-Ravi-v6.blend'
U2 = 'unit2-build/Picture-02-GEN.blend'
RIMS = ['Rim | %s' % b for b in ('canoe', 'carrack', 'coracle', 'galleon', 'houseboat', 'hovercraft',
                                 'kayak', 'longship', 'runabout', 'speedboat', 'trireme', 'yacht')]
tmp = tempfile.mkdtemp(prefix='rev-sdna-')
res = []
def rec(ok, label, detail=''):
    res.append((ok, label, str(detail)[:300])); print(('ok   ' if ok else 'BAD  ') + label + ' -- ' + str(detail)[:300])

def raw(path):
    B = S.open_blend(path, tmp)
    return B

# 1. parse all four real blends; DNA offset mod 4
for lab, p in (('GEN c01', GEN), ('u3_props', PROPS), ('v6', V6), ('U2 GEN', U2)):
    try:
        B = raw(p)
        dna = [b for b in B.blocks if b['code'] == b'DNA1'][0]
        objs = S.objects(S.Reader(B))
        rec(len(objs) > 100, '%s parses' % lab, 'objects %d, DNA data offset mod 4 = %d, structs %d' % (len(objs), dna['data'] % 4, len(B.structs)))
    except Exception as e:
        rec(False, '%s parses' % lab, '%s: %s' % (type(e).__name__, e))

# 2. pre-fix reader on u3_props: reproduce the known-bad
sys.path.insert(0, os.path.join(os.getcwd(), 'work/kit-sdna-gen-blend'))
import importlib.util
import importlib.machinery
brb = importlib.machinery.SourceFileLoader('br_before', 'work/kit-sdna-gen-blend/blendread.py.before').load_module()
props_raw = os.path.join(tmp, os.path.basename(PROPS) + '.raw')
raw(PROPS)
try:
    brb.Blend(props_raw); rec(False, 'pre-fix reader refuses u3_props (known-bad reproduced)', 'parsed')
except AssertionError as e:
    rec(True, 'pre-fix reader refuses u3_props (known-bad reproduced)', 'AssertionError %r' % (e,))

# 2b. fixed vs pre-fix give identical SDNA on aligned blends (no change where DNA was aligned)
for lab, p in (('GEN c01', GEN), ('v6', V6), ('U2 GEN', U2)):
    raw(p); rp = os.path.join(tmp, os.path.basename(p) + '.raw')
    if not os.path.exists(rp): rp = p
    a, b = Blend(rp), brb.Blend(rp)
    same = a.structs == b.structs and a.types == b.types and a.names == b.names and a.tlen == b.tlen if hasattr(a, 'tlen') else (a.structs == b.structs and a.types == b.types and a.names == b.names)
    rec(same, '%s fixed reader SDNA identical to pre-fix' % lab, 'structs %d' % len(a.structs))

# 3. bboxes GEN+props vs accepted extract
ref = json.load(open('unit3-build/dump/sdna-v6.json'))['meshes']
bb = Gate.bboxes_from_blends([GEN, PROPS], RIMS)
eq = [n for n in RIMS if bb[n][0] == ref[n]['bbox_min'] and bb[n][1] == ref[n]['bbox_max']]
rec(len(eq) == 12, 'G11 Rim bboxes GEN+props == accepted sdna-v6.json', '%d/12 equal' % len(eq))
# and from u3_props alone and v6 alone
for lab, bl in (('props only', [PROPS]), ('v6 only', [V6])):
    try:
        b2 = Gate.bboxes_from_blends(bl, RIMS)
        e2 = sum(1 for n in RIMS if b2[n][0] == ref[n]['bbox_min'] and b2[n][1] == ref[n]['bbox_max'])
        rec(e2 == 12, 'bboxes %s == accepted' % lab, '%d/12' % e2)
    except Exception as e:
        rec(False, 'bboxes %s' % lab, '%s: %s' % (type(e).__name__, e))
# which blend supplied the cards for GEN+props?
gobjs = S.objects(S.Reader(raw(GEN)))
rec(True, 'Rim cards with mesh data in GEN c01', sum(1 for n in RIMS if n in gobjs and gobjs[n]['data_code'] in ('ME', 'CU')))

# 4. corrupt plants on the props raw (the one that was refused) and GEN raw
pb = open(props_raw, 'rb').read()
B = Blend(props_raw)
dna = [b for b in B.blocks if b['code'] == b'DNA1'][0]
ob = [b for b in B.blocks if b['code'][:2] == b'OB' and b['len'] > 64][3]
me = [b for b in B.blocks if b['code'][:2] == b'ME' and b['len'] > 64][0]
hs = 16 + B.ps
plants = {
    'empty file': b'',
    'header only': pb[:12],
    'truncated mid-block (half)': pb[:len(pb) // 2],
    'truncated inside DNA1': pb[:dna['data'] + dna['len'] // 2],
    'truncated before ENDB': pb[:-4],
    'garbage': bytes(random.Random(1).getrandbits(8) for _ in range(5000)),
    'garbage after BLENDER header': pb[:12] + bytes(random.Random(2).getrandbits(8) for _ in range(5000)),
    'DNA TYPE tag flipped': pb[:dna['data']] + pb[dna['data']:].replace(b'TYPE', b'TYPX', 1),
    'DNA STRC tag flipped': pb[:dna['data']] + pb[dna['data']:].replace(b'STRC', b'STRX', 1),
    'DNA1 code renamed': pb[:dna['data'] - hs] + b'DNA2' + pb[dna['data'] - hs + 4:],
    'block length huge': pb[:ob['data'] - hs + 4] + struct.pack('<i', 2**30) + pb[ob['data'] - hs + 8:],
    'block length negative': pb[:ob['data'] - hs + 4] + struct.pack('<i', -5) + pb[ob['data'] - hs + 8:],
    'ME block data zeroed': pb[:me['data']] + b'\0' * me['len'] + pb[me['data'] + me['len']:],
    'OB block data zeroed': pb[:ob['data']] + b'\0' * ob['len'] + pb[ob['data'] + ob['len']:],
}
named = (BlendError, S.ExtractError, G.GeomError, Gate.GateError)
for lab, data in plants.items():
    p = os.path.join(tmp, 'plant.blend'); open(p, 'wb').write(data)
    try:
        objs = S.objects(S.Reader(S.open_blend(p, tmp)))
        g = G.extract(p, tmp, [n for n in RIMS if n in objs and objs[n]['data_code'] == 'ME'][:12])
        empty = [n for n, v in g.items() if not v.get('verts')]
        rec(False if empty else None, 'plant %s' % lab, 'NO refusal: %d objects, %d geoms, empty %s' % (len(objs), len(g), empty))
    except named as e:
        rec(True, 'plant %s' % lab, '%s: %s' % (type(e).__name__, e))
    except Exception as e:
        rec(None, 'plant %s' % lab, 'UNNAMED %s: %s' % (type(e).__name__, e))

# truncated zstd
zb = open(GEN, 'rb').read()
p = os.path.join(tmp, 'trunc.blend'); open(p, 'wb').write(zb[:len(zb) // 2])
try:
    S.open_blend(p, tmp); rec(False, 'truncated zstd', 'no refusal')
except named as e:
    rec(True, 'truncated zstd', '%s: %s' % (type(e).__name__, e))
except Exception as e:
    rec(False, 'truncated zstd', 'UNNAMED %s: %s' % (type(e).__name__, e))

# 5. gate run(): card range on v6 dump with a corrupt blend -> GateError cannot-judge, never PASS
for lab, data in (('truncated', pb[:len(pb) // 2]), ('DNA TYPE flipped', plants['DNA TYPE tag flipped']),
                  ('OB zeroed', plants['OB block data zeroed']), ('ME zeroed', plants['ME block data zeroed'])):
    p = os.path.join(tmp, 'gplant-%s.blend' % lab.replace(' ', '_')); open(p, 'wb').write(data)
    try:
        rows = Gate.run(os.path.join(HERE, 'dump'), 'v6', (2189, 2948), [p])
        rows = rows[0] if isinstance(rows, tuple) else rows
        g11 = [r for r in rows if r[0] == 'G11']
        rec(not (g11 and g11[0][1]), 'gate run corrupt blend (%s)' % lab, 'G11 row %s' % (g11[0][:3] if g11 else None))
    except Gate.GateError as e:
        rec(True, 'gate run corrupt blend (%s)' % lab, 'GateError: %s' % str(e)[:200])
    except Exception as e:
        rec(None, 'gate run corrupt blend (%s)' % lab, 'UNCAUGHT %s: %s' % (type(e).__name__, e))
# CLI rc for a corrupt blend
p = os.path.join(tmp, 'gplant-OB_zeroed.blend')
r = subprocess.run([sys.executable, 'unit3-build/gate_u3_gen.py', '--range', '2189-2948', '--dump-dir', 'unit3-build/dump', '--label', 'v6', '--blend', p], capture_output=True, text=True)
rec(r.returncode != 0, 'gate CLI rc on OB-zeroed blend', 'rc %d: %s' % (r.returncode, (r.stdout + r.stderr).strip()[-300:]))

shutil.rmtree(tmp, ignore_errors=True)
print('SUMMARY', sum(1 for r in res if r[0] is True), 'ok,', sum(1 for r in res if r[0] is False), 'bad,', sum(1 for r in res if r[0] is None), 'unnamed/uncaught')
