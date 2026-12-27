"""kit/eval_state.py - ONE shared reader of the EVALUATED scene, used by the gate (motion_audit) and every
render route's frame reuse (RENDER-STATE-EVAL / GATE-EVAL, Dec 24, 2026).

Professional method (cited):
- Blender 4.3 Python API, bpy.types.Depsgraph ("Dependency graph: Evaluated ID example"):
  after Scene.frame_set(f), take context.evaluated_depsgraph_get() and read obj.evaluated_get(depsgraph) -
  "This object has animation and drivers applied on it, together with constraints and modifiers".
  https://docs.blender.org/api/4.3/bpy.types.Depsgraph.html
- Blender 4.3 Python API, Scene.frame_set: "Set scene frame updating all objects immediately".
  https://docs.blender.org/api/4.3/bpy.types.Scene.html#bpy.types.Scene.frame_set
- Depsgraph.object_instances (instanced collections / geometry-node instances, with their world matrices).
- bpy_struct.path_resolve to read an animated/driven property's final value on the evaluated ID.
- Mesh.attributes (Blender 4.3 API, Mesh/Attribute): evaluated geometry attributes (colour/alpha/UV/
  custom GN attributes) read in bulk with data.foreach_get('value'|'vector'|'color') by data_type.
  Vertex positions alone miss attribute-only GN changes (EVAL-STATE-ATTRS, Dec 25, 2026).
- DepsgraphObjectInstance identity fields (object, instance_object, parent, persistent_id, random_id):
  name+matrix alone cannot tell two instances of different geometry/material apart.
- Attribute node, View Layer type (Blender 4.3 manual): the value is looked up in the current
  View Layer, Scene and World, so custom properties on all three are hashed directly
  (RSE-SCENE-PROPS, Dec 25, 2026; CRT material values live on the view layer).

Why: the old routes hashed fcurve.evaluate(f) only. That is blind to constraints (Track To, Stretch To,
Child Of), drivers, parents' motion, NLA, delta transforms, modifiers/Geometry Nodes and instances - exactly
the tools the right-way RD- fixes use. A constraint-moved object would keep the same hash and the route would
copy a stale frame. Signatures here are taken AFTER frame_set from evaluated data.

Safety rule: anything that cannot be resolved makes the frame unique (never a false reuse).
"""
import hashlib

ND = 6  # rounding digits for transforms/values


class EvalReader:
    """Per-frame evaluated reader (same API the gate uses)."""
    def __init__(self, scene):
        import bpy
        self.bpy, self.sc = bpy, scene
        self.dg, self.f, self.cache, self.not_evaluated = None, None, {}, set()

    def set(self, f):
        self.sc.frame_set(int(f))
        self.dg = self.bpy.context.evaluated_depsgraph_get()
        self.f = f
        self.cache.clear()

    def ev(self, o):
        r = self.cache.get(o.name)
        if r is None:
            r = o.evaluated_get(self.dg)
            if not getattr(r, 'is_evaluated', False):
                self.not_evaluated.add(o.name)
                r = o
            self.cache[o.name] = r
        return r

    def matrix(self, o):
        return self.ev(o).matrix_world.copy()

    def alpha(self, o):
        return float(self.ev(o).color[3])

    def hidden(self, o):
        return bool(self.ev(o).hide_render)

    def hidden_viewport(self, o):
        return bool(self.ev(o).hide_viewport)

    def bbox(self, o):
        import mathutils
        return [mathutils.Vector(c) for c in self.ev(o).bound_box]

    def mesh_verts(self, o):
        """Evaluated local vertices when a modifier or shape key changes the mesh; None = base mesh is exact."""
        if o.type != 'MESH' or not (len(o.modifiers) or (o.data and o.data.shape_keys)):
            return None
        oe = self.ev(o)
        me = oe.to_mesh()
        try:
            return [v.co.copy() for v in me.vertices]
        finally:
            oe.to_mesh_clear()

    def lens(self, cam):
        return float(self.ev(cam).data.lens)


def _r(v):
    try:
        return repr(round(float(v), ND))
    except Exception:
        try:
            return repr(tuple(round(float(x), ND) for x in v))
        except Exception:
            return repr(v)


def _mesh_hash(eo, h):
    """Evaluated geometry (modifiers, Geometry Nodes, shape keys). Uses foreach_get - fast.
    Hashes positions, connectivity, polygon material_index, material identity and EVERY
    evaluated attribute: a GN change that only rewrites a colour/alpha attribute moves no
    vertex, and position-only hashing false-reused that frame (EVAL-STATE-ATTRS)."""
    me = eo.to_mesh()
    try:
        n = len(me.vertices)
        h.update(b'V%d' % n)
        if n:
            co = [0.0] * (3 * n)
            me.vertices.foreach_get('co', co)
            h.update(repr([round(c, 5) for c in co]).encode())
        nl = len(me.loops)
        h.update(b'L%d' % nl)
        if nl:
            vi = [0] * nl
            me.loops.foreach_get('vertex_index', vi)
            h.update(repr(vi).encode())
        np_ = len(me.polygons)
        h.update(b'P%d' % np_)
        if np_:
            mi = [0] * np_
            me.polygons.foreach_get('material_index', mi)
            h.update(repr(mi).encode())
        h.update(repr([getattr(m, 'name', None) for m in me.materials]).encode())
        for attr in sorted(me.attributes, key=lambda a: a.name):
            h.update(b'A%s|%s|%s' % (attr.name.encode(), attr.data_type.encode(),
                                      attr.domain.encode()))
            h.update(repr(_attr_flat(attr)).encode())
    finally:
        eo.to_mesh_clear()


# data_type -> (foreach_get property, components per element, is_float)
_ATTR_SPEC = {
    'FLOAT': ('value', 1, True), 'INT': ('value', 1, False),
    'BOOLEAN': ('value', 1, False), 'INT8': ('value', 1, False),
    'FLOAT_VECTOR': ('vector', 3, True), 'FLOAT2': ('vector', 2, True),
    'FLOAT_COLOR': ('color', 4, True), 'BYTE_COLOR': ('color', 4, True),
    'QUATERNION': ('value', 4, True), 'INT32_2D': ('value', 2, False),
}


def _attr_flat(attr):
    """Flat rounded values of one evaluated attribute. Raises on anything unreadable:
    the caller then marks the frame unique (never a false reuse)."""
    spec = _ATTR_SPEC.get(attr.data_type)
    if spec is not None:
        prop, width, is_float = spec
        vals = [0.0 if is_float else 0] * (width * len(attr.data))
        if vals:
            attr.data.foreach_get(prop, vals)
        return [round(v, 5) for v in vals] if is_float else [int(v) for v in vals]
    out = []  # unknown/newer type: read item by item, or raise
    for item in attr.data:
        for prop in ('value', 'vector', 'color'):
            if hasattr(item, prop):
                v = getattr(item, prop)
                out += list(v) if hasattr(v, '__len__') and not isinstance(v, str) else [v]
                break
        else:
            raise ValueError('unreadable attribute %r (%s)' % (attr.name, attr.data_type))
    return [round(v, 5) if isinstance(v, float) else v for v in out]


def _material_names(owner):
    slots = getattr(owner, 'material_slots', None)
    if slots is not None:
        return tuple(getattr(s.material, 'name', None) for s in slots)
    data = getattr(owner, 'data', None)
    mats = getattr(data, 'materials', None)
    return tuple(getattr(m, 'name', None) for m in mats) if mats is not None else ()


def _id_identity(idb):
    if idb is None:
        return None
    data = getattr(idb, 'data', None)
    return (getattr(idb, 'name', None), getattr(idb, 'type', None),
            getattr(data, 'name', None), type(data).__name__ if data is not None else None,
            _material_names(idb))


def _instance_identity(inst):
    """What an instance IS, beyond where it sits: instanced object + its data/materials,
    the object it came from, the generating parent, and Blender's own instance ids."""
    pid = getattr(inst, 'persistent_id', None)
    return (_id_identity(getattr(inst, 'object', None)),
            _id_identity(getattr(inst, 'instance_object', None)),
            getattr(getattr(inst, 'parent', None), 'name', None),
            tuple(pid) if pid is not None else None,
            getattr(inst, 'random_id', None),
            getattr(inst, 'show_self', None), getattr(inst, 'show_particles', None))


def _norm_prop(v):
    """Hashable normal form of a custom-property value (IDPropertyGroup/Array included)."""
    if isinstance(v, bool) or isinstance(v, (int, str)):
        return v
    if isinstance(v, float):
        return round(v, ND)
    if hasattr(v, 'keys') and hasattr(v, '__getitem__'):
        return tuple((k, _norm_prop(v[k])) for k in sorted(v.keys()))
    if hasattr(v, '__len__') and hasattr(v, '__getitem__'):
        return tuple(_norm_prop(v[i]) for i in range(len(v)))
    if hasattr(v, 'name'):  # ID reference: identity by name, never by address
        return ('ID', type(v).__name__, v.name)
    return repr(v)


def _hash_custom_props(label, owner, h):
    """Every custom property on owner (scene / view layer / world). Raises if unreadable."""
    h.update(b'CP' + label.encode())
    for k in sorted(owner.keys()):
        h.update(repr((k, _norm_prop(owner[k]))).encode())


def _mesh_may_change(o):
    """Evaluated geometry can change per frame without any keyed value on the object only through
    Geometry Nodes (time, camera, object info inputs) or a modifier that reads ANOTHER object (hook, curve,
    array offset object, boolean, shrinkwrap...). Keyed/driven modifier settings and shape-key values are
    already hashed by the animated-property pass, so static bevel/solidify stacks are skipped (speed)."""
    import bpy
    for m in o.modifiers:
        if m.type == 'NODES':
            return True
        for prop in m.bl_rna.properties:
            if prop.type == 'POINTER' and getattr(prop, 'fixed_type', None) is not None \
                    and prop.fixed_type.identifier == 'Object' and getattr(m, prop.identifier, None) is not None:
                return True
    return False


def _anim_ids(bpy):
    """Every ID that can carry animation or drivers (materials, node trees, worlds, cameras, lights,
    shape keys, meshes, curves, objects (custom props such as grid_alpha), scenes)."""
    out = []
    for coll in ('objects', 'materials', 'node_groups', 'worlds', 'cameras', 'lights', 'shape_keys',
                 'meshes', 'curves', 'scenes', 'textures', 'grease_pencils'):
        for idb in getattr(bpy.data, coll, []):
            out.append(idb)
            nt = getattr(idb, 'node_tree', None)
            if nt is not None:
                out.append(nt)
    return out


def frame_signature(scene, f, with_mesh=True, set_frame=True):
    """Hash of everything the renderer will see at frame f, from the EVALUATED depsgraph.
    Two frames with equal signatures render identical pixels (static, non-simulated scene)."""
    import bpy
    if set_frame:
        scene.frame_set(int(f))
    dg = bpy.context.evaluated_depsgraph_get()
    h = hashlib.md5()
    cam = scene.camera
    h.update(b'C' + (cam.name.encode() if cam else b'-'))
    # Attribute(View Layer) lookup spans View Layer + Scene + World (manual): hash the
    # custom properties on all three, evaluated where the depsgraph offers them, so a
    # keyed/driven CRT value there can never false-reuse. Unreadable -> unique frame.
    prop_owners = [('scene', scene)]
    try:
        prop_owners.append(('scene_ev', scene.evaluated_get(dg)))
    except Exception:
        pass
    prop_owners += [('vl:' + vl.name, vl) for vl in scene.view_layers]
    if getattr(dg, 'view_layer', None) is not None:
        prop_owners.append(('vl_ev', dg.view_layer))
    if scene.world is not None:
        prop_owners.append(('world', scene.world))
        try:
            prop_owners.append(('world_ev', scene.world.evaluated_get(dg)))
        except Exception:
            pass
    for label, owner in prop_owners:
        try:
            _hash_custom_props(label, owner, h)
        except Exception:
            h.update(('UCP%s|%d' % (label, int(f))).encode())
    for o in sorted(scene.objects, key=lambda o: o.name):
        eo = o.evaluated_get(dg)
        if eo.hide_render:
            h.update(b'H' + o.name.encode())
            continue
        h.update(b'O' + o.name.encode())
        h.update(repr([round(v, ND) for r in eo.matrix_world for v in r]).encode())
        h.update(_r(eo.color).encode())
        h.update(repr(_material_names(eo)).encode())
        if o.type == 'CAMERA':
            d = eo.data
            h.update(repr([round(x, ND) for x in (d.lens, d.shift_x, d.shift_y, d.clip_start, d.clip_end,
                                                   d.dof.focus_distance, d.dof.aperture_fstop)]).encode())
        elif o.type == 'LIGHT':
            h.update(_r(eo.data.energy).encode()); h.update(_r(eo.data.color).encode())
        elif o.type == 'MESH' and with_mesh and _mesh_may_change(o):
            try:
                _mesh_hash(eo, h)
            except Exception:
                h.update(('UM%s|%d' % (o.name, int(f))).encode())  # unreadable -> unique
        elif o.type in ('FONT', 'CURVE') and with_mesh and (len(o.modifiers) or o.animation_data):
            h.update(repr([round(c, 5) for v in eo.bound_box for c in v]).encode())
    # instances (linked collection instances, GN instances): identity + world matrix
    for inst in dg.object_instances:
        if inst.is_instance:
            h.update(b'I' + repr(_instance_identity(inst)).encode())
            h.update(repr([round(v, ND) for r in inst.matrix_world for v in r]).encode())
    # every animated or driven property, read as its FINAL value on the evaluated ID
    for idb in _anim_ids(bpy):
        ad = getattr(idb, 'animation_data', None)
        if not ad:
            continue
        try:
            eid = idb.evaluated_get(dg)
        except Exception:
            eid = None
        fcs = list(ad.drivers)
        if ad.action:
            fcs += list(ad.action.fcurves)
        for fc in fcs:
            try:
                val = (eid or idb).path_resolve(fc.data_path)
                if fc.array_index is not None and hasattr(val, '__len__') and not isinstance(val, str):
                    val = val[fc.array_index]
                h.update(_r(val).encode())
            except Exception:
                h.update(('U%s|%d' % (fc.data_path, int(f))).encode())  # unresolved -> unique frame
    return h.hexdigest()


def signatures(scene, a, b, **kw):
    """Signatures for frames a..b inclusive (frame_set each)."""
    return [frame_signature(scene, f, **kw) for f in range(a, b + 1)]
