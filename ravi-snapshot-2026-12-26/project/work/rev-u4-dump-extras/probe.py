"""REV-U4-DUMP-EXTRAS own plants/checks. Copies only; live files untouched.
Run from PROJ: python3 work/rev-u4-dump-extras/probe.py"""
import copy, hashlib, json, math, os, subprocess, sys
PROJ = os.path.expanduser('~/workspace/projects/section-zero-blender')
D = os.path.join(PROJ, 'unit4-build/dump')
W = os.path.join(PROJ, 'work/rev-u4-dump-extras')
fails = []
def check(tag, ok, detail=''):
    print('%s %s %s' % ('PASS' if ok else 'FAIL', tag, detail))
    if not ok: fails.append(tag)

def strict_load(p):
    def bad(x): raise ValueError('non-finite token ' + x)
    return json.load(open(p), parse_constant=bad)

outs = {}
for name in ('sdna-v3', 'geom-v3', 'extras-v3', 'deps-v3', 'extras2-agree'):
    try:
        outs[name] = strict_load(os.path.join(D, name + '.json')); check('no-nan-token-' + name, True)
    except Exception as e:
        check('no-nan-token-' + name, False, repr(e))

ref = os.path.join(PROJ, 'unit4-ravi-v2/work/project/opening/Picture-04-Ravi-v3.blend')
h = hashlib.sha256(open(ref, 'rb').read()).hexdigest()
check('reference-sha', h == 'e6ecc3aafe98557c0d0aa69472a14cc98b487729cd687cd3354fb0f38dc24901', h[:16])

ex = outs['extras-v3']
def walk(v):
    if isinstance(v, float): return math.isfinite(v)
    if isinstance(v, dict): return all(walk(x) for x in v.values())
    if isinstance(v, list): return all(walk(x) for x in v)
    return True
check('extras-all-finite', walk(ex))
check('extras-counts', len(ex['arrows']) == 19 and len(ex['tethers']) == 5
      and ex['frame_start'] == 1 and ex['frame_end'] == 1962 and ex['fps'] == 30
      and ex['missing'] == ['Tether.A', 'Tether.B'])
frames = []
for grp in ('arrows', 'tethers'):
    for name, rec in ex[grp].items():
        for k in ('scale_keys', 'delta_scale_keys'):
            frames += [int(f) for f in rec.get(k, {})]
        for r in rec.get('world_scale_runs', []):
            frames += [r['f0'], r['f1']]
check('extras-key-frames-in-range', frames and min(frames) >= 1 and max(frames) <= 1962,
      'n=%d %d-%d' % (len(frames), min(frames), max(frames)))

# 10 unreadable channels: objects B001 | LLM#2, B007 | Google#2, Echo | *#2 (body_hash/bevel)
unreadable = ['B001 | LLM#2', 'B007 | Google#2', 'Echo | opening#2', 'Echo | fork#2',
              'Echo | fork.001#2', 'Echo | junction#2']
names = set(ex['arrows']) | set(ex['tethers'])
check('unreadable-not-in-extras', not (names & set(unreadable)), str(names & set(unreadable)))
blob = json.dumps(ex)
check('unreadable-channels-absent', 'body_hash' not in blob and 'bevel_start' not in blob
      and 'bevel_end' not in blob)

# tray surface: only tray MESH in accepted inventory
dv = json.load(open(os.path.join(D, 'dump-v3.json')))
objs = dv['objects']
items = objs.items() if isinstance(objs, dict) else [(o.get('name'), o) for o in objs]
trays = [(n, o.get('type')) for n, o in items if n and 'Tray' in n]
check('tray-unique-mesh', [t for t in trays if t[1] == 'MESH'] ==
      [('B008 | Tray \u2022 fluted stoneware', 'MESH')], str(trays))
surf = outs['sdna-v3']['surfaces']['B008 | Tray \u2022 fluted stoneware']
check('surface-shape', len(surf['verts']) == 560 and len(surf['tris']) == 1116
      and all(0 <= i < 560 for t in surf['tris'] for i in t))

# fresh disagreement plants through compare_extras2 on copies
sdna, geom = outs['sdna-v3'], outs['geom-v3']
def run(sd, ge, tag, dump=None):
    sp, gp, op = (os.path.join(W, 'plant-%s-%s.json' % (tag, k)) for k in ('sdna', 'geom', 'out'))
    json.dump(sd, open(sp, 'w')); json.dump(ge, open(gp, 'w'))
    if os.path.exists(op): os.remove(op)
    r = subprocess.run([sys.executable, 'unit3-build/compare_extras2.py', sp, gp,
                        dump or os.path.join(D, 'dump-v3.json'), op],
                       cwd=PROJ, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip(), os.path.exists(op)

def plant(tag, sd, ge, want, dump=None):
    rc, out, exists = run(sd, ge, tag, dump)
    check(tag, rc == 1 and want in out and not exists, 'rc=%d %s' % (rc, out[:140]))

bad = copy.deepcopy(geom); del bad['objects']['Direction | head']
plant('geom-missing-object', sdna, bad, 'Direction | head')
bad = copy.deepcopy(sdna); bad['surfaces']['B008 | Tray \u2022 fluted stoneware']['tris'][0][0] += 1
plant('sdna-surface-tri', bad, geom, 'surfaces')
bad = copy.deepcopy(sdna); bad['scene']['fps'] = 24
plant('sdna-scene-fps', bad, geom, 'fps')
# ARCHIVE finding (REV-U4-DUMP-EXTRAS): compare_extras2 schema-allows geom mesh
# 'totvert'/'mesh' but never compares them to SDNA; a +7 plant AGREEs. Live census:
# all 1022 meshes agree on totvert and mesh name; no consumer reads mesh totvert
# (grep unit*/kit/draft: only FCurve totvert in blendread). Recorded in archive.
bad = copy.deepcopy(geom)
k = next(iter(bad['meshes'])); bad['meshes'][k]['totvert'] += 7
rc, out, exists = run(sdna, bad, 'geom-mesh-totvert')
check('geom-mesh-totvert-archive-hole', rc == 0, 'rc=%d (known hole, archive)' % rc)
s_m, g_m = sdna['meshes'], geom['meshes']
check('live-totvert-mesh-agree', all(s_m[n]['totvert'] == g_m[n]['totvert']
      and s_m[n]['mesh'] == g_m[n]['mesh'] for n in s_m), '1022 meshes')
# dump_build disagreement: copy of dump-v3 with one object removed
db = copy.deepcopy(dv)
if isinstance(db['objects'], dict): db['objects'].pop(next(iter(db['objects'])))
else: db['objects'] = db['objects'][1:]
dp = os.path.join(W, 'plant-dump-minus-one.json'); json.dump(db, open(dp, 'w'))
plant('dumpbuild-minus-one', sdna, geom, 'FAIL', dump=dp)
# malformed shapes fail by name, no crash
plant('sdna-objects-list', dict(sdna, objects=[]), geom, 'FAIL')
plant('geom-null', sdna, None, 'FAIL')

print('PROBE', 'ALL PASS' if not fails else 'FAILURES %r' % fails)
sys.exit(1 if fails else 0)
