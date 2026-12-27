"""RD-SET-U1 / LIB-DESKWORDS read-only comparison dump (no save, no render).

Run: blender -b FILE.blend --factory-startup -t 1 --python-exit-code 1 -P set_dump.py -- OUT.json F1,F2,...
Dumps, at each listed frame, the EVALUATED state (depsgraph, Blender API "Evaluated ID example")
of every object: world matrix, render visibility, evaluated geometry fingerprint, material slots;
plus every material's node graph with input default values (evaluated at each frame),
collections, lights, camera, and which IDs carry animation. Used to decide, object by object,
whether Unit 1's in-file workshop equals kit/workshop_set.blend, and later to prove FIX2 == FIX1.
"""
import bpy, sys, json, hashlib

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
FRAMES = [int(x) for x in argv[1].split(',')] if len(argv) > 1 else [bpy.context.scene.frame_current]
sc = bpy.context.scene


def r(v, n=6):
    return [round(float(x), n) for x in v]


def libof(idb):
    if idb is None:
        return None
    if getattr(idb, 'library', None):
        return 'linked'
    if getattr(idb, 'override_library', None):
        return 'override'
    return 'local'


def geo_hash(ob_eval):
    """Fingerprint of the evaluated geometry in object space (rounded 1e-5)."""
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


def anim_of(idb):
    ad = getattr(idb, 'animation_data', None)
    if not ad:
        return None
    return dict(action=ad.action.name if ad.action else None,
                drivers=len(ad.drivers), nla=len(ad.nla_tracks))


def sock_val(s):
    if not hasattr(s, 'default_value'):
        return None
    v = s.default_value
    try:
        return r(v)
    except TypeError:
        try:
            return round(float(v), 6)
        except Exception:
            return str(v)


def mat_state(m):
    d = dict(lib=libof(m), blend=getattr(m, 'blend_method', None), anim=anim_of(m),
             diffuse=r(m.diffuse_color))
    if m.use_nodes and m.node_tree:
        nt = m.node_tree
        d['tree_anim'] = anim_of(nt)
        d['nodes'] = {n.name: dict(type=n.bl_idname,
                                   attr=getattr(n, 'attribute_name', None),
                                   attr_type=getattr(n, 'attribute_type', None),
                                   inputs={str(i) + ':' + s.name: sock_val(s) for i, s in enumerate(n.inputs)
                                           if not s.is_linked and hasattr(s, 'default_value')})
                      for n in nt.nodes}
        d['links'] = sorted('%s.%s>%s.%s' % (l.from_node.name, l.from_socket.identifier,
                                             l.to_node.name, l.to_socket.identifier) for l in nt.links)
    return d


out = dict(file=bpy.data.filepath, frames=FRAMES,
           libraries=[l.filepath for l in bpy.data.libraries],
           collections={c.name: dict(lib=libof(c), objects=sorted(o.name for o in c.objects),
                                     children=[x.name for x in c.children], hide_render=c.hide_render)
                        for c in bpy.data.collections},
           scene_props={k: v for k, v in sc.items() if isinstance(v, (int, float, str))},
           scene_anim=anim_of(sc),
           objects={}, materials={}, per_frame={})

for ob in bpy.data.objects:
    d = dict(lib=libof(ob), type=ob.type, parent=ob.parent.name if ob.parent else None,
             parent_type=ob.parent_type, parent_bone=ob.parent_bone,
             collections=[c.name for c in ob.users_collection],
             mpi=[r(row) for row in ob.matrix_parent_inverse],
             data=ob.data.name if ob.data else None, data_lib=libof(ob.data),
             anim=anim_of(ob), data_anim=anim_of(ob.data) if ob.data else None,
             mats=[(s.material.name if s.material else None, s.link) for s in ob.material_slots],
             modifiers=[m.type for m in ob.modifiers], constraints=[c.type for c in ob.constraints],
             vis_camera=ob.visible_camera, vis_shadow=ob.visible_shadow,
             in_scene=ob.name in sc.objects)
    key = getattr(ob.data, 'shape_keys', None) if ob.data else None
    if key:
        d['shape_keys'] = dict(names=[k.name for k in key.key_blocks], anim=anim_of(key), lib=libof(key))
    if ob.type == 'LIGHT':
        L = ob.data
        d['light'] = dict(type=L.type, energy=round(L.energy, 6), color=r(L.color),
                          angle=round(getattr(L, 'angle', 0), 6), shadow=getattr(L, 'use_shadow', None))
    if ob.type == 'CAMERA':
        d['camera'] = dict(lens=ob.data.lens, sensor=ob.data.sensor_width, clip=[ob.data.clip_start, ob.data.clip_end])
    if ob.type == 'FONT':
        c = ob.data
        d['text'] = dict(body=c.body, font=c.font.name if c.font else None, size=c.size, extrude=c.extrude,
                         bevel_depth=c.bevel_depth, offset=c.offset, align_x=c.align_x)
    if ob.type == 'CURVE':
        c = ob.data
        d['curve'] = dict(splines=len(c.splines), bevel_depth=c.bevel_depth, extrude=c.extrude,
                          bevel_factor=[c.bevel_factor_start, c.bevel_factor_end])
    out['objects'][ob.name] = d

for f in FRAMES:
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    fr = {}
    for ob in bpy.data.objects:
        if ob.name not in sc.objects:
            continue
        oe = ob.evaluated_get(dg)
        fr[ob.name] = dict(mw=[r(row) for row in oe.matrix_world], hide=oe.hide_render,
                           vis=oe.visible_get() if hasattr(oe, 'visible_get') else None,
                           geo=geo_hash(oe) if ob.type in ('MESH', 'CURVE', 'FONT', 'SURFACE') else None,
                           color=r(oe.color))
    mats = {}
    for m in bpy.data.materials:
        me = m.evaluated_get(dg)
        mats[m.name] = mat_state(me)
    props = {k: (r(v) if hasattr(v, '__len__') and not isinstance(v, str) else v) for k, v in sc.items()
             if isinstance(v, (int, float))}
    out['per_frame'][str(f)] = dict(objects=fr, materials=mats, scene_props=props)

for m in bpy.data.materials:
    out['materials'][m.name] = dict(lib=libof(m), users=m.users, anim=anim_of(m),
                                    tree_anim=anim_of(m.node_tree) if m.node_tree else None)

with open(OUT, 'w') as fh:
    json.dump(out, fh)
print('SET DUMP OK', OUT, len(out['objects']), 'objects', len(FRAMES), 'frames')
