"""U1-GEN-EVALDUMP: every-frame EVALUATED render-state dump (read-only, never saves, no render).

Run (inside the admitted session only; see run_u1_gen_proof.sh):
  blender -b FILE.blend --factory-startup -t 1 --python-exit-code 1 -P unit1-build/gen_proof_dump.py -- OUTDIR LABEL [F0-F1]

Method (cited): Blender 4.3 Python API, bpy.types.Depsgraph "Evaluated ID example": Scene.frame_set(f), then
context.evaluated_depsgraph_get(); obj.evaluated_get(depsgraph) carries animation, drivers, constraints and modifiers;
Depsgraph.object_instances yields every instance (linked collection instances included) with its world matrix.
Same reader contract as kit/eval_state.EvalReader (is_evaluated -> else listed in not_evaluated).

Why a render-state view, not a per-object view: FIX1 holds 748 local objects; GEN links the set/desk words/sign/tray
as collection instances and the dictionary as overrides. What must be equal is what the renderer gets: for every
rendered thing (scene object or instance member), keyed by its source object name, its world matrix, render presence,
object colour, plus curve bevel factors, shape-key values, mesh summaries for meshes that can deform, camera, light,
and the animated look values (FIX1: material input default_value; GEN: rest + view-layer prop read by the Attribute
node, desk-word glint = rest + instancer prop). Same schema for both files, so compare_gen_fix1.py is plain Python.

Output (streamed per frame, constant memory):
  OUTDIR/LABEL.json      header: source, sha256, eval_mode='depsgraph', not_evaluated, keys, shapes, channel names,
                         files_sha256 {LABEL.<ext>: SHA-256} of the four data files (written LAST, atomically; the old
                         header is removed before data is rewritten - KIT-BUILD-NO-CI-GATE-4)
  OUTDIR/LABEL.mw.f32    [F, N, 12]  world matrix rows 0-2
  OUTDIR/LABEL.col.f32   [F, N, 4]   object colour
  OUTDIR/LABEL.pres.u8   [F, N]      render presence (hide_render chain + render-hidden collections), 255 = key absent
  OUTDIR/LABEL.ch.f32    [F, M]      scalar channels (bevel, shape keys, camera, light, look); NaN = unreadable
"""
import bpy, sys, os, json, hashlib, time
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
# INV-U2-DUMP (Dec 25 2026): optional '--look auto' = discover look channels from the file's own animated node trees
# (any unit, no spec needed). Default (no flag) is the Unit 1 spec reader, unchanged.
LOOK_MODE = 'spec'
if '--look' in argv:
    i = argv.index('--look'); LOOK_MODE = argv[i + 1]; del argv[i:i + 2]
# U2-COMPARE (Dec 25 2026): '--look spec:PATH' = spec reader on another unit's look.json
# (GEN look values are view-layer props; --look auto cannot see them). Default unchanged.
assert LOOK_MODE in ('spec', 'auto') or LOOK_MODE.startswith('spec:'), LOOK_MODE
OUTDIR, LABEL = argv[0], argv[1]
sc = bpy.context.scene
F0, F1 = (int(x) for x in argv[2].split('-')) if len(argv) > 2 else (sc.frame_start, sc.frame_end)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root from this file (SYS-CI-SNAPSHOT-2: frozen in CI)
sys.path.insert(0, os.path.join(ROOT, 'kit'))
os.makedirs(OUTDIR, exist_ok=True)
t0 = time.time()


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


SRC = bpy.data.filepath
SHA_BEFORE = sha(SRC)
if LOOK_MODE.startswith('spec'):
    _lp = LOOK_MODE[5:] if LOOK_MODE.startswith('spec:') else \
        os.path.join('unit1-build', 'spec', 'look.json')
    LOOK = json.load(open(os.path.join(ROOT, _lp)))['params']
    DW = json.load(open(os.path.join(ROOT, 'unit1-build', 'spec', 'desk_words.json')))['glint'] \
        if LOOK_MODE == 'spec' else None
not_evaluated, late_keys, unreadable = set(), {}, {}


def srcname(ob):
    """Source name of an object: the override's reference name, else its own name (library objects keep theirs)."""
    ol = getattr(ob, 'override_library', None)
    if ol is not None and ol.reference is not None:
        return ol.reference.name
    return ob.name


# render-hidden collections (static or keyed: re-read each frame) ---------------------------------------
def hidden_colls_scene():
    out = set()
    def walk(lc, hid):
        h = hid or lc.exclude or lc.collection.hide_render
        if h:
            out.add(lc.collection.name_full)
        for c in lc.children:
            walk(c, h)
    walk(bpy.context.view_layer.layer_collection, False)
    return out


def hidden_members(coll, hid=False, acc=None):
    """Objects of an instanced collection that sit under a render-hidden child collection."""
    acc = set() if acc is None else acc
    h = hid or coll.hide_render
    if h:
        acc.update(o.name_full for o in coll.objects)
    for c in coll.children:
        hidden_members(c, h, acc)
    return acc


# look channels -----------------------------------------------------------------------------------------
def look_reader():
    """Return [(name, fn(dg) -> float)] for every look param; same names in both files."""
    out = []
    vl = bpy.context.view_layer
    for ch in LOOK:
        name = ch['prop'] if ch['prop'].startswith('look|') else 'look|' + ch['prop']
        mats = [m for m in bpy.data.materials if m.name == ch['owner']]
        if DW and ch.get('replaced_by') == 'LIB-DESKWORDS':
            inst = [o for o in bpy.data.objects if o.name == DW['instancer'] and o.library is None]
            if inst:   # GEN: glint = rest + instancer prop read by Attribute(Instancer)
                out.append((name, lambda dg, ob=inst[0]: float(ob.evaluated_get(dg)[DW['prop']]) + DW['rest']))
                continue
        if not mats:
            out.append((name, None)); continue
        m = mats[0]
        node, inp, idx = ch['prop'].rsplit('|', 3)[1:]
        sock = m.node_tree.nodes[node].inputs[int(inp)]
        if not sock.is_linked:   # FIX1: animated default_value on the material's node tree
            path = 'nodes["%s"].inputs[%d].default_value' % (node, int(inp))
            def fn(dg, m=m, path=path):
                nt = m.evaluated_get(dg).node_tree if hasattr(m, 'evaluated_get') else m.node_tree
                return float(nt.path_resolve(path))
            out.append((name, fn)); continue
        # GEN: Attribute(View Layer) [+ Math ADD rest]  (build_unit.exposed_param contract);
        # colour inputs: Combine Color, one Attribute+ADD per component (U2-COMPARE)
        n = sock.links[0].from_node
        if n.bl_idname == 'ShaderNodeCombineColor':
            n = n.inputs[int(idx)].links[0].from_node
        if n.bl_idname == 'ShaderNodeAttribute':
            prop, rest = n.attribute_name, 0.0
        else:
            a = [i for i in n.inputs[:2] if i.is_linked][0].links[0].from_node
            prop, rest = a.attribute_name, [i for i in n.inputs[:2] if not i.is_linked][0].default_value
        assert prop == ch['prop'], ('exposed look prop differs from spec', ch['prop'], prop)
        def fn(dg, prop=prop, rest=rest):
            v = None
            for owner in (getattr(dg, 'view_layer_eval', None), vl):
                if owner is not None and prop in owner.keys():
                    v = owner[prop]; break
            if v is None:   # Attribute(View Layer) falls back to Scene then World (manual)
                for owner in (sc, sc.world):
                    if owner is not None and prop in owner.keys():
                        v = owner[prop]; break
            return float(rest) + (0.0 if v is None else float(v))
        out.append((name, fn))
    # U2-COMPARE: sz_fade channels in spec mode too (same reader as --look auto)
    for ob in getattr(sc, 'objects', ()):
        ad = ob.animation_data
        if ad is None:
            continue
        fcs = list(ad.drivers) + (list(ad.action.fcurves) if ad.action else [])
        if any(fc.data_path == '["sz_fade"]' for fc in fcs):
            out.append(('look|obj-prop|%s|["sz_fade"]|0' % ob.name,
                        lambda dg, ob=ob: float(ob.evaluated_get(dg).get('sz_fade', 0.0))))
    return out


def look_reader_auto():
    """'--look auto': one channel per animated (keyed or driven) node-tree property of every material, node group and
    world, plus every keyed/driven custom property on the scene, view layer and world (what Attribute nodes read).
    Names: look|<owner kind>|<owner name>|<data_path>|<index>. Read from the evaluated ID (Depsgraph evaluated ID
    example); a value that cannot be read is NaN and listed in 'unreadable'."""
    out = []
    owners = [('mat', m, m.node_tree) for m in bpy.data.materials if m.node_tree is not None]
    owners += [('ng', g, g) for g in bpy.data.node_groups]
    owners += [('world', w, w.node_tree) for w in bpy.data.worlds if w.node_tree is not None]
    for kind, idb, nt in owners:
        ad = nt.animation_data
        if ad is None:
            continue
        fcs = list(ad.drivers) + (list(ad.action.fcurves) if ad.action else [])
        for path, ix in sorted({(fc.data_path, fc.array_index) for fc in fcs}):
            def fn(dg, idb=idb, kind=kind, path=path, ix=ix):
                e = idb.evaluated_get(dg)
                t = e if kind == 'ng' else e.node_tree
                v = t.path_resolve(path)
                try:
                    return float(v[ix])
                except TypeError:
                    return float(v)
            out.append(('look|%s|%s|%s|%d' % (kind, idb.name, path, ix), fn))
    for ob in getattr(sc, 'objects', ()):   # U2-FADES-EXPORT (additive, auto mode only): kit/fades control/member sz_fade, evaluated
        ad = ob.animation_data
        if ad is None:
            continue
        fcs = list(ad.drivers) + (list(ad.action.fcurves) if ad.action else [])
        if any(fc.data_path == '["sz_fade"]' for fc in fcs):
            out.append(('look|obj-prop|%s|["sz_fade"]|0' % ob.name,
                        lambda dg, ob=ob: float(ob.evaluated_get(dg).get('sz_fade', 0.0))))
    for kind, idb in (('scene', sc), ('world', sc.world)):
        if idb is None or idb.animation_data is None:
            continue
        ad = idb.animation_data
        fcs = list(ad.drivers) + (list(ad.action.fcurves) if ad.action else [])
        for path, ix in sorted({(fc.data_path, fc.array_index) for fc in fcs}):
            if path.startswith('['):
                out.append(('look|%s-prop|%s|%s|%d' % (kind, idb.name, path, ix),
                            lambda dg, idb=idb, path=path: float(idb.evaluated_get(dg).path_resolve(path))))
    return out


# frame 1: fix the key order -----------------------------------------------------------------------------
def collect(dg):
    """[(key, matrix, present, colour, eval_object, kind)] for every render candidate this frame."""
    hc = hidden_colls_scene()
    rows, seen = [], {}
    for ob in sc.objects:
        eo = ob.evaluated_get(dg)
        if not getattr(eo, 'is_evaluated', False):
            not_evaluated.add(ob.name); eo = ob
        hid = bool(eo.hide_render) or any(c.name_full in hc for c in ob.users_collection)
        k = srcname(ob)
        seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1:
            k = '%s#%d' % (k, seen[k])
        rows.append((k, eo.matrix_world, not hid, eo.color, eo, ob.type))
    hm_cache = {}
    for inst in dg.object_instances:
        if not inst.is_instance:
            continue
        par = inst.parent
        src = inst.instance_object if inst.instance_object is not None else inst.object
        so = getattr(src, 'original', None) or src
        k = srcname(so)
        seen[k] = seen.get(k, 0) + 1
        if seen[k] > 1:
            k = '%s#%d' % (k, seen[k])
        hid = bool(src.hide_render)
        if par is not None:
            po = getattr(par, 'original', None) or par
            hid = hid or bool(par.hide_render) or any(c.name_full in hc for c in po.users_collection)
            ic = po.instance_collection
            if ic is not None:
                if ic.name_full not in hm_cache:
                    hm_cache[ic.name_full] = hidden_members(ic)
                hid = hid or so.name_full in hm_cache[ic.name_full]
        rows.append((k, inst.matrix_world.copy(), not hid, src.color, src, so.type))
    return rows


def deforms(eo, typ):
    """Meshes whose evaluated geometry can change per frame: shape keys, Geometry Nodes / object-reading modifiers
    (kit/eval_state._mesh_may_change), or animated modifier settings. Static bevel stacks skipped (speed)."""
    import eval_state as ES
    o = getattr(eo, 'original', None) or eo
    if typ != 'MESH':
        return False
    if o.data is not None and o.data.shape_keys is not None:
        return True
    ad = o.animation_data
    if ad and any(fc.data_path.startswith('modifiers') for fc in list(ad.drivers) + (list(ad.action.fcurves) if ad.action else [])):
        return True
    return ES._mesh_may_change(o)


sc.frame_set(F0)
dg = bpy.context.evaluated_depsgraph_get()
rows = collect(dg)
KEYS = [r[0] for r in rows]
KIDX = {k: i for i, k in enumerate(KEYS)}
TYPES = {r[0]: r[5] for r in rows}
N = len(KEYS)

# scalar channels: (name, fn(dg, rowmap) -> float)
CH = []
for (k, M, p, c, eo, typ) in rows:
    o = getattr(eo, 'original', None) or eo
    if typ == 'CURVE':
        CH.append(('%s|bevel_start' % k, lambda rm, k=k: rm[k].data.bevel_factor_start))
        CH.append(('%s|bevel_end' % k, lambda rm, k=k: rm[k].data.bevel_factor_end))
    if typ == 'FONT':
        CH.append(('%s|body_hash' % k, lambda rm, k=k: float(int(hashlib.md5(rm[k].data.body.encode()).hexdigest()[:6], 16))))
    if typ in ('MESH', 'CURVE') and o.data is not None and getattr(o.data, 'shape_keys', None) is not None:
        key = o.data.shape_keys
        for kb in key.key_blocks[1:]:
            CH.append(('%s|sk|%s' % (k, kb.name),
                       lambda rm, key=key, n=kb.name: key.evaluated_get(rm['__dg__']).key_blocks[n].value))
    if deforms(eo, typ):
        def geo(rm, k=k, j=0):
            me = rm[k].to_mesh()
            try:
                n = len(me.vertices)
                if n == 0:
                    return [0.0] * 7
                co = np.empty(n * 3, dtype=np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
                return [float(n)] + co.mean(0).tolist() + (co.max(0) - co.min(0)).tolist()
            finally:
                rm[k].to_mesh_clear()
        CH.append(('%s|geo' % k, geo))   # 7 values, expanded below
    if typ == 'LIGHT':
        CH.append(('%s|energy' % k, lambda rm, k=k: rm[k].data.energy))
        for i in range(3):
            CH.append(('%s|color%d' % (k, i), lambda rm, k=k, i=i: rm[k].data.color[i]))
cam = sc.camera
CAMK = srcname(cam)
# U1-COMPARE-FAILS: several CAMERA keys can share the source name (GEN links the set's static camera too); record the
# exact key of the row that IS scene.camera so the compare never resolves the render camera by bare name
CAMK_EXACT = next((r[0] for r in rows if r[5] == 'CAMERA' and (getattr(r[4], 'original', None) or r[4]) == cam), None)
for nm in ('lens', 'sensor_width', 'shift_x', 'shift_y', 'clip_start', 'clip_end'):
    CH.append(('camera|' + nm, lambda rm, nm=nm: getattr(cam.evaluated_get(rm['__dg__']).data, nm)))
for nm, fn in (look_reader() if LOOK_MODE.startswith('spec') else look_reader_auto()):
    CH.append((nm, (lambda rm, fn=fn: fn(rm['__dg__'])) if fn else (lambda rm: float('nan'))))
CHN = []
for nm, fn in CH:
    CHN += ([nm + '|' + s for s in ('n', 'cx', 'cy', 'cz', 'ex', 'ey', 'ez')] if nm.endswith('|geo') else [nm])
M_ = len(CHN)

# KIT-BUILD-NO-CI-GATE-4 (Dec 25 2026): the header is the dump's seal. Remove any old header BEFORE the data files are
# rewritten, so a dump killed partway (VM replacement 18:46 Dec 25 killed one) leaves data with NO header instead of new
# data under an old header; the new header is written last, atomically, with the SHA-256 of every data file.
_HEAD = os.path.join(OUTDIR, LABEL + '.json')
if os.path.lexists(_HEAD):
    os.unlink(_HEAD)
fh = {x: open(os.path.join(OUTDIR, '%s.%s' % (LABEL, x)), 'wb') for x in ('mw.f32', 'col.f32', 'pres.u8', 'ch.f32')}
print('EVALDUMP START', LABEL, SRC, 'keys', N, 'channels', M_, 'frames %d-%d' % (F0, F1), flush=True)
for f in range(F0, F1 + 1):
    if f != F0:
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        rows = collect(dg)
    mw = np.full((N, 12), np.nan, np.float32); col = np.full((N, 4), np.nan, np.float32)
    pres = np.full(N, 255, np.uint8); rm = {'__dg__': dg}
    for (k, M, p, c, eo, typ) in rows:
        i = KIDX.get(k)
        if i is None:
            late_keys.setdefault(k, f); continue
        mw[i] = [M[r][cc] for r in range(3) for cc in range(4)]
        col[i] = tuple(c); pres[i] = 1 if p else 0; rm[k] = eo
    ch = []
    for nm, fn in CH:
        try:
            v = fn(rm)
            ch += (list(v) if nm.endswith('|geo') else [float(v)])
        except Exception as e:
            unreadable.setdefault(nm, '%s@f%d: %s' % (type(e).__name__, f, e))
            ch += [float('nan')] * (7 if nm.endswith('|geo') else 1)
    mw.tofile(fh['mw.f32']); col.tofile(fh['col.f32']); pres.tofile(fh['pres.u8'])
    np.asarray(ch, np.float32).tofile(fh['ch.f32'])
    if f % 100 == 0 or f == F1:
        el = time.time() - t0
        print('EVALDUMP %s f%d (%d/%d) %.1fs %.3f s/f' % (LABEL, f, f - F0 + 1, F1 - F0 + 1, el, el / (f - F0 + 1)), flush=True)
for x in fh.values():
    x.close()

head = dict(job='U1-GEN-EVALDUMP', look_mode=LOOK_MODE, label=LABEL, source=SRC, sha256_before=SHA_BEFORE, sha256_after=sha(SRC),
            eval_mode='depsgraph', not_evaluated=sorted(not_evaluated), late_keys=late_keys, unreadable=unreadable,
            frames=[F0, F1], n_frames=F1 - F0 + 1, keys=KEYS, types=TYPES, channels=CHN, camera_key=CAMK, camera_key_exact=CAMK_EXACT,
            res=[sc.render.resolution_x * sc.render.resolution_percentage / 100,
                 sc.render.resolution_y * sc.render.resolution_percentage / 100],
            shapes={'mw.f32': [F1 - F0 + 1, N, 12], 'col.f32': [F1 - F0 + 1, N, 4], 'pres.u8': [F1 - F0 + 1, N],
                    'ch.f32': [F1 - F0 + 1, M_]},
            libraries=[l.filepath for l in bpy.data.libraries], seconds=round(time.time() - t0, 1),
            method='Depsgraph Evaluated ID example (frame_set + evaluated_depsgraph_get + evaluated_get) + object_instances')
assert head['sha256_after'] == SHA_BEFORE, 'SOURCE FILE CHANGED'   # checked before sealing: no header for a moved source
head['files_sha256'] = {'%s.%s' % (LABEL, x): sha(os.path.join(OUTDIR, '%s.%s' % (LABEL, x))) for x in fh}
# the header's own content (keys order, shapes, channels...) is sealed too: a hand edit of keys/shapes would re-map the
# data without touching a data file (canonical JSON, same function as draft/film_gate.py head_digest)
head['head_sha256'] = hashlib.sha256(json.dumps({k: v for k, v in head.items() if k not in ('files_sha256', 'head_sha256')},
                                                sort_keys=True, separators=(',', ':')).encode()).hexdigest()
_tmp = _HEAD + '.tmp'
with open(_tmp, 'w') as _f:
    json.dump(head, _f, indent=0)
    _f.flush()
    os.fsync(_f.fileno())
os.replace(_tmp, _HEAD)
size = sum(os.path.getsize(os.path.join(OUTDIR, '%s.%s' % (LABEL, x))) for x in fh)
print('EVALDUMP OK', LABEL, 'keys', N, 'channels', M_, 'not_evaluated', len(not_evaluated), 'late', len(late_keys),
      'unreadable', len(unreadable), 'bytes', size, 'seconds', head['seconds'], flush=True)
