"""LIB-DESKWORDS link smoke + proof (admitted session, after build_desk_words.py).
Links kit/assets/desk_words.blend into an empty factory scene (never appends), instances each
'Desk word | *' collection with a local empty placed at FIX1's evaluated root matrix, and compares the
EVALUATED instance matrices (depsgraph.object_instances) of every part with dump-fix1.json at frames
1, 300, 700, 1016, 1100, 1356. Also: geometry fingerprint per part == FIX1, glint attribute wiring present.
Prints DESK WORDS LINK PASS/FAIL; writes unit1-build/proof/desk-words-link.json."""
import bpy, json, os, sys, hashlib
from mathutils import Matrix

ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
LIB = os.path.join(ROOT, 'kit/assets/desk_words.blend')
D = json.load(open(os.path.join(ROOT, 'unit1-fix2/proof/dump-fix1.json')))
ROOTS = {'WORDS': 'B001 | Words', 'NUMBERS': 'B001 | Numbers', 'ENGLISH': 'B002 | English', '1, 2, 3': 'B003 | First numbers'}


def geo_fp(ob_eval):
    """Same fingerprint as unit1-fix2/set_dump.py geo_hash (copied: set_dump runs on import)."""
    try:
        me = ob_eval.to_mesh()
    except Exception:
        return None
    if me is None:
        return None
    h = hashlib.sha1()
    for v in me.vertices:
        h.update(('%.5f,%.5f,%.5f;' % tuple(v.co)).encode())
    for p in me.polygons:
        h.update((','.join(map(str, p.vertices)) + '|%d;' % p.material_index).encode())
    n = (len(me.vertices), len(me.polygons))
    ob_eval.to_mesh_clear()
    return [n[0], n[1], h.hexdigest()[:16]]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
names = ['Desk word | %s' % n for n in ROOTS]
with bpy.data.libraries.load(LIB, link=True) as (src, dst):
    missing = [n for n in names if n not in src.collections]
    dst.collections = [n for n in names if n in src.collections]
fails = []
if missing: fails.append(('missing collections', missing))
inst = {}
for c in dst.collections:
    assert c.library is not None, 'appended, not linked'
    e = bpy.data.objects.new('DW | ' + c.name.split(' | ')[1], None)
    e.instance_type = 'COLLECTION'; e.instance_collection = c
    scene.collection.objects.link(e); inst[c.name.split(' | ')[1]] = (e, c)
res = {}
for fr in D['frames']:
    pf = D['per_frame'][str(fr)]['objects']
    for name, (e, c) in inst.items():
        e.matrix_world = Matrix(pf[ROOTS[name]]['mw'])
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for oi in dg.object_instances:
        if not oi.is_instance:
            continue
        n = oi.object.name
        if n not in pf:
            continue
        want = pf[n]['mw']; got = [list(r) for r in oi.matrix_world]
        err = max(abs(a - b) for ra, rb in zip(got, want) for a, b in zip(ra, rb))
        res['%s f%d' % (n, fr)] = err
        if err > 2e-5:
            fails.append((n, fr, err))
# geometry fingerprint per part vs FIX1 (same helper as the FIX1 dump)
geo = {}
for c in dst.collections:
    for o in c.all_objects:
        oe = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        g = geo_fp(oe) if o.type in ('MESH', 'CURVE', 'FONT', 'SURFACE') else None
        want = D['per_frame']['1100']['objects'].get(o.name, {}).get('geo')
        geo[o.name] = [g, want]
        if g is not None and want is not None and list(g) != list(want):
            fails.append(('geo', o.name, g, want))
gm = bpy.data.materials.get('B007 | Numeral glint')
wired = bool(gm and any(n.type == 'ATTRIBUTE' and n.attribute_type == 'INSTANCER' and n.attribute_name == 'glint'
                        for n in gm.node_tree.nodes))
if not wired: fails.append(('glint attribute not wired',))
out = dict(checked=len(res), max_err=max(res.values()) if res else None, geo=geo, glint_wired=wired, fails=fails[:30])
json.dump(out, open(os.path.join(ROOT, 'unit1-build/proof/desk-words-link.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('checked', 'max_err', 'glint_wired')}), 'fails', len(fails))
print('DESK WORDS LINK', 'PASS' if not fails and res else 'FAIL')
sys.exit(0 if not fails and res else 1)
