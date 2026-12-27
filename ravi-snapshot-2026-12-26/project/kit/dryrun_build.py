"""kit/dryrun_build.py: run kit/build_unit.py's layer functions against a unit spec in
plain Python, with a recording fake bpy, so every spec key the builder dereferences is
exercised in seconds -- before a Blender session is spent finding it.

Why (SYS-BUILDER-DRYRUN, Dec 25 2026): U2-GEN-BUILD failed inside Blender twice on
gaps plain Python never exercised -- 06:47 the CI freshness closure under Blender's
Python 3.11, 07:00 KeyError 'scene_props' at L0_render (extract_spec never emitted
render.scene_props; validate_spec asserted preset/layer only, detector != consumption).
A spec check that enumerates fields by hand drifts from what the builder consumes;
executing the real layer functions cannot drift: coverage is exactly the dereferences
the builder performs, including kit helpers it calls (asset_place, rigs, ink_dash,
fades, render_preset, spec_eval, check_expect).

Method: fake/mock object pattern (the kit already proves Blender-facing helpers with
fake-bpy tests, e.g. kit/selftest_fades.py; asset_place imports bpy optionally for
exactly this). The fakes are strict about SPEC shape (spec dicts are wrapped in
tracing dicts, so a missing key raises the same KeyError Blender would raise, named
by layer and key path) and, since SYS-DRYRUN-CENSUS, about LIBRARY CONTENTS: the
fake scene is seeded from kit/blend_census.py's census of the real libraries the
builder links (sets / assets / dictionary / desk words), never from the spec's own
name declarations. A name the spec declares but the library does not hold is simply
absent, so the builder's own lookup fails at its layer by name -- the GEN 08:02
duplicate editable owner ('Assignment | canoe' x2, per-group overrides pulling
shared ancestors), 08:33 static material owner x0 ('Size | smaller', orphaned at
extraction) and 08:48 hide carrier x0 ('B006 | next step', in no linked library)
shapes. Collection MEMBERSHIP is the one thing the census cannot read (it counts
IDs, not collection contents), so membership comes from the spec's declarations
(group members, dictionary members, desk-word parts, static-set layout objects)
while existence and count of every member come from the census; override
hierarchies create editable copies of declared members plus their layout
ancestors (the owner_resolution model), so a duplicated ancestor resolves to two
editable objects exactly as in Blender. Which library an ID came through is
modelled, not only that its name exists somewhere (SYS-DRYRUN-CENSUS-2):
override copies and children_recursive fallbacks come only from originals in
the collection's own library file, and bpy.data.objects seeds only the IDs
linking brings in (declared collection members + their layout ancestors, per
role), never every census object of every library -- a member removed from
its own library but present in another library's census must fail, not pass.
Materials seed per declared use (layout users / material owners) gated by the
census of the library that use sources from, because a library file also
carries linked-placeholder materials of other libraries that linking a
collection never brings in; a material owner with no declared source library
fails by name instead of seeding from every census holding it. Still permissive about
material node trees and static VALUES in libraries (seeded from the spec). Out of
scope: Blender evaluation, render output, present-but-wrong values
(roundtrip/compare own those), and the post-build verify() (evaluated depsgraph;
admitted session only).

Layers run in build_unit.main()'s order: L0 L1 L2 L3 L4 L4b L5 L5b L6 L6b L7.
A failing layer does not stop the run: later layers still execute (with fallbacks
for the failed layer's return) so one run lists every gap; gaps after the first
failure are marked cascade (they may be caused by the earlier failure).

Usage:
  python3 kit/dryrun_build.py SPEC_DIR [--json]   # one spec; exit 1 on any gap
  python3 kit/dryrun_build.py --selftest          # Unit 1 passes; known-bads fail by name
  python3 kit/dryrun_build.py --ci                # selftest + live Unit 2 spec must pass
"""
import copy
import json
import os
import shutil
import sys
import tempfile
import traceback
import types

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, KIT)

# ------------------------------------------------------------------ tracing spec dicts
ACCESSED = set()
LAST_PATH = ['']


def _wrap(v, path):
    if isinstance(v, dict):
        return v if isinstance(v, TracingDict) and v._path == path else TracingDict(v, path)
    if isinstance(v, list):
        return v if isinstance(v, TracingList) and v._path == path else TracingList(v, path)
    return v


class TracingDict(dict):
    """dict that records every key dereferenced, with its spec path (anim.channels[].owner)."""

    def __init__(self, src, path):
        super().__init__(src)
        self._path = path

    def _p(self, k):
        return '%s.%s' % (self._path, k) if self._path else str(k)

    def __getitem__(self, k):
        p = self._p(k)
        ACCESSED.add(p)
        LAST_PATH[0] = p
        return _wrap(super().__getitem__(k), p)

    def get(self, k, default=None):
        p = self._p(k)
        ACCESSED.add(p + ' (get)')
        LAST_PATH[0] = p
        v = super().get(k, default)
        return _wrap(v, p) if v is not default else v

    def items(self):
        return [(k, _wrap(v, self._p(k))) for k, v in super().items()]

    def values(self):
        return [_wrap(v, self._p(k)) for k, v in super().items()]


class TracingList(list):
    def __init__(self, src, path):
        super().__init__(src)
        self._path = path

    def __iter__(self):
        for v in super().__iter__():
            yield _wrap(v, self._path + '[]')

    def __getitem__(self, i):
        return _wrap(super().__getitem__(i), self._path + '[]')


# ------------------------------------------------------------------ fake bpy
VALUES = {}          # (owner, path) -> {index: value}: static values "in their libraries", seeded from spec
ALL_OBJECTS = []     # seeded + created objects, for collection.all_objects


class FakeVector(tuple):
    def __new__(cls, xyz=(0.0, 0.0, 0.0)):
        return super().__new__(cls, tuple(xyz))

    def __sub__(self, other):
        return FakeVector(a - b for a, b in zip(self, other))

    @property
    def length(self):
        return sum(a * a for a in self) ** 0.5


class _XYZ(tuple):
    x = property(lambda s: s[0]); y = property(lambda s: s[1]); z = property(lambda s: s[2])


class FakeMatrix:
    is_identity = True

    def __init__(self, *a, **k):   # U3-GEN-BUILD: Matrix(rows) as in build_unit.L6d_camera_children (identity stand-in)
        pass
    translation = FakeVector()

    def to_3x3(self):
        return self

    def __matmul__(self, other):
        return self

    # KIT-WIRE-ARROW-LAYER: the fake matrix is the identity; grid_asset.place asserts the hub is translation only
    def to_scale(self):
        return _XYZ((1.0, 1.0, 1.0))

    def to_quaternion(self):
        return types.SimpleNamespace(angle=0.0, w=1.0, x=0.0, y=0.0, z=0.0)

    def identity(self):
        return None   # already identity (grid_asset._parent)

    @classmethod
    def Identity(cls, size=4):
        # KIT-DASH-DRYRUN-IDENTITY: mathutils Matrix.Identity(size) is a classmethod,
        # callable on the class (kit/rigs.py) or an instance (gn_screen_dash
        # make_dash_line: ob.matrix_world.Identity(4)); the fake is already identity.
        # Mirror mathutils' contract: size is an int in [2, 4], refused by name else.
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError('Matrix.Identity size must be an int, got %r' % (size,))
        if not 2 <= size <= 4:
            raise ValueError('Matrix.Identity size must be in [2, 4], got %r' % (size,))
        return cls()


class FakeCo(tuple):
    @property
    def x(self):
        return self[0]

    @property
    def y(self):
        return self[1]


def _f32(x):
    import struct
    return struct.unpack('f', struct.pack('f', float(x)))[0]


class FakeKP:
    # co/handles are float[2] in Blender (BezTriple vec): assignment rounds to float32.
    # The old fake stored Python floats, so a key set that collapses in float32 storage
    # passed plain Python (U2-BUILDER-CAMERA-KEYS-3, GEN 09:34 EST Dec 25 2026).
    def __init__(self, x=0.0, y=0.0):
        self._co = FakeCo((_f32(x), _f32(y)))
        self.interpolation = 'BEZIER'
        self._hl = self._co
        self._hr = self._co
        self.handle_left_type = 'FREE'
        self.handle_right_type = 'FREE'
        self.easing = 'AUTO'
        self.back = 1.70158
        self.amplitude = 0.8
        self.period = 4.1

    @property
    def co(self):
        return self._co

    @co.setter
    def co(self, v):
        self._co = FakeCo((_f32(v[0]), _f32(v[1])))

    @property
    def handle_left(self):
        return self._hl

    @handle_left.setter
    def handle_left(self, v):
        self._hl = FakeCo((_f32(v[0]), _f32(v[1])))

    @property
    def handle_right(self):
        return self._hr

    @handle_right.setter
    def handle_right(self, v):
        self._hr = FakeCo((_f32(v[0]), _f32(v[1])))


class FakeKPList:
    def __init__(self):
        self._kp = []

    def clear(self):
        self._kp = []

    def add(self, n):
        self._kp += [FakeKP() for _ in range(n)]

    def insert(self, x, y, options=None):
        # Blender semantics (BKE_fcurve.h BEZT_BINARYSEARCH_THRESH = 0.01): inserting within
        # 0.01 of an existing key REPLACES its y (handles shift by the same dy, x stays),
        # it does not add a key. The old fake appended always, so the dry run passed Unit 2's
        # aim remap keys (0.9895/0.9973/0.9993/1.0) that collapsed inside Blender (GEN 09:18
        # EST Dec 25 2026, U2-BUILDER-CAMERA-KEYS). Add+assign alone is not enough either:
        # update() deduplicates within 0.01, so writers validate gaps > 0.01 by name.
        for kp in self._kp:
            if abs(kp.co[0] - x) < 0.01:
                dy = y - kp.co[1]
                kp.co = (kp.co[0], y)
                kp.handle_left = (kp.handle_left[0], kp.handle_left[1] + dy)
                kp.handle_right = (kp.handle_right[0], kp.handle_right[1] + dy)
                return kp
        kp = FakeKP(x, y)
        self._kp.append(kp)
        self._kp.sort(key=lambda k: k.co[0])
        return kp

    def sort(self):
        self._kp.sort(key=lambda k: k.co[0])

    def remove(self, kp):
        self._kp.remove(kp)

    def __iter__(self):
        return iter(list(self._kp))

    def __len__(self):
        return len(self._kp)


class FakeVar:
    # KIT-DASH-DRYRUN-IDENTITY: in Blender the variable type decides the target
    # count (LOC_DIFF/ROTATION_DIFF carry two, grid_asset.place's radius driver
    # sets targets[0] and targets[1]); setting type resizes targets, keeping
    # the ones already filled. An unknown type is refused by name (Blender enum).
    _TARGETS = {'SINGLE_PROP': 1, 'TRANSFORMS': 1, 'ROTATION_DIFF': 2, 'LOC_DIFF': 2}

    def __init__(self):
        self.name = ''
        self._type = 'SINGLE_PROP'
        self.targets = [types.SimpleNamespace(id_type='OBJECT', id=None, data_path='')]

    @property
    def type(self):
        return self._type

    @type.setter
    def type(self, value):
        if not isinstance(value, str) or value not in self._TARGETS:
            raise TypeError('driver variable type %r not in %s' % (value, sorted(self._TARGETS)))
        self._type = value
        n = self._TARGETS[value]
        while len(self.targets) < n:
            self.targets.append(types.SimpleNamespace(id_type='OBJECT', id=None, data_path=''))
        del self.targets[n:]


class FakeVarList:
    def __init__(self):
        self._v = []

    def new(self):
        v = FakeVar()
        self._v.append(v)
        return v

    def remove(self, v):
        self._v.remove(v)

    def __iter__(self):
        return iter(list(self._v))

    def __len__(self):
        return len(self._v)

    def __bool__(self):
        return bool(self._v)

    def __getitem__(self, i):
        return self._v[i]


class FakeDriver:
    def __init__(self):
        self.type = 'AVERAGE'
        self.variables = FakeVarList()


class FakeFCurve:
    def __init__(self, path, index=0):
        self.data_path = path
        self.array_index = index
        self.keyframe_points = FakeKPList()
        self.extrapolation = 'CONSTANT'
        self.modifiers = FakeVarList()
        self.driver = FakeDriver()

    def update(self):
        # Blender 4.0+ fcurve.update(): sort, DEDUPLICATE keys within 0.01
        # (BKE_fcurve_deduplicate_keys: last value wins, first time retained, integer
        # frame preferred), recalculate handles. The old fake only sorted, so Unit 2's
        # aim remap (tail gaps 0.0078/0.0020/0.00069) landed 18 keys here and 16 in
        # Blender (GEN 09:34 EST Dec 25 2026, U2-BUILDER-CAMERA-KEYS-3).
        self.keyframe_points.sort()
        kept = []
        for kp in self.keyframe_points:
            if kept and kp.co[0] - kept[-1].co[0] <= 0.01:
                prev = kept[-1]
                if float(kp.co[0]).is_integer():
                    prev.co = kp.co
                else:
                    prev.co = (prev.co[0], kp.co[1])
                prev.handle_left, prev.handle_right = kp.handle_left, kp.handle_right
                prev.interpolation = kp.interpolation
            else:
                kept.append(kp)
        self.keyframe_points._kp = kept

    def evaluate(self, f):
        return 0.0


class FakeFCurves:
    def __init__(self):
        self._fc = []

    def find(self, path, index=0):
        for fc in self._fc:
            if fc.data_path == path and fc.array_index == index:
                return fc
        return None

    def new(self, path, index=0, action_group=''):
        fc = FakeFCurve(path, index)
        self._fc.append(fc)
        return fc

    def remove(self, fc):
        self._fc.remove(fc)

    def __iter__(self):
        return iter(list(self._fc))


class FakeAction:
    def __init__(self, name):
        self.name = name
        self.fcurves = FakeFCurves()


class FakeAnimData:
    def __init__(self):
        self.action = None
        self.drivers = []


class FakeProp:
    """path_resolve result: a vector-like holding the seeded static values."""

    def __init__(self, values):
        self._v = dict(values)

    def __len__(self):
        return 4

    def __getitem__(self, i):
        return self._v.get(i, 0.0)

    def __setitem__(self, i, v):
        self._v[i] = v

    def __float__(self):
        return float(self._v.get(0, 0.0))


class FakeSocket:
    def __init__(self, name=''):
        self.name = name
        self.default_value = 0.0
        self.is_linked = True
        attr = types.SimpleNamespace(bl_idname='ShaderNodeAttribute', attribute_type='VIEW_LAYER',
                                     attribute_name='sz_dryrun_prop', type='ATTRIBUTE')
        self.links = [types.SimpleNamespace(from_node=attr, from_socket=FakeSocket.__new__(FakeSocket))]


class FakeSockets:
    def __init__(self, names=(), fixed=False):
        self._s = [FakeSocket(n) for n in names]
        self._fixed = fixed  # a real Blender node has a fixed socket count

    def __getitem__(self, k):
        if isinstance(k, slice):
            for i in range(k.stop or 0):
                self[i]
            return self._s[k]
        if isinstance(k, int):
            if self._fixed and not 0 <= k < len(self._s):
                raise IndexError('bpy_prop_collection[index]: index %d out of range, '
                                 'size %d' % (k, len(self._s)))
            while len(self._s) <= k:
                self._s.append(FakeSocket(str(len(self._s))))
            return self._s[k]
        for sock in self._s:
            if sock.name == k:
                return sock
        sock = FakeSocket(k)
        self._s.append(sock)
        return sock

    def __iter__(self):
        return iter(list(self._s))

    def __len__(self):
        return len(self._s)


class FakeNode:
    def __init__(self, name='', bl_idname='', type=''):
        self.name = name
        self.bl_idname = bl_idname
        self.type = type
        # Trim Curve has factor Start/End then length Start/End (ink_dash asserts 4).
        # Combine Color (Blender 4.3) has exactly Red/Green/Blue inputs, no Alpha:
        # modelling 4 let ensure_look_input wire alpha in plain Python and die only
        # in the admitted session (U2-BUILDER-L5-ALPHA, Dec 25 2026).
        if bl_idname == 'GeometryNodeTrimCurve':
            self.inputs = FakeSockets(('Start', 'End', 'Start', 'End'))
        elif bl_idname == 'ShaderNodeCombineColor':
            self.inputs = FakeSockets(('Red', 'Green', 'Blue'), fixed=True)
        else:
            self.inputs = FakeSockets()
        self.outputs = FakeSockets()
        self.is_active_output = True
        self.attribute_type = ''
        self.attribute_name = ''
        self.operation = ''
        self.use_clamp = False

    def path_from_id(self):
        return 'nodes["%s"]' % self.name


class FakeNodes:
    def __init__(self):
        self._n = {}

    def __getitem__(self, name):
        if name not in self._n:
            self._n[name] = FakeNode(name)
        return self._n[name]

    def __contains__(self, name):
        return name in self._n

    def __iter__(self):
        nodes = list(self._n.values())
        if not any(n.type == 'OUTPUT_MATERIAL' for n in nodes):
            nodes.append(FakeNode('Material Output', 'ShaderNodeOutputMaterial', 'OUTPUT_MATERIAL'))
        return iter(nodes)

    def new(self, bl_idname):
        node = FakeNode(bl_idname, bl_idname)
        self._n[bl_idname + '#%d' % len(self._n)] = node
        return node


class FakeNodeTree:
    def __init__(self, owner=''):
        self.name = owner
        self._resolve_name = owner
        self.nodes = FakeNodes()
        self.links = types.SimpleNamespace(new=lambda a, b: None, remove=lambda link: None)
        self.library = None
        self.override_library = None
        self.animation_data = None
        self._props = {}

    def path_resolve(self, path):
        return FakeProp(VALUES.get((self._resolve_name, path), {}))

    def keys(self):
        return list(self._props)

    def __getitem__(self, k):
        return self._props[k]

    def __setitem__(self, k, v):
        self._props[k] = v

    def get(self, k, default=None):
        return self._props.get(k, default)


class FakeID:
    def __init__(self, name=''):
        self.name = name
        self.library = None
        self.override_library = None
        self.animation_data = None
        self._props = {}
        self._resolve_name = name

    def keys(self):
        return list(self._props)

    def __getitem__(self, k):
        return self._props[k]

    def __setitem__(self, k, v):
        self._props[k] = v

    def get(self, k, default=None):
        return self._props.get(k, default)

    def id_properties_ui(self, name):
        return types.SimpleNamespace(update=lambda **kw: None)

    def animation_data_create(self):
        self.animation_data = FakeAnimData()
        return self.animation_data

    def animation_data_clear(self):
        self.animation_data = None

    def driver_add(self, path, index=-1):
        fc = FakeFCurve(path, 0 if index < 0 else index)
        ad = self.animation_data or self.animation_data_create()
        ad.drivers.append(fc)
        return fc

    def keyframe_insert(self, data_path, frame=0):
        ad = self.animation_data or self.animation_data_create()
        if ad.action is None:
            ad.action = FakeAction(self.name + ' Action')
        fc = ad.action.fcurves.find(data_path) or ad.action.fcurves.new(data_path)
        fc.keyframe_points.insert(frame, 0.0)
        return True

    def path_resolve(self, path):
        return FakeProp(VALUES.get((self._resolve_name, path), {}))


class FakeDataBlock(FakeID):
    """Object data (mesh/curve/camera): overridden in the library, per the kit contract."""

    def __init__(self, name=''):
        super().__init__(name)
        self.override_library = types.SimpleNamespace(reference=None, is_system_override=False)
        self.shape_keys = None
        self.dof = types.SimpleNamespace(use_dof=False, focus_object=None, aperture_fstop=2.8, focus_distance=10.0)
        self.splines = FakeSplines()
        self.materials = FakeSlots()
        self.vertices = []
        self.polygons = []

    def from_pydata(self, verts, edges, faces):
        """KIT-WIRE-ARROW-LAYER: Mesh.from_pydata stand-in for kit layers that build meshes (arrow_layer shafts and
        cones). Fails closed like Blender would on bad geometry: every vertex a 3-number tuple, every face index in
        range, at least 3 distinct corners; polygons carry material_index / use_smooth for the look checks."""
        vs = [tuple(v) for v in verts]
        for i, v in enumerate(vs):
            if len(v) != 3 or not all(isinstance(c, (int, float)) and c == c for c in v):
                raise ValueError('from_pydata: vertex %d is not 3 finite numbers: %r' % (i, v))
        polys = []
        for j, f in enumerate(faces):
            f = list(f)
            if len(set(f)) < 3 or any((not isinstance(k, int)) or k < 0 or k >= len(vs) for k in f):
                raise ValueError('from_pydata: face %d invalid for %d vertices: %r' % (j, len(vs), f[:8]))
            polys.append(types.SimpleNamespace(vertices=f, material_index=0, use_smooth=False))
        self.vertices = [types.SimpleNamespace(co=v) for v in vs]
        self.polygons = polys


class FakePointList:
    def __init__(self):
        # a new spline already holds one point; builders add(len-1) / add(1) for 2
        self._p = [types.SimpleNamespace(co=(0, 0, 0, 1), handle_left=(0, 0, 0),
                                         handle_right=(0, 0, 0), handle_left_type='FREE',
                                         handle_right_type='FREE')]

    def add(self, n):
        self._p += [types.SimpleNamespace(co=(0, 0, 0, 1), handle_left=(0, 0, 0),
                                           handle_right=(0, 0, 0), handle_left_type='FREE',
                                           handle_right_type='FREE') for _ in range(n)]

    def __getitem__(self, i):
        return self._p[i]

    def __iter__(self):
        return iter(list(self._p))

    def __len__(self):
        return len(self._p)


class FakeSplines:
    def new(self, type):
        return types.SimpleNamespace(points=FakePointList(), bezier_points=FakePointList())


class FakeConstraints:
    def __init__(self):
        self._c = []

    def new(self, type):
        c = FakeID(type)
        c.type = type
        c.target = None
        c.track_axis = None   # KIT-TEXT-FACING: builder sets TRACK_Z explicitly
        self._c.append(c)
        return c

    def __iter__(self):
        return iter(list(self._c))


class FakeModifiers:
    def __init__(self):
        self._m = []

    def new(self, name, type):
        m = FakeID(name)
        m.type = type
        m.node_group = None
        self._m.append(m)
        return m

    def get(self, name, default=None):
        for m in self._m:
            if m.name == name:
                return m
        return default

    def __getitem__(self, key):
        # KIT-DASH-DRYRUN-IDENTITY: bpy_prop_collection indexes by name or position
        # (grid_asset.place: dl.modifiers['Screen dash']); a missing name is a
        # KeyError naming it, never a silent None the builder would dereference later.
        if isinstance(key, str):
            m = self.get(key)
            if m is None:
                raise KeyError('modifier %r not found' % (key,))
            return m
        if isinstance(key, bool) or not isinstance(key, int):
            raise TypeError('modifier key must be a name or int index, got %r' % (key,))
        return self._m[key]

    def __iter__(self):
        return iter(list(self._m))


class FakeObject(FakeID):
    def __init__(self, name='', data=None):
        super().__init__(name)
        self.data = data if data is not None else FakeDataBlock(name + ' data')
        self.data._resolve_name = name
        self.type = 'EMPTY' if data is None else 'MESH'
        self.parent = None
        self.children = []
        self.children_recursive = []
        self._child_names = []
        self.material_slots = []
        self.constraints = FakeConstraints()
        self.modifiers = FakeModifiers()
        self.instance_type = 'NONE'
        self.instance_collection = None
        self.matrix_world = FakeMatrix()
        self.matrix_parent_inverse = FakeMatrix()   # KIT-WIRE-ARROW-LAYER (grid_asset._parent)
        self.color = (1.0, 1.0, 1.0, 1.0)
        self.active_material = None
        self.location = (0.0, 0.0, 0.0)
        self.rotation_euler = (0.0, 0.0, 0.0)
        self.rotation_mode = 'XYZ'
        self.scale = (1.0, 1.0, 1.0)
        self.hide_render = False
        self.hide_viewport = False


class FakeLinkList:
    """bpy_prop_collection shape: link/unlink/get/subscript/contains/iter,
    seeded only by what was linked in (declared membership x census for
    library collections, created IDs for local ones)."""

    def __init__(self, items=()):
        self._items = list(items)

    def link(self, item):
        if item.name not in [i.name for i in self._items]:
            self._items.append(item)

    def unlink(self, item):
        name = item if isinstance(item, str) else item.name
        self._items = [i for i in self._items if i.name != name]

    def get(self, name, default=None):
        for i in self._items:
            if i.name == name:
                return i
        return default

    def keys(self):
        return [i.name for i in self._items]

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._items[key]
        hit = self.get(key)
        if hit is None:
            raise KeyError(key)
        return hit

    def __contains__(self, item):
        name = item if isinstance(item, str) else item.name
        return name in [i.name for i in self._items]

    def __iter__(self):
        return iter(list(self._items))

    def __len__(self):
        return len(self._items)


class FakeCollection(FakeID):
    def __init__(self, name='', bpy_ref=None):
        super().__init__(name)
        self._bpy = bpy_ref
        self.children = FakeLinkList()
        self.objects = FakeLinkList()
        self.instance_offset = FakeVector()
        self._members = []          # seeded linked objects (declared membership x census)
        self._override_names = []   # declared members + layout ancestors to copy on override

    @property
    def all_objects(self):
        members = list(self._members)
        if not members and getattr(self, '_census_members', None):
            # KIT-WIRE-ARROW-LAYER: linked collection with no declared members: its file members, as linked
            # originals (not added to the object registry: name resolution counts stay declared-only)
            if not hasattr(self, '_census_member_objs'):
                self._census_member_objs = []
                for n in self._census_members:
                    o = FakeObject(n)
                    o.library = self.library
                    self._census_member_objs.append(o)
            members = list(self._census_member_objs)
        out, seen = [], set()
        for o in members + list(self.objects):
            if id(o) not in seen:
                seen.add(id(o)); out.append(o)
        for child in self.children:
            for o in child.all_objects:
                if id(o) not in seen:
                    seen.add(id(o)); out.append(o)
        return out

    @property
    def children_recursive(self):
        out = []
        for child in self.children:
            out.append(child)
            out += child.children_recursive
        return out

    def override_hierarchy_create(self, scene, view_layer, do_fully_editable=False):
        """Editable copies of the declared hierarchy (members + layout ancestors)
        that actually exist as linked originals IN THIS COLLECTION'S OWN
        LIBRARY FILE. A declared member absent from its library gets no copy
        -- even when a same-named object was linked from another library, as
        Blender's override of this collection cannot contain it -- so
        local_obj fails naming it (SYS-DRYRUN-CENSUS-2 cross-library shape);
        an ancestor pulled by two hierarchies gets two copies, so local_obj
        fails naming the duplicate (GEN 08:02 shape)."""
        ov = FakeCollection(self.name, self._bpy)
        ov.override_library = types.SimpleNamespace(reference=self, is_system_override=False)
        copies = {}
        if self._bpy is not None:
            reg = self._bpy.data.objects
            own = os.path.abspath(self.library.filepath) \
                if getattr(self, 'library', None) is not None else None

            def own_lib(o):
                return own is not None and o.library is not None \
                    and os.path.abspath(o.library.filepath) == own

            for name in self._override_names:
                for orig in [o for o in reg if o.name == name and own_lib(o)]:
                    cp = FakeObject(name)
                    cp.type = orig.type
                    cp.override_library = types.SimpleNamespace(
                        reference=orig, is_system_override=not do_fully_editable)
                    cp.material_slots = list(orig.material_slots)
                    cp._props = dict(orig._props)
                    cp._child_names = list(getattr(orig, '_child_names', []))
                    if orig.data.shape_keys is not None:
                        sk = FakeID(name + ' shape_keys')
                        sk._resolve_name = name
                        cp.data.shape_keys = sk
                    reg.add(cp)
                    ov._members.append(cp)
                    copies.setdefault(name, []).append(cp)
            for name, cps in copies.items():
                for cp in cps:
                    cp.children_recursive = [
                        (copies.get(n) or [o for o in reg
                                            if o.name == n and own_lib(o)]
                         or [None])[0]
                        for n in cp._child_names]
                    cp.children_recursive = [c for c in cp.children_recursive if c is not None]
            _apply_rig_seed(self._bpy, copies)
        return ov


class FakeMaterial(FakeID):
    def __init__(self, name=''):
        super().__init__(name)
        self.node_tree = FakeNodeTree(name)
        self.use_nodes = True


class FakeRegistry:
    """bpy.data.<kind>: a list, not a dict -- Blender holds a linked original
    and its editable override (and same-named IDs from two libraries) at once,
    and the builder's exactly-once list comprehensions must see every copy.
    Name lookup prefers the local/editable ID, as Blender's does."""

    def __init__(self, kind, factory, bpy_ref):
        self.kind = kind
        self.factory = factory
        self._bpy = bpy_ref
        self._items = []

    def _find(self, name):
        return [i for i in self._items if i.name == name]

    def get(self, name, default=None):
        hits = self._find(name)
        for i in hits:
            if getattr(i, 'library', None) is None:
                return i
        return hits[0] if hits else default

    def add(self, item):
        self._items.append(item)
        if self.kind == 'objects':
            ALL_OBJECTS.append(item)
        return item

    def new(self, name, *args):
        for i in self._find(name):
            if getattr(i, 'library', None) is None:
                return i
        return self.add(self.factory(name, *args))

    def __getitem__(self, name):
        hit = self.get(name)
        if hit is None:
            raise KeyError(name)
        return hit

    def __contains__(self, name):
        return bool(self._find(name))

    def __iter__(self):
        return iter(list(self._items))

    def load(self, filepath, check_existing=False):
        if 'load' not in (_bpy_api()['blend_data'].get(self.kind) or {}).get('functions', ()):
            raise AttributeError('bpy.data.%s has no load() in Blender %s' % (self.kind, _bpy_api()['blender']))
        name = os.path.basename(filepath)
        if check_existing:
            for i in self._items:
                if getattr(i, 'filepath', None) == filepath:
                    return i
        item = self.factory(name)
        item.filepath = filepath
        return self.add(item)

    def remove(self, item, do_unlink=False):
        if item in self._items:
            self._items.remove(item)
        else:
            hits = self._find(getattr(item, 'name', item))
            if hits:
                self._items.remove(hits[0])


class _CensusContains:
    """libraries.load src listing: exactly the census names of that file
    (empty when the file cannot be censused -- never yes to everything)."""

    def __init__(self, names=()):
        self._list = list(names)
        self._names = set(self._list)

    def __contains__(self, name):
        return name in self._names

    def __iter__(self):
        return iter(list(self._list))

    def __getitem__(self, key):
        return self._list[key]

    def __len__(self):
        return len(self._list)


def _prepared_look_setup(mat, groups):
    """Model a library material's prepared look exposure (the asset-session
    obligation kit/build_unit.ensure_look_input reads back): scalar input =
    Math ADD(Attribute View Layer prop, rest); colour input = one such ADD
    per animated component into a Combine Color. Arrow-only materials
    (sheen/honey heads) have no layout user, so seed() never seeds them;
    they arrive through libraries.load in L2c and a bare FakeSocket reads
    as one scalar Attribute, which L5_look rightly refuses for a colour
    group (U3-SHEEN-HEAD-EXPOSE / U3-LOOK-HONEY-EXPOSE, Dec 26: the real
    u3_props library already carries the per-component Combine Color,
    probe-verified in Blender; the census cannot read node trees, so like
    the scalar seeding in seed() this models the obligation, and the GEN
    session's ensure_look_input read-back is the real evidence)."""
    def add_node(prop):
        ad = FakeNode('Look add | ' + prop, 'ShaderNodeMath')
        ad.operation = 'ADD'
        attr = types.SimpleNamespace(
            bl_idname='ShaderNodeAttribute', attribute_type='VIEW_LAYER',
            attribute_name=prop, type='ATTRIBUTE')
        ad.inputs[0].is_linked = True
        ad.inputs[0].links = [types.SimpleNamespace(from_node=attr)]
        ad.inputs[1].is_linked = False
        ad.inputs[1].links = []
        ad.inputs[1].default_value = 0.25
        return ad
    for (node, inp), group in sorted(groups.items()):
        sock = mat.node_tree.nodes[node].inputs[inp]
        if set(group) == {0}:
            ad = add_node(group[0]['prop'])
            sock.is_linked = True
            sock.links = [types.SimpleNamespace(from_node=ad)]
        else:
            comb = mat.node_tree.nodes.new('ShaderNodeCombineColor')
            comb.name = 'Look colour | %s|%d' % (node, inp)
            for idx in range(3):
                if idx in group:
                    ad = add_node(group[idx]['prop'])
                    comb.inputs[idx].is_linked = True
                    comb.inputs[idx].links = [
                        types.SimpleNamespace(from_node=ad)]
                else:
                    comb.inputs[idx].is_linked = False
                    comb.inputs[idx].links = []
            sock.is_linked = True
            sock.links = [types.SimpleNamespace(from_node=comb)]


class _LibrariesLoad:
    def __init__(self, bpy_ref, path):
        self._bpy = bpy_ref
        self._path = os.path.abspath(os.path.expanduser(path))
        census, _err = _census_for(bpy_ref, self._path)
        census = census or {}
        self.src = types.SimpleNamespace(
            collections=_CensusContains(census.get('collections') or []),
            objects=_CensusContains(census.get('objects') or []),
            materials=_CensusContains(census.get('materials') or []),
            node_groups=_CensusContains(census.get('node_groups') or []))
        outer = self

        class Dst:
            # dst.<kind> = [names] links exactly those IDs from this file;
            # reading it back resolves only census-held names of this
            # library, never a same-named ID from another file.
            def _get(self, kind):
                if kind == 'collections':
                    # KIT-WIRE-ARROW-LAYER: like Blender, a name the file does not hold links nothing
                    # (was: any name made a collection, hiding e.g. a stale grid.blend missing GridZ_spindle)
                    have = outer.src.collections
                    return [outer._linked(n)
                            for n in getattr(self, '_collections', []) if n in have]
                return [o for o in (outer._linked_id(kind, n)
                                    for n in getattr(self, '_' + kind, []))
                        if o is not None]

            def _set(self, kind, names):
                setattr(self, '_' + kind, list(names))

            collections = property(lambda s: s._get('collections'),
                                   lambda s, v: s._set('collections', v))
            objects = property(lambda s: s._get('objects'),
                               lambda s, v: s._set('objects', v))
            materials = property(lambda s: s._get('materials'),
                                 lambda s, v: s._set('materials', v))
            node_groups = property(lambda s: s._get('node_groups'),
                                   lambda s, v: s._set('node_groups', v))

        self.dst = Dst()

    def _linked(self, name):
        for c in self._bpy.data.collections:
            if c.name == name and c.library is not None \
                    and os.path.abspath(c.library.filepath) == self._path:
                return c
        coll = FakeCollection(name, self._bpy)
        coll.library = types.SimpleNamespace(filepath=self._path)
        state = getattr(self._bpy, '_census_state', {}) or {}
        decl = (state.get('collections') or {}).get((self._path, name)) or {}
        coll._override_names = list(decl.get('override_names') or [])
        # KIT-WIRE-ARROW-LAYER: membership the file really has (blend_census), for all_objects when the spec
        # declares no members for this collection (e.g. kit grid asset); declared membership still wins.
        census, _err = _census_for(self._bpy, self._path)
        coll._census_members = list(((census or {}).get('collection_members') or {}).get(name) or [])
        reg = self._bpy.data.objects
        for member in decl.get('members') or []:
            coll._members += [o for o in reg
                              if o.name == member and o.library is not None
                              and os.path.abspath(o.library.filepath) == self._path]
        self._bpy.data.collections.add(coll)
        return coll

    def _linked_id(self, kind, name):
        census, _err = _census_for(self._bpy, self._path)
        if name not in ((census or {}).get(kind) or []):
            return None  # not in this file's census: linking brings nothing
        reg = getattr(self._bpy.data, kind)
        for o in reg:
            if o.name == name and o.library is not None \
                    and os.path.abspath(o.library.filepath) == self._path:
                return o
        item = reg.factory(name)
        item.library = types.SimpleNamespace(filepath=self._path)
        if kind == 'materials':
            state = getattr(self._bpy, '_census_state', {}) or {}
            groups = {(node, inp): g for (owner, node, inp), g
                      in (state.get('look_groups') or {}).items()
                      if owner == name}
            if groups:
                _prepared_look_setup(item, groups)
        if kind == 'node_groups':
            # KIT-WIRE-ARROW-LAYER: interface sockets the file really has (blend_census), so setting modifier
            # inputs by identifier checks real names (grid_asset.place); a socket the file lacks refuses.
            for sock in (census or {}).get('node_group_sockets', {}).get(name, []):
                item.interface.items_tree.append(types.SimpleNamespace(
                    name=sock['name'], in_out=sock['in_out'], socket_type=sock['socket_type'],
                    identifier=sock['identifier'], default_value=0.0))
        return reg.add(item)

    def __enter__(self):
        return self.src, self.dst

    def __exit__(self, *exc):
        # KIT-WIRE-ARROW-LAYER: real Blender links every name assigned to dst when the `with` block exits, whether or
        # not the caller reads dst back (grid_asset.link_asset never does). Materialise them here, so a name the file
        # lacks stays unlinked and the caller's own check fails by name, as it would in Blender.
        if exc[0] is None:
            for kind in ('collections', 'objects', 'materials', 'node_groups'):
                if hasattr(self.dst, '_' + kind):
                    self.dst._get(kind)
        return False


class FakeViewLayers:
    """scene.view_layers: created local layers, subscript by index or name,
    list()/remove() as fades.strip_old_dissolve uses them."""

    def __init__(self):
        vl = FakeID('ViewLayer')
        vl.update = lambda: None
        self._items = [vl]

    def new(self, name):
        vl = FakeID(name)
        vl.update = lambda: None
        self._items.append(vl)
        return vl

    def remove(self, vl):
        self._items.remove(vl)

    def get(self, name, default=None):
        for vl in self._items:
            if vl.name == name:
                return vl
        return default

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._items[key]
        hit = self.get(key)
        if hit is None:
            raise KeyError(key)
        return hit

    def __contains__(self, item):
        name = item if isinstance(item, str) else item.name
        return name in [vl.name for vl in self._items]

    def __iter__(self):
        return iter(list(self._items))

    def __len__(self):
        return len(self._items)


class FakeScene(FakeID):
    def __init__(self, name='Scene'):
        super().__init__(name)
        self.collection = FakeCollection('Scene Collection')
        self.view_layers = FakeViewLayers()
        self.view_settings = types.SimpleNamespace(look='', exposure=0.0, gamma=1.0,
                                                   view_transform='Standard')
        self.render = types.SimpleNamespace()
        self.cycles = types.SimpleNamespace()
        self.camera = None
        self.world = None
        self.frame_start = 1
        self.frame_end = 1
        self.timeline_markers = types.SimpleNamespace(new=lambda name, frame=0: None)
        self.sequence_editor = None

    @property
    def objects(self):
        """Every object in the scene: linked-in collection members (census
        seeded) plus created/linked locals, through the scene collection
        tree -- never every census object of every library."""
        return FakeLinkList(self.collection.all_objects)

    def sequence_editor_create(self):
        self.sequence_editor = types.SimpleNamespace(
            sequences=types.SimpleNamespace(
                new_sound=lambda name, src, channel, start: types.SimpleNamespace(
                    name=name, volume=1.0)))
        return self.sequence_editor

    def frame_set(self, f):
        pass


_BPY_API = []


def _bpy_api():
    """Slice of Blender's real RNA (kit/bpy_api_4_3.json, written by kit/gen_bpy_api.py inside Blender
    4.3.2 --factory-startup): registries + their RNA functions, owners of ID-collection attributes,
    obdata types with material slots. The scanner classifies against it; missing/malformed fails closed."""
    if not _BPY_API:
        api = json.load(open(os.path.join(KIT, 'bpy_api_4_3.json')))
        for k in ('blender', 'blend_data', 'coll_owners', 'obdata_types'):
            if not api.get(k):
                raise RuntimeError('bpy_api_4_3.json: missing %s' % k)
        _BPY_API.append(api)
    return _BPY_API[0]


class FakeSlots(list):
    """obdata.materials (IDMaterials): a slot list -- append/pop/clear, no name lookup."""


def make_bpy():
    bpy = types.ModuleType('bpy')
    data = types.SimpleNamespace()
    bpy.data = data
    data.objects = FakeRegistry('objects', lambda name, d=None: FakeObject(name, d), bpy)
    data.collections = FakeRegistry('collections', lambda name: FakeCollection(name, bpy), bpy)
    data.materials = FakeRegistry('materials', lambda name: FakeMaterial(name), bpy)
    data.worlds = FakeRegistry('worlds', lambda name: FakeMaterial(name), bpy)
    data.actions = FakeRegistry('actions', lambda name: FakeAction(name), bpy)
    data.cameras = FakeRegistry('cameras', lambda name: FakeDataBlock(name), bpy)
    data.curves = FakeRegistry('curves', lambda name, *a: FakeDataBlock(name), bpy)
    data.node_groups = FakeRegistry('node_groups', lambda name, t=None: _node_group(name), bpy)
    data.libraries = types.SimpleNamespace(load=lambda path, link=True: _LibrariesLoad(bpy, path))
    # every other real Blender registry (bpy_api): created/loaded-local only, never census-seeded;
    # a misspelt registry does not exist here either
    for attr in _bpy_api()['blend_data']:
        if not hasattr(data, attr):
            setattr(data, attr, FakeRegistry(attr, lambda name, *a: FakeDataBlock(name), bpy))
    scene = FakeScene()
    bpy.context = types.SimpleNamespace(scene=scene,
                                        view_layer=scene.view_layers[0])
    bpy.ops = types.SimpleNamespace(
        wm=types.SimpleNamespace(read_factory_settings=lambda use_empty=True: None,
                                 save_as_mainfile=lambda **kw: None))
    bpy.path = types.SimpleNamespace(abspath=lambda p: os.path.abspath(p))
    bpy._scene = scene
    bpy._census_state = {}
    return bpy


def _node_group(name):
    items = []

    def new_socket(nm, in_out='INPUT', socket_type=''):
        item = types.SimpleNamespace(name=nm, in_out=in_out, socket_type=socket_type,
                                     identifier='dry_' + nm.lower().replace(' ', '_'),
                                     default_value=0.0)
        items.append(item)
        return item

    group = FakeID(name)
    group.interface = types.SimpleNamespace(items_tree=items, new_socket=new_socket)
    group.nodes = FakeNodes()
    group.links = types.SimpleNamespace(new=lambda a, b: None, remove=lambda link: None)
    return group


def make_mathutils():
    mu = types.ModuleType('mathutils')
    mu.Matrix = FakeMatrix
    mu.Vector = FakeVector
    mu.Euler = tuple
    mu.Quaternion = tuple
    return mu


# ------------------------------------------------------------------ census seeding
_CENSUS_CACHE = {}


def _census_file(path):
    """blend_census.census(path), cached by (path, mtime, size); (census, error)."""
    try:
        st = os.stat(path)
        key = (path, st.st_mtime_ns, st.st_size)
    except OSError as e:
        return None, 'library file missing: %s (%s)' % (path, e)
    if key not in _CENSUS_CACHE:
        import blend_census
        try:
            _CENSUS_CACHE[key] = (blend_census.census(path), None)
        except Exception as e:
            _CENSUS_CACHE[key] = (None, str(e))
    return _CENSUS_CACHE[key]


def _census_for(bpy, path):
    """Census for a library path the builder links: the seeded census for a
    spec-declared library (override-aware), else the file's own census."""
    state = getattr(bpy, '_census_state', {}) or {}
    hit = (state.get('by_path') or {}).get(path)
    if hit is not None:
        return hit
    return _census_file(path)


def _load(spec_dir, name):
    path = os.path.join(spec_dir, name + '.json')
    if not os.path.exists(path):
        return {}
    try:
        return json.load(open(path))
    except Exception:
        return {}


def _root_path(p):
    return os.path.abspath(p) if os.path.isabs(p) else os.path.join(ROOT, p)


def _validate_census_override(role, census):
    if not isinstance(census, dict):
        raise ValueError('dryrun census override %r is not an object: %r'
                         % (role, census))
    for kind in ('objects', 'materials', 'collections'):
        v = census.get(kind)
        if not isinstance(v, list) or not all(isinstance(n, str) for n in v):
            raise ValueError('dryrun census override %r %s is not a name list: %r'
                             % (role, kind, v))
    return census


def _ancestors(layout, members):
    out, seen = [], set(members)
    for m in members:
        x = (layout.get(m) or {}).get('parent')
        while x and x not in seen:
            seen.add(x)
            out.append(x)
            x = (layout.get(x) or {}).get('parent')
    return out


def _apply_rig_seed(bpy, copies):
    """Pencil-rig library state (driver + Follow Path) on the editable copies,
    seeded only when the rig objects resolved through the census."""
    state = getattr(bpy, '_census_state', {}) or {}
    rig = state.get('rig')
    if not rig:
        return
    stroke = (copies.get(rig.get('stroke')) or [None])[0]
    pen = (copies.get(rig.get('pencil')) or [None])[0]
    if stroke is None or pen is None:
        return
    ad = stroke.data.animation_data_create()
    drv = FakeFCurve('bevel_factor_end', 0)
    var = drv.driver.variables.new()
    var.targets[0].id = stroke
    ad.drivers = [drv]
    draw = rig.get('draw') or {}
    if draw.get('prop'):
        stroke[draw['prop']] = 0.0
    c = pen.constraints.new('FOLLOW_PATH')
    c.target = stroke


def seed(bpy, spec_dir, censuses_override=None):
    """Seed the fake scene from the census of the real libraries the builder
    links (SYS-DRYRUN-CENSUS). Membership is declared by the spec (the census
    counts IDs, not collection contents); existence and count of every object,
    material and collection come from the census, so a declared name the
    library does not hold fails at the builder's own lookup, by name.
    Tolerant about spec SHAPE (.get): seeding is not the check -- if a spec
    key is missing, the builder's own dereference must be what raises.
    censuses_override: {role: census} replacing a role's census (selftest
    known-bads: the pre-fix library shapes). Returns the census summary."""
    layout = (_load(spec_dir, 'layout').get('objects') or {})
    sets = _load(spec_dir, 'sets')
    assets = _load(spec_dir, 'assets')
    anim = _load(spec_dir, 'anim')
    look = _load(spec_dir, 'look')
    drig = _load(spec_dir, 'dictionary_rig')
    # KIT-SETS-OPTIONAL-2: malformed set containers refuse by name here,
    # not as an unnamed AttributeError deeper in seeding.
    if sets.get('library') is not None \
            and not isinstance(sets.get('library'), dict):
        raise ValueError('sets.library must be an object {path, '
                         'collection} or null: %r' % (sets.get('library'),))
    set_groups = sets.get('groups')
    if set_groups is None:
        set_groups = {}
    if not isinstance(set_groups, dict):
        raise ValueError('sets.groups missing or not an object: %r'
                         % (set_groups,))
    rigged = set_groups.get('rigged_assets')
    if rigged is None:
        rigged = {}
    if not isinstance(rigged, dict):
        raise ValueError('sets.groups.rigged_assets missing or not an '
                         'object: %r' % (rigged,))
    if set_groups.get('rigid_movers') is not None \
            and not isinstance(set_groups.get('rigid_movers'), dict):
        raise ValueError('sets.groups.rigid_movers missing or not an '
                         'object: %r' % (set_groups.get('rigid_movers'),))
    dw = None
    try:
        import check_expect as _X
        dw = _X.desk_words_plan(assets)
    except Exception:
        dw = None
    roles = {}
    lib = sets.get('library') or {}
    if isinstance(lib.get('path'), str) and lib['path']:
        roles['sets'] = _root_path(lib['path'])
    if isinstance(assets.get('library'), str) and assets['library']:
        roles['assets'] = _root_path(assets['library'])
    if rigged and isinstance(drig.get('asset'), str) and drig['asset']:
        roles['dictionary'] = _root_path(drig['asset'])
    if dw and isinstance(dw.get('library'), str) and dw['library']:
        roles['desk_words'] = _root_path(dw['library'])
    overrides = dict(censuses_override or {})
    for role in overrides:
        if role not in roles:
            raise ValueError('dryrun census override for undeclared library '
                             'role %r (declared %s)' % (role, sorted(roles)))
        _validate_census_override(role, overrides[role])
    censuses, summary = {}, {}
    for role, path in roles.items():
        if role in overrides:
            censuses[role] = (overrides[role], None)
        else:
            censuses[role] = _census_file(path)
        census, err = censuses[role]
        summary[role] = dict(path=os.path.relpath(path, ROOT),
                             objects=len((census or {}).get('objects') or []),
                             materials=len((census or {}).get('materials') or []),
                             collections=len((census or {}).get('collections') or []),
                             error=err)
    # declared collection membership (spec) x census existence (library)
    collections = {}

    def declare(role, coll_name, members, override=False, override_names=()):
        if role not in roles or not isinstance(coll_name, str) or not coll_name:
            return
        members = [m for m in (members or []) if isinstance(m, str) and m]
        key = (roles[role], coll_name)
        decl = collections.setdefault(key, dict(members=[], override_names=[]))
        for m in members:
            if m not in decl['members']:
                decl['members'].append(m)
        names = (members + _ancestors(layout, members)) if override else []
        for m in names + list(override_names):
            if m not in decl['override_names']:
                decl['override_names'].append(m)

    # Presence-keyed static-set members: L1 overrides the set hierarchy, so
    # exactly those members get editable copies (spec_eval derivation).
    import spec_eval as _E
    _hide_name = None
    try:
        _hide_name = _E.hide_layer_name(spec_dir)
    except Exception:
        _hide_name = None
    _static_carriers = _E.static_hide_carriers(
        _load(spec_dir, _hide_name) if _hide_name else None, layout)
    declare('sets', lib.get('collection'),
            [n for n, o in layout.items() if (o or {}).get('group') == 'static_set'],
            override_names=_static_carriers)
    for v in (set_groups.get('rigid_movers') or {}).values():
        if isinstance(v, dict):
            cname = v.get('collection')
            if not cname and isinstance(v.get('how'), str) and "'" in v['how']:
                cname = v['how'].split("'")[1]
            declare('sets', cname, v.get('members'))
    for v in rigged.values():
        if isinstance(v, dict):
            members = list(v.get('members') or [])
            if isinstance(drig.get('control_object'), str):
                members.append(drig['control_object'])
            declare('dictionary', v.get('collection', 'Dictionary'),
                    members, override=True)
    groups = assets.get('groups') or {}
    for v in groups.values():
        if isinstance(v, dict):
            declare('assets', v.get('collection'), v.get('members'),
                    override=bool(v.get('animated')))
    root = assets.get('animated_root')
    if isinstance(root, dict) and isinstance(root.get('groups'), list):
        members = []
        for g in root['groups']:
            v = groups.get(g)
            if isinstance(v, dict):
                members += [m for m in v.get('members') or [] if m not in members]
        declare('assets', root.get('collection'), members, override=True)
    if dw:
        for v in (dw.get('words') or {}).values():
            if isinstance(v, dict):
                declare('desk_words', v.get('collection'),
                        [v.get('root')] + list(v.get('parts') or []))
    state = dict(by_path={roles[r]: censuses[r] for r in roles},
                 collections=collections, rig=None)
    bpy._census_state = state

    children = {}
    for n, o in layout.items():
        p = (o or {}).get('parent')
        if isinstance(p, str):
            children.setdefault(p, []).append(n)

    def descendants(name, seen=None):
        out, seen = [], seen or set()
        for c in children.get(name) or []:
            if c not in seen:
                seen.add(c)
                out.append(c)
                out += descendants(c, seen)
        return out

    # objects: only the IDs linking actually brings in -- declared collection
    # members + their layout ancestors, per role, gated by that role's census
    # (count included). Every other census object stays out of bpy.data: an
    # unlinked collection's object, or a same-named object in another
    # library, must not answer a lookup (SYS-DRYRUN-CENSUS-2).
    declared = {}
    for (path, _coll), decl in collections.items():
        names = declared.setdefault(path, [])
        for n in decl['members'] + decl['override_names']:
            if n not in names:
                names.append(n)
    seeded_objects = {}
    for role, path in roles.items():
        census, _err = censuses[role]
        census_names = list((census or {}).get('objects') or [])
        for name in declared.get(path) or []:
            for _ in range(census_names.count(name)):
                ob = FakeObject(name)
                ob.library = types.SimpleNamespace(filepath=path)
                ob.type = (layout.get(name) or {}).get('type') or 'MESH'
                ob._child_names = descendants(name)
                bpy.data.objects.add(ob)
                seeded_objects.setdefault((role, name), []).append(ob)
    # fade sz_fade on the linked originals (U2-FADE-DRIVER-INVALID): the census counts IDs and cannot read
    # custom properties yet, so the spec's fade declaration seeds the asset-session obligation
    # (kit/fades.ensure_fade_property) like declared membership; the build session's reference assert and
    # the extraction proof are the real evidence. A fade name absent from the census seeds nothing and the
    # builder's own lookup fails by name.
    fades_spec = _load(spec_dir, 'fades')
    fade_names = set()
    for g in (fades_spec.get('groups') or []):
        if isinstance(g, dict):
            if isinstance(g.get('control'), str):
                fade_names.add(g['control'])
            if isinstance(g.get('members'), list):
                fade_names.update(n for n in g['members'] if isinstance(n, str))
            elif g.get('members') == 'children_recursive':
                fade_names.update(descendants(g.get('control')))
    for (_role, name), obs in seeded_objects.items():
        if name in fade_names:
            for ob in obs:
                ob._props.setdefault('sz_fade', 0.0)
    # materials: per declared use, gated by the census of the source library
    import check_expect as X
    seeded_materials = {}

    def seed_material(role, name):
        if (role, name) in seeded_materials or role not in roles:
            return seeded_materials.get((role, name)) or []
        census, _err = censuses[role]
        count = list((census or {}).get('materials') or []).count(name)
        made = []
        for _ in range(count):
            m = FakeMaterial(name)
            m.library = types.SimpleNamespace(filepath=roles[role])
            bpy.data.materials.add(m)
            made.append(m)
        seeded_materials[(role, name)] = made
        return made

    mat_users = {}
    for n, o in layout.items():
        role = X._source_role((o or {}).get('group'), assets)
        for m in (o or {}).get('materials') or []:
            if isinstance(m, str):
                mat_users.setdefault(m, set()).add(role)
                if role in roles:
                    seed_material(role, m)
    owners = {ch.get('owner') for ch in (anim.get('channels') or [])
              + (anim.get('static') or [])
              if isinstance(ch, dict) and ch.get('owner_kind') == 'MATERIAL'}
    owners |= {ch.get('owner') for ch in look.get('params') or []
               if isinstance(ch, dict)}
    dash_mat = None
    for entry in assets.get('procedural') or []:
        if isinstance(entry, dict) and entry.get('spec'):
            p = _root_path(entry['spec'])
            if os.path.exists(p):
                try:
                    dash_mat = json.load(open(p)).get('material')
                except Exception:
                    dash_mat = None
    if isinstance(dash_mat, str):
        owners.add(dash_mat)
    # Arrow/leader materials are declared in arrows.json/leaders.json and
    # linked from the assets library by L2c_link_arrow_materials: that is
    # their declared source, layout user or not (U3-SHEEN-HEAD-EXPOSE).
    arrow_mats = set()
    arrows_spec = _load(spec_dir, 'arrows')
    rows = list(arrows_spec.get('history_axis') or [])
    rows += list((arrows_spec.get('map_arrows') or {}).get('items') or [])
    for row in rows:
        mat = (row or {}).get('material') or {}
        if isinstance(mat, dict):
            for v in (mat.get('shaft'), mat.get('head')):
                arrow_mats.update(v if isinstance(v, list) else [v])
    for row in (_load(spec_dir, 'leaders').get('items') or []) + \
            (_load(spec_dir, 'leaders').get('more_items') or []):
        if isinstance((row or {}).get('material'), str):
            arrow_mats.add(row['material'])
    arrow_mats.discard(None)
    # A user whose group names a library role whose declaration is missing
    # (sets.library deleted) is not sourceless: the builder's own layer
    # fails naming that declaration, and seeding must not pre-empt it.
    sourceless = [name for name in sorted(o for o in owners
                                          if isinstance(o, str) and o)
                  if name not in arrow_mats
                  and not (mat_users.get(name) or set())
                  & {'sets', 'assets', 'dictionary', 'desk_words'}]
    if sourceless:
        # No layout user declares which library this material owner comes
        # through. Seeding it from every census holding the name would let
        # a same-named material in the wrong library answer the builder's
        # exactly-once lookup (SYS-DRYRUN-CENSUS-2), so it seeds nothing:
        # the builder's own lookup fails naming it. Recorded for run_spec,
        # which raises by name if every layer somehow still passes (a
        # skipped/replaced channel) -- seeding itself never pre-empts a
        # builder layer gap (deleted assets.groups must fail at L2).
        state['sourceless_material_owners'] = sourceless
    # material slots on linked originals (copies inherit them on override);
    # a declared material absent from its census leaves an unregistered
    # placeholder slot, so fade/look resolution still fails by name
    for (role, name), obs in seeded_objects.items():
        declared = (layout.get(name) or {}).get('materials') or []
        for ob in obs:
            slots = []
            for mname in declared:
                if not isinstance(mname, str):
                    continue
                made = seeded_materials.get((role, mname)) or []
                if made:
                    slots.append(types.SimpleNamespace(material=made[0]))
                else:
                    ph = FakeMaterial(mname)
                    ph.library = types.SimpleNamespace(filepath=roles[role])
                    slots.append(types.SimpleNamespace(material=ph))
            ob.material_slots = slots
    # anim DATA/SHAPE_KEY library state + static values (values: spec-seeded,
    # out of census scope; owner existence is census-gated above)
    for ch in (anim.get('channels') or []) + (anim.get('static') or []):
        if not isinstance(ch, dict):
            continue
        owner, kind = ch.get('owner'), ch.get('owner_kind')
        if isinstance(owner, str) and kind in ('DATA', 'SHAPE_KEY'):
            for ob in [o for o in bpy.data.objects
                       if o.name == owner and o.library is not None]:
                if kind == 'DATA' and isinstance(ch.get('path'), str):
                    ob['data|%s|%d' % (ch['path'], ch.get('index', 0))] = 0.0
                if kind == 'SHAPE_KEY' and ob.data.shape_keys is None:
                    sk = FakeID(owner + ' shape_keys')
                    sk._resolve_name = owner
                    ob.data.shape_keys = sk
        if 'value' in ch and isinstance(owner, str) \
                and isinstance(ch.get('path'), str):
            VALUES.setdefault((owner, ch['path']), {})[ch.get('index', 0)] = ch['value']
    # look node setups, only on a material that resolved exactly once
    look_groups = {}
    for ch in look.get('params') or []:
        if isinstance(ch, dict) and not ch.get('replaced_by') \
                and isinstance(ch.get('prop'), str):
            node, inp, idx = ch['prop'].rsplit('|', 3)[1:]
            if inp.isdigit() and idx.isdigit():
                look_groups.setdefault((ch.get('owner'), node, int(inp)),
                                       {})[int(idx)] = ch
    for (owner, node, inp), group in look_groups.items():
        hits = [m for m in bpy.data.materials if m.name == owner]
        if len(hits) != 1:
            continue  # L5_look's exactly-once assert names it
        m = hits[0]
        sock = m.node_tree.nodes[node].inputs[inp]
        if set(group) == {0}:
            # scalar look input, library-exposed as Math ADD(Attribute View
            # Layer, rest) (Unit 1 pattern; the exposed prop is the spec's prop)
            ad = FakeNode('Look add | ' + group[0]['prop'], 'ShaderNodeMath')
            ad.operation = 'ADD'
            attr = types.SimpleNamespace(
                bl_idname='ShaderNodeAttribute', attribute_type='VIEW_LAYER',
                attribute_name=group[0]['prop'], type='ATTRIBUTE')
            ad.inputs[0].is_linked = True
            ad.inputs[0].links = [types.SimpleNamespace(from_node=attr)]
            ad.inputs[1].is_linked = False
            ad.inputs[1].links = []
            ad.inputs[1].default_value = 0.25
            sock.is_linked = True
            sock.links = [types.SimpleNamespace(from_node=ad)]
        else:
            # colour look input, unprepared in its library (measured Dec 25
            # 2026: no 'look|' props in unit2-build/assets/u2_props.blend) on
            # an editable material: ensure_look_input builds Attribute+ADD per
            # component into a Combine Color. The seeded material is linked,
            # so model the override the builder keys through as editable.
            m.library = None
            sock.is_linked = False
            sock.links = []
            sock.default_value = [0.9, 0.8, 0.5, 1.0]
    # arrow-only look owners arrive later through libraries.load (L2c);
    # _LibrariesLoad models their prepared exposure from these groups
    state['look_groups'] = look_groups
    # fade materials prepared in their asset session (mix node present);
    # a fade material absent from the census stays an unprepared placeholder
    fades = _load(spec_dir, 'fades')
    if fades:
        import fades as FD
        for g in fades.get('groups') or []:
            if not isinstance(g, dict):
                continue
            members = g.get('members') if isinstance(g.get('members'), list) else []
            for name in members:
                for mname in (layout.get(name) or {}).get('materials') or []:
                    for m in bpy.data.materials:
                        if m.name == mname:
                            m.node_tree.nodes[FD.NODE['mix']]
    # pencil rig library state, applied to the editable copies on override
    for rig in anim.get('rigs') or []:
        if isinstance(rig, dict) and rig.get('spec'):
            p = _root_path(rig['spec'])
            if os.path.exists(p):
                try:
                    state['rig'] = json.load(open(p))
                except Exception:
                    state['rig'] = None
    return summary


# ------------------------------------------------------------------ run
_BUILD_UNIT = None


def _import_builder(bpy):
    global _BUILD_UNIT
    sys.modules['bpy'] = bpy
    sys.modules['mathutils'] = make_mathutils()
    if _BUILD_UNIT is None:
        import build_unit
        _BUILD_UNIT = build_unit
    bu = _BUILD_UNIT
    bu.bpy = bpy
    import asset_place
    asset_place.bpy = bpy
    return bu


def run_spec(spec_dir, censuses_override=None):
    """Run every builder layer against spec_dir, seeded from the real library
    censuses (censuses_override replaces a role's census: selftest known-bads).
    Returns a report dict."""
    global ACCESSED, ALL_OBJECTS
    ACCESSED = set()
    ALL_OBJECTS = []
    VALUES.clear()
    bpy = make_bpy()
    bu = _import_builder(bpy)
    census_summary = seed(bpy, spec_dir, censuses_override)
    sc = bpy._scene
    bu.LOG.clear()

    orig_spec = bu.spec
    orig_json_load = json.load
    orig_log = bu.log

    def tracing_spec(d, n):
        return _wrap(orig_spec(d, n), n)

    def tracing_json_load(fp, *a, **kw):
        name = os.path.basename(getattr(fp, 'name', '') or '<json>')
        return _wrap(orig_json_load(fp, *a, **kw), name[:-5] if name.endswith('.json') else name)

    layers = []
    state = {}

    def run_layer(name, fn):
        bu.spec = tracing_spec
        json.load = tracing_json_load
        bu.log = lambda *a: bu.LOG.append(' '.join(str(x) for x in a))  # record, don't print
        try:
            state[name] = fn()
            layers.append(dict(layer=name, status='ok'))
        except AssertionError as e:
            layers.append(dict(layer=name, status='assert', error=str(e)[:300],
                               where=_where(e)))
        except (KeyError, TypeError, IndexError, ValueError, FileNotFoundError) as e:
            layers.append(dict(layer=name, status='gap', error='%s: %s' % (type(e).__name__, e),
                               key=e.args[0] if isinstance(e, KeyError) and e.args else None,
                               last_path=LAST_PATH[0], where=_where(e)))
        except Exception as e:  # fake limitation or builder bug: named, never hidden
            layers.append(dict(layer=name, status='error', error='%s: %s' % (type(e).__name__, e),
                               where=_where(e)))
        finally:
            bu.spec = orig_spec
            json.load = orig_json_load
            bu.log = orig_log

    d = spec_dir
    run_layer('L0_render', lambda: bu.L0_render(sc, d))
    run_layer('L1_sets', lambda: bu.L1_sets(sc, d))
    so = state.get('L1_sets') or dict(static=None, movers={})
    run_layer('L2_assets', lambda: bu.L2_assets(sc, d))
    run_layer('L3_desk_words', lambda: bu.L3_desk_words(sc, d, so))
    run_layer('L2c_arrows', lambda: bu.L2c_arrows(sc, d))   # KIT-WIRE-ARROW-LAYER: same order as build_unit.main
    run_layer('L4_anim', lambda: bu.L4_anim(sc, d, so, state.get('L2c_arrows')))
    run_layer('L4b_hide', lambda: bu.L4b_hide(sc, d))
    hp = state.get('L4b_hide')
    run_layer('L5_look', lambda: bu.L5_look(sc, d))
    run_layer('L5b_fades', lambda: bu.L5b_fades(sc, d, hp))
    run_layer('L6_camera', lambda: bu.L6_camera(sc, d))
    run_layer('L6b_rigs', lambda: bu.L6b_rigs(sc, d))
    run_layer('L6d_camera_children', lambda: bu.L6d_camera_children(sc, d, state.get('L6_camera'), state.get('L2c_arrows')))  # U3-GEN-BUILD + U3-BEAD-ON-ARROW
    run_layer('L6e_facing', lambda: bu.L6e_facing(sc, d, state.get('L6_camera')))  # KIT-TEXT-FACING
    run_layer('L6c_grid', lambda: bu.L6c_grid(sc, state.get('L2c_arrows'), state.get('L6_camera')))  # KIT-WIRE-ARROW-LAYER
    run_layer('L7_sound', lambda: bu.L7_sound(sc, d))

    first_bad = next((i for i, l in enumerate(layers) if l['status'] != 'ok'), None)
    for i, l in enumerate(layers):
        l['cascade'] = bool(first_bad is not None and i > first_bad and l['status'] != 'ok')
    sourceless = (getattr(bpy, '_census_state', {}) or {}).get(
        'sourceless_material_owners') or []
    if sourceless and first_bad is None:
        raise ValueError('dryrun material owner(s) with no declared source '
                         'library: %s (no layout user in a linked-library '
                         'group; declare the user or the source)'
                         % ', '.join(repr(n) for n in sourceless))
    return dict(spec=spec_dir, ok=all(l['status'] == 'ok' for l in layers), layers=layers,
                accessed=sorted(ACCESSED), log=list(bu.LOG), census=census_summary,
                seed_problems=(['material owner(s) with no declared source '
                                'library: %s' % ', '.join(sourceless)]
                               if sourceless else []))


def _where(e):
    frames = traceback.extract_tb(e.__traceback__)
    return ['%s:%d %s' % (os.path.basename(f.filename), f.lineno, f.name) for f in frames[-3:]]


def print_report(rep):
    print('DRYRUN %s: %s' % (rep['spec'], 'PASS' if rep['ok'] else 'FAIL'))
    for l in rep['layers']:
        if l['status'] == 'ok':
            print('  %-14s ok' % l['layer'])
        else:
            print('  %-14s %s%s: %s  [%s]' % (
                l['layer'], l['status'].upper(), ' (cascade)' if l.get('cascade') else '',
                l.get('error', ''), ' <- '.join(l.get('where', []))))
    print('  spec paths dereferenced: %d' % len(rep['accessed']))
    for role, c in sorted((rep.get('census') or {}).items()):
        print('  census %-10s %s objects=%d materials=%d collections=%d%s'
              % (role, c['path'], c['objects'], c['materials'], c['collections'],
                 ' ERROR %s' % c['error'] if c.get('error') else ''))


# ------------------------------------------------------------------ resolution enumeration
def _builder_modules():
    """Every local kit module build_unit imports, transitively (lazy imports
    included): the builder's real call graph, enumerated from source, never
    a hand list a new import can silently leave (render_preset, which reads
    bpy.data.images, was missing from the old list -- SYS-DRYRUN-CENSUS-2).
    The gate modules main() imports (ci, selftest_checks) are included too:
    a resolution site there is classified or unclassified, never invisible.
    Dynamic imports (importlib) are not followed; no builder module uses one
    to reach bpy (the enumeration below fails closed on getattr shapes)."""
    import ast
    seen, stack = [], ['build_unit']
    while stack:
        mod = stack.pop()
        if mod in seen or not os.path.exists(os.path.join(KIT, mod + '.py')):
            continue
        seen.append(mod)
        tree = ast.parse(open(os.path.join(KIT, mod + '.py')).read())
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name.split('.')[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module \
                    and node.level == 0:
                names = [node.module.split('.')[0]]
            for n in names:
                if n not in seen:
                    stack.append(n)
    return sorted(seen)


def resolution_call_sites(sources=None):
    """Mechanical enumeration of every name-resolution site the builder and
    its kit helpers perform, classified by what seeds it. A site whose shape
    is not in the finite classification is returned UNCLASSIFIED -- the
    selftest fails, so a new resolution path cannot silently bypass the
    census seeding (SYS-DRYRUN-CENSUS claim enumeration).

    Spellings enumerated, not only the canonical bpy.data.<kind>.<method>:
    for-loop and comprehension iteration, list()/sorted()/any()/len() and
    the other iterator builtins over a registry, `in` and subscript,
    registry aliases (data = bpy.data; objs = bpy.data.objects; alias of
    alias), getattr(bpy.data, 'objects') and computed getattr on bpy/data/
    context (unclassified), aliased resolution helpers (lo = local_obj,
    lo = bu.local_obj, lo = getattr(bu, 'local_obj'),
    lo = partial(bu.local_obj)), wrapper functions returning bpy.data
    (rigs.bpy_data), and every bpy.data / bpy.context attribute the
    classification does not name (bpy.context.view_layer.objects is
    UNCLASSIFIED: nothing seeds it). ID-collection attributes
    (.objects/.materials/.collections/.view_layers/.all_objects/
    .children_recursive/.children) on ANY receiver -- scene, collection,
    object, library-load src/dst, view layer, unknown -- each carry a
    site classified by what seeds that receiver (scene = seeded linked-in
    + created via the scene collection; collection = declared membership
    x census + linked/created; src = census listing; dst = census-linked;
    object children = override/created hierarchy) or UNCLASSIFIED when
    the receiver kind is unknown or the attribute is not that receiver's
    (scene.materials, collection.view_layers, ...). Receiver kind is
    tracked by provenance (parameter names, assignments from
    link_collection/hide_carrier/registry new/get, .collection /
    .instance_collection, libraries.load src/dst, loop variables over a
    classified collection); conflicting provenance is unknown, fail
    closed. Any maximal bpy/data/context/registry/ID-collection/helper
    expression no classified parent consumes is UNCLASSIFIED, so passing
    a registry to an unknown function or returning it bare cannot escape.
    sources: {filename: source text} replaces the builder modules
    (selftest synthetic shapes)."""
    import ast
    named = {'local_obj': 'editable object (census + override/created)',
             'hide_carrier': 'editable object (census + override/created)',
             'controls': 'dictionary override copies (census)',
             'link_collection': 'collection (census)',
             'link_static_set': 'collection (census)',
             'instance_rigid': 'collection (census)',
             'override_rigged': 'collection (census)'}
    registry = {('objects', 'get'): 'object registry (census + created)',
                ('objects', 'getitem'): 'object registry (census + created)',
                ('objects', 'iter'): 'object registry (census + created)',
                ('objects', 'contains'): 'object registry (census + created)',
                ('objects', 'new'): 'created local',
                ('objects', 'remove'): 'created local',
                ('materials', 'get'): 'material registry (census)',
                ('materials', 'iter'): 'material registry (census)',
                ('materials', 'new'): 'created local',
                ('collections', 'iter'): 'collection registry (census + created)',
                ('collections', 'new'): 'created local',
                ('worlds', 'get'): 'created local (builder makes the world)',
                ('worlds', 'new'): 'created local (builder makes the world)',
                ('actions', 'new'): 'created local',
                ('cameras', 'new'): 'created local',
                ('curves', 'new'): 'created local',
                ('node_groups', 'get'): 'created local (ink-dash group)',
                ('node_groups', 'getitem'): 'created local (ink-dash group)',
                ('node_groups', 'contains'): 'created local (ink-dash group)',
                ('node_groups', 'new'): 'created local',
                ('libraries', 'load'): 'library listing (census)',
                ('images', 'load'): 'image file load (spec path, not census)',
                ('images', 'remove'): 'image file load (spec path, not census)'}
    iterators = {'list', 'tuple', 'set', 'frozenset', 'sorted', 'reversed',
                 'iter', 'len', 'any', 'all', 'enumerate', 'zip', 'min',
                 'max', 'sum'}
    # ID-collection attributes on any receiver (SYS-DRYRUN-CENSUS-3):
    # valid (receiver kind -> attributes) and what seeds each; anything
    # else -- unknown receiver, wrong attribute for the kind -- is
    # UNCLASSIFIED, never silently absent.
    id_attrs = {'objects', 'materials', 'collections', 'view_layers',
                'all_objects', 'children_recursive', 'children'}
    id_valid = {'scene': {'objects', 'view_layers'},
                'collection': {'objects', 'all_objects',
                               'children_recursive', 'children'},
                'object': {'children_recursive', 'children'},
                'library_src': {'objects', 'materials', 'collections'},
                'library_dst': {'objects', 'materials', 'collections'}}
    id_cls = {
        ('scene', 'objects'):
            'scene objects (seeded linked-in + created, scene collection)',
        ('scene', 'view_layers'): 'scene view layers (created local)',
        ('collection', 'objects'):
            'collection objects (declared membership x census + linked/created)',
        ('collection', 'all_objects'):
            'collection members (declared membership x census)',
        ('collection', 'children_recursive'):
            'collection members (declared membership x census)',
        ('collection', 'children'):
            'child collections (declared membership x census + created)',
        ('object', 'children_recursive'):
            'object children (override/created hierarchy, own library)',
        ('object', 'children'):
            'object children (override/created hierarchy, own library)',
        ('library_src', 'objects'): 'library listing (census)',
        ('library_src', 'materials'): 'library listing (census)',
        ('library_src', 'collections'): 'library listing (census)',
        ('library_dst', 'objects'): 'library dst objects (census-linked)',
        ('library_dst', 'materials'): 'library dst materials (census-linked)',
        ('library_dst', 'collections'):
            'library dst collections (census-linked)'}
    id_element = {'objects': 'object', 'all_objects': 'object',
                  'children_recursive': None, 'children': None,
                  'materials': 'material', 'collections': 'collection',
                  'view_layers': 'view_layer'}
    helper_returns = {'link_collection': 'collection',
                      'link_static_set': 'collection',
                      'override_rigged': 'collection',
                      'instance_rigid': 'object', 'controls': 'object',
                      'local_obj': 'object', 'hide_carrier': 'object'}
    _prop_coll = {'get', 'keys', 'values', 'items', 'find', 'index',
                  'count', 'foreach_get', 'foreach_set'}
    id_method_valid = {
        ('scene', 'objects'): _prop_coll,
        ('scene', 'view_layers'): _prop_coll | {'new', 'remove'},
        ('collection', 'objects'): _prop_coll | {'link', 'unlink'},
        ('collection', 'children'): _prop_coll | {'link', 'unlink'},
        ('collection', 'all_objects'): {'index', 'count'},
        ('collection', 'children_recursive'): {'index', 'count'},
        ('object', 'children_recursive'): {'index', 'count'},
        ('object', 'children'): {'index', 'count'},
        ('library_src', 'objects'): {'index', 'count'},
        ('library_src', 'materials'): {'index', 'count'},
        ('library_src', 'collections'): {'index', 'count'},
        ('library_dst', 'objects'): {'index', 'count'},
        ('library_dst', 'materials'): {'index', 'count'},
        ('library_dst', 'collections'): {'index', 'count'}}

    api = _bpy_api()
    # obdata (Mesh/Curve/... per RNA): material SLOT list, not a name registry
    _slot_fns = set()
    for st in api['obdata_types']:
        _slot_fns |= set((api['coll_owners']['materials'].get(st) or {}).get('functions', ()))
    for _a, _r in api['blend_data'].items():
        if _r['type'] in api['obdata_types']:
            id_element.setdefault(_a, 'obdata')
    id_valid['obdata'] = {'materials'}
    id_cls[('obdata', 'materials')] = ('obdata material slots (%s IDMaterials: slot list, no name '
                                       'lookup)' % '/'.join(api['obdata_types']))
    id_method_valid[('obdata', 'materials')] = _prop_coll | _slot_fns
    id_valid['layer_collection'] = {'children'}
    id_cls[('layer_collection', 'children')] = ('view-layer collection tree (LayerCollection.children '
                                                'mirrors scene collections, no name lookup)')
    id_method_valid[('layer_collection', 'children')] = _prop_coll
    # RNA owner -> receiver kind, for an attribute only ONE kind owns (all_objects: Collection only);
    # libraries.load src/dst are not RNA and are tracked by provenance, so only attrs bpy_lib lacks
    _owner_kind = {'Collection': 'collection', 'Scene': 'scene', 'Object': 'object',
                   'LayerCollection': 'layer_collection'}
    _owner_kind.update({t: 'obdata' for t in api['obdata_types']})
    unique_owner = {}
    for _a, _owners in api['coll_owners'].items():
        _k = {_owner_kind.get(o) for o in _owners}
        if len(_k) == 1 and None not in _k and _a not in ('objects', 'materials', 'collections'):
            unique_owner[_a] = _k.pop()

    def idcoll_cls(kind, attr):
        if attr in id_valid.get(kind, ()):
            return id_cls[(kind, attr)]
        return 'UNCLASSIFIED %s.%s receiver' % (kind, attr)
    if sources is None:
        sources = {m + '.py': open(os.path.join(KIT, m + '.py')).read()
                   for m in _builder_modules()}
    # every function each scanned module defines, with its positional/keyword parameter names:
    # handing bpy to one whose matching parameter is literally `bpy` keeps every lookup inside the
    # callee scanned (its `bpy` is the default alias); any other callee is an escape
    func_params = {}
    for fname in sources:
        mod = fname[:-3] if fname.endswith('.py') else fname
        for fn in ast.walk(ast.parse(sources[fname])):
            if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = fn.args
                func_params.setdefault(mod, {}).setdefault(fn.name, []).append(
                    ([x.arg for x in list(a.posonlyargs) + list(a.args)],
                     {x.arg for x in list(a.posonlyargs) + list(a.args) + list(a.kwonlyargs)}))
    sites = []
    for fname in sorted(sources):
        tree = ast.parse(sources[fname])
        this_mod = fname[:-3] if fname.endswith('.py') else fname
        mod_alias, from_func = {}, {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name in func_params:
                        mod_alias[a.asname or a.name] = a.name
            elif isinstance(node, ast.ImportFrom) and node.module in func_params and node.level == 0:
                for a in node.names:
                    from_func[a.asname or a.name] = (node.module, a.name)

        def bpy_handoff(node, call):
            """'<mod>.<fn>' when `node` (bpy) is passed to a scanned kit function whose matching
            parameter is named bpy in EVERY definition of that name; None otherwise."""
            f = call.func
            if isinstance(f, ast.Name):
                mod, fn = from_func.get(f.id, (this_mod, f.id))
            elif isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) \
                    and f.value.id in mod_alias:
                mod, fn = mod_alias[f.value.id], f.attr
            else:
                return None
            defs = func_params.get(mod, {}).get(fn)
            if not defs:
                return None
            for pos, allp in defs:
                if node in call.args:
                    i = call.args.index(node)
                    if any(isinstance(x, ast.Starred) for x in call.args[:i + 1]) \
                            or i >= len(pos) or pos[i] != 'bpy':
                        return None
                else:
                    kw = [k.arg for k in call.keywords if k.value is node]
                    if kw != ['bpy'] or 'bpy' not in allp:
                        return None
            return '%s.%s' % (mod, fn)

        def literal_args(node):
            """getattr(obj, name): `name` is a parameter of the enclosing function, that function is
            used ONLY as a direct call in this module, and every call passes a str literal there that
            bpy_api says is an Object property and not a collection. Returns the literals or None."""
            arg = node.args[1]
            if not isinstance(arg, ast.Name):
                return None
            fn = parents.get(id(node))
            while fn is not None and not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                fn = parents.get(id(fn))
            if fn is None:
                return None
            pos = [a.arg for a in list(fn.args.posonlyargs) + list(fn.args.args)]
            if arg.id not in pos:
                return None
            for sub in ast.walk(fn):    # parameter never reassigned inside
                if isinstance(sub, ast.Name) and sub.id == arg.id \
                        and isinstance(sub.ctx, (ast.Store, ast.Del)):
                    return None
            i, lits, calls = pos.index(arg.id), set(), 0
            oprops = api.get('object_props') or {}
            for fname2, src2 in sources.items():
                for n2 in ast.walk(ast.parse(src2) if fname2 != fname else tree):
                    ref = isinstance(n2, ast.Name) and n2.id == fn.name \
                        or isinstance(n2, ast.Attribute) and n2.attr == fn.name
                    if not ref or isinstance(getattr(n2, 'ctx', None), ast.Store):
                        continue
                    if fname2 != fname:
                        return None     # referenced from another module: callers unproven
                    call = parents.get(id(n2))
                    if not (isinstance(call, ast.Call) and call.func is n2):
                        return None     # passed/stored: callers unproven
                    calls += 1
                    if any(isinstance(x, (ast.Starred,)) for x in call.args) \
                            or any(k.arg is None for k in call.keywords):
                        return None
                    val = call.args[i] if i < len(call.args) else next(
                        (k.value for k in call.keywords if k.arg == arg.id), None)
                    if not (isinstance(val, ast.Constant) and isinstance(val.value, str)):
                        return None
                    if oprops.get(val.value) in (None, 'COLLECTION', 'POINTER'):
                        return None
                    lits.add(val.value)
            return lits if calls else None

        def container_registry_iter(node):
            """want = ((bpy.data.X, ...), ...); for reg, ... in want: ... -- the registry reaches code
            only through for-unpack variables that are themselves only iterated or `in`-tested:
            classified as registry iteration. Any other use of the container or variable -> None."""
            inner = parents.get(id(node))
            if not isinstance(inner, (ast.Tuple, ast.List)):
                return False
            pos = inner.elts.index(node)
            outer = parents.get(id(inner))
            if not isinstance(outer, (ast.Tuple, ast.List)):
                return False
            asg = parents.get(id(outer))
            if not (isinstance(asg, ast.Assign) and asg.value is outer and len(asg.targets) == 1
                    and isinstance(asg.targets[0], ast.Name)):
                return False
            w = asg.targets[0].id
            loops = []
            for n2 in ast.walk(tree):
                if isinstance(n2, ast.Name) and n2.id == w and isinstance(n2.ctx, ast.Load):
                    lp = parents.get(id(n2))
                    if not (isinstance(lp, (ast.For, ast.comprehension)) and lp.iter is n2
                            and isinstance(lp.target, ast.Tuple) and len(lp.target.elts) > pos
                            and isinstance(lp.target.elts[pos], ast.Name)):
                        return False
                    loops.append(lp)
            if not loops:
                return False
            for lp in loops:
                v = lp.target.elts[pos].id
                scope = lp if isinstance(lp, ast.For) else parents.get(id(lp))
                for n3 in ast.walk(scope):
                    if isinstance(n3, ast.Name) and n3.id == v and isinstance(n3.ctx, ast.Load):
                        up = parents.get(id(n3))
                        if isinstance(up, (ast.For, ast.comprehension)) and up.iter is n3:
                            continue
                        if isinstance(up, ast.Compare) and n3 in up.comparators \
                                and all(isinstance(o, (ast.In, ast.NotIn)) for o in up.ops):
                            continue
                        return False
            return True
        parents = {}
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                parents[id(child)] = node
        aliases = {'bpy': ('bpy',)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for a in node.names:
                    if a.name == 'bpy':
                        aliases[a.asname or 'bpy'] = ('bpy',)
            elif isinstance(node, ast.ImportFrom):
                for a in node.names:
                    if node.module == 'bpy' and a.name in ('data', 'context'):
                        aliases[a.asname or a.name] = (a.name,)
                    elif a.name in named:
                        aliases[a.asname or a.name] = ('helper', a.name)
        # receiver provenance: what seeds a scene/collection/object/src/dst
        # variable. Parameter names and libraries.load targets seed it;
        # assignments and loop variables propagate it in the fixpoint
        # below; conflicting kinds become 'unknown' (fail closed).
        provenance = {}
        param_kinds = {'scene': 'scene', 'sc': 'scene',
                       'collection': 'collection', 'coll': 'collection',
                       'col': 'collection', 'parent_coll': 'collection',
                       'ov_coll': 'collection', 'set_coll': 'collection',
                       'src': 'library_src', 'dst': 'library_dst',
                       'ctl': 'object', 'root': 'object', 'obj': 'object',
                       'out_coll': 'collection', 'lc': 'layer_collection'}
        func_kinds = {}

        def set_kind(name, kind):
            if not kind:
                return False
            old = provenance.get(name)
            if old == kind:
                return False
            provenance[name] = kind if old is None else 'unknown'
            return provenance[name] != old

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                args = node.args
                for a in (list(args.posonlyargs) + list(args.args)
                          + list(args.kwonlyargs)
                          + ([args.vararg] if args.vararg else [])
                          + ([args.kwarg] if args.kwarg else [])):
                    if a.arg in param_kinds:
                        set_kind(a.arg, param_kinds[a.arg])
            elif isinstance(node, (ast.With, ast.AsyncWith)):
                for item in node.items:
                    call = item.context_expr
                    if isinstance(call, ast.Call) \
                            and isinstance(call.func, ast.Attribute) \
                            and call.func.attr == 'load' \
                            and isinstance(item.optional_vars, ast.Tuple) \
                            and len(item.optional_vars.elts) == 2:
                        for elt, kind in zip(item.optional_vars.elts,
                                             ('library_src', 'library_dst')):
                            if isinstance(elt, ast.Name):
                                set_kind(elt.id, kind)

        def attr_token(base, attr):
            if base == ('bpy',):
                return {'data': ('data',), 'context': ('context',),
                        'ops': ('ops',), 'path': ('path',)}.get(
                            attr, ('bpy_attr', attr))
            if base == ('data',):
                return ('registry', attr)
            if base == ('context',):
                return {'scene': ('context_scene',),
                        'view_layer': ('view_layer',),
                        'evaluated_depsgraph_get':
                            ('context_method', attr)}.get(
                                attr, ('context_attr', attr))
            if base == ('view_layer',):
                return ('view_layer_method', attr) if attr == 'update' \
                    else ('view_layer_attr', attr)
            if base == ('ops',):
                return ('ops_attr', attr)
            if base == ('ops_attr', 'wm'):
                return ('ops_method', attr) if attr in (
                    'read_factory_settings', 'save_as_mainfile') \
                    else ('ops_attr', 'wm.' + attr)
            if base == ('path',):
                return ('path_method', attr) if attr == 'abspath' \
                    else ('path_attr', attr)
            if base and base[0] == 'registry':
                return ('registry_method', base[1], attr)
            return None

        def expr_kind(node):
            """Receiver kind of an expression, or None if unproven."""
            if isinstance(node, ast.Name):
                if node.id in provenance:
                    return provenance[node.id]
                tok = aliases.get(node.id)
                if tok == ('context_scene',):
                    return 'scene'
                if tok == ('view_layer',):
                    return 'view_layer'
                return param_kinds.get(node.id)
            if isinstance(node, ast.Attribute):
                if node.attr == 'data' and resolve(node.value) is None:
                    return 'obdata'        # Object.data (not bpy.data)
                if node.attr == 'layer_collection':
                    return 'layer_collection'
                if node.attr in ('collection', 'instance_collection'):
                    return 'collection'
                if node.attr == 'scene':
                    return 'scene'
                if node.attr == 'view_layer':
                    return 'view_layer'
                if node.attr in ('parent', 'camera'):
                    return 'object'
                base = resolve(node.value)
                if base == ('context_scene',):
                    return 'scene'
                if base == ('view_layer',):
                    return 'view_layer'
                return None
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Name) and f.id in func_kinds:
                    return func_kinds[f.id]
                if isinstance(f, ast.Attribute) and f.attr in helper_returns:
                    return helper_returns[f.attr]
                if isinstance(f, ast.Name) and f.id in helper_returns:
                    return helper_returns[f.id]
                tok = resolve(f)
                if tok and tok[0] == 'helper':
                    return helper_returns.get(tok[1])
                if tok and tok[0] == 'registry_method' \
                        and tok[2] in ('new', 'get'):
                    return id_element.get(tok[1])
                if isinstance(f, ast.Attribute) and f.attr == 'get':
                    coll = idcoll_token(f.value)
                    if coll:
                        return element_kind(coll)
                return None
            if isinstance(node, ast.Subscript):
                coll = idcoll_token(node.value)
                if coll:
                    return element_kind(coll)
                tok = resolve(node.value)
                if tok and tok[0] == 'registry':
                    return id_element.get(tok[1])
                if isinstance(node.value, ast.Attribute) \
                        and node.value.attr == 'children':
                    return 'collection'
                return None
            if isinstance(node, ast.NamedExpr):
                return expr_kind(node.value)
            if isinstance(node, (ast.BoolOp, ast.IfExp)):
                parts = node.values if isinstance(node, ast.BoolOp) \
                    else [node.body, node.orelse]
                kinds = set()
                for p in parts:
                    if isinstance(p, ast.Constant) and p.value is None:
                        continue
                    kind = expr_kind(p)
                    if kind is None:
                        return None  # an unproven branch can be anything
                    kinds.add(kind)
                return kinds.pop() if len(kinds) == 1 else None
            return None

        def element_kind(coll_tok):
            _tag, kind, attr = coll_tok
            if attr == 'children_recursive':
                return 'collection' if kind == 'collection' else 'object'
            if attr == 'children':
                if kind == 'layer_collection':
                    return 'layer_collection'
                return 'collection' if kind == 'collection' else 'object'
            return id_element.get(attr)

        def idcoll_token(node):
            """('idcoll', receiver kind, attr) for an ID-collection
            attribute/getattr on any receiver; None for bpy.data.<kind>
            (the registry classification owns those)."""
            attr = None
            if isinstance(node, ast.Attribute) and node.attr in id_attrs:
                attr, base_node = node.attr, node.value
            elif isinstance(node, ast.Call) \
                    and isinstance(node.func, ast.Name) \
                    and node.func.id == 'getattr' and len(node.args) >= 2 \
                    and isinstance(node.args[1], ast.Constant) \
                    and node.args[1].value in id_attrs:
                attr, base_node = node.args[1].value, node.args[0]
            elif isinstance(node, ast.Call) \
                    and isinstance(node.func, ast.Attribute) \
                    and node.func.attr == '__getattribute__' \
                    and node.args and isinstance(node.args[0], ast.Constant) \
                    and node.args[0].value in id_attrs:
                attr, base_node = node.args[0].value, node.func.value
            else:
                return None
            if resolve(base_node) in (('data',),):
                return None
            return ('idcoll', expr_kind(base_node) or unique_owner.get(attr, 'unknown'), attr)

        def resolve(node):
            """Token for a bpy/data/context/registry/helper/idcoll
            expression."""
            if isinstance(node, ast.Name):
                if node.id in aliases:
                    return aliases[node.id]
                if node.id in named:
                    return ('helper', node.id)
                return None
            if isinstance(node, ast.Attribute):
                coll = idcoll_token(node)
                if coll:
                    return coll
                base = resolve(node.value)
                if base:
                    return attr_token(base, node.attr)
                if node.attr in named:
                    return ('helper', node.attr)  # bu.local_obj
                return None
            if isinstance(node, ast.Call):
                f = node.func
                coll = idcoll_token(node)
                if coll:
                    return coll
                if isinstance(f, ast.Name) and f.id == 'getattr' \
                        and len(node.args) >= 2:
                    base = resolve(node.args[0])
                    lit = node.args[1].value if isinstance(
                        node.args[1], ast.Constant) \
                        and isinstance(node.args[1].value, str) else None
                    if lit in named:
                        return ('helper', lit)
                    if base:
                        return attr_token(base, lit) if lit is not None \
                            else ('computed_getattr', base)
                    return None
                if (isinstance(f, ast.Name) and f.id == 'partial'
                        or isinstance(f, ast.Attribute)
                        and f.attr == 'partial') and node.args:
                    tok = resolve(node.args[0])
                    if tok and tok[0] == 'helper':
                        return tok
                    return None
                if isinstance(f, ast.Name) and f.id in aliases \
                        and aliases[f.id][0] == 'returns':
                    return aliases[f.id][1]
                if isinstance(f, ast.Attribute) and f.attr in aliases \
                        and aliases[f.attr][0] == 'returns':
                    return aliases[f.attr][1]
            return None

        def _computed_getattr_callable(node):
            """getattr(x, <computed>) or partial(getattr(x, <computed>)):
            could be a resolution helper or ID collection, unprovable --
            calling the result fails closed (a non-callable use, rigs
            getattr(holder, attr) read as a value, stays out of scope)."""
            if isinstance(node, ast.Call) and node.args and (
                    isinstance(node.func, ast.Name)
                    and node.func.id == 'partial'
                    or isinstance(node.func, ast.Attribute)
                    and node.func.attr == 'partial'):
                node = node.args[0]
            return isinstance(node, ast.Call) \
                and isinstance(node.func, ast.Name) \
                and node.func.id == 'getattr' and len(node.args) >= 2 \
                and not (isinstance(node.args[1], ast.Constant)
                         and isinstance(node.args[1].value, str))

        # alias + wrapper + provenance fixpoint: x = bpy.data /
        # objs = data.objects / objs = sc.objects / lo = bu.local_obj /
        # coll = link_collection(...) / for o in sc.objects /
        # def bpy_data(): return bpy.data
        for _ in range(8):
            changed = False
            for node in ast.walk(tree):
                targets, value = [], None
                if isinstance(node, ast.Assign):
                    targets, value = node.targets, node.value
                elif isinstance(node, ast.AnnAssign) and node.value:
                    targets, value = [node.target], node.value
                if value is not None:
                    tok = resolve(value)
                    if tok is None and _computed_getattr_callable(value):
                        tok = ('computed_callable',)
                    if tok and tok[0] in ('bpy', 'data', 'context',
                                          'registry', 'registry_method',
                                          'helper', 'idcoll', 'view_layer',
                                          'context_scene',
                                          'computed_callable'):
                        for t in targets:
                            if isinstance(t, ast.Name) \
                                    and aliases.get(t.id) != tok:
                                aliases[t.id] = tok
                                changed = True
                    kind = expr_kind(value)
                    for t in targets:
                        if isinstance(t, ast.Name) and set_kind(t.id, kind):
                            changed = True
                        if isinstance(t, (ast.Tuple, ast.List)) \
                                and isinstance(value, (ast.Tuple, ast.List)) \
                                and len(t.elts) == len(value.elts):
                            for elt, val in zip(t.elts, value.elts):
                                if not isinstance(elt, ast.Name):
                                    continue
                                vtok = resolve(val)
                                if vtok is None \
                                        and _computed_getattr_callable(val):
                                    vtok = ('computed_callable',)
                                if vtok and vtok[0] in (
                                        'helper', 'idcoll', 'registry',
                                        'computed_callable') \
                                        and aliases.get(elt.id) != vtok:
                                    aliases[elt.id] = vtok
                                    changed = True
                                if set_kind(elt.id, expr_kind(val)):
                                    changed = True
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    rk = set()
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Return):
                            if sub.value is None or isinstance(sub.value, ast.Constant) \
                                    and sub.value.value is None:
                                continue
                            rk.add(expr_kind(sub.value))
                    if len(rk) == 1 and None not in rk \
                            and func_kinds.get(node.name) != next(iter(rk)):
                        func_kinds[node.name] = next(iter(rk))
                        changed = True
                    for sub in ast.walk(node):
                        if isinstance(sub, ast.Return) and sub.value:
                            tok = resolve(sub.value)
                            if tok and tok[0] in ('bpy', 'data', 'context',
                                                  'registry', 'helper',
                                                  'idcoll') \
                                    and aliases.get(node.name) != \
                                    ('returns', tok):
                                aliases[node.name] = ('returns', tok)
                                changed = True
                elif isinstance(node, (ast.For, ast.AsyncFor,
                                       ast.comprehension)):
                    tok = resolve(node.iter)
                    kind = None
                    if tok and tok[0] == 'idcoll':
                        kind = element_kind(tok)
                    elif tok and tok[0] == 'registry':
                        kind = id_element.get(tok[1])
                    if isinstance(node.target, ast.Name) \
                            and set_kind(node.target.id, kind):
                        changed = True
            if not changed:
                break

        consumed = set()

        def site(node, cls, what=None):
            entry = dict(file=fname, line=getattr(node, 'lineno', 0), cls=cls)
            if what:
                entry['what'] = what
            sites.append(entry)
            consumed.add(id(node))

        def registry_cls(tok, how):
            hit = registry.get((tok[1], how))
            if hit:
                return hit
            if how in ('get', 'getitem', 'iter', 'contains'):
                for lk in ('get', 'getitem', 'iter', 'contains'):
                    if (tok[1], lk) in registry and 'census' in registry[(tok[1], lk)]:
                        return registry[(tok[1], lk)]
            rd = api['blend_data'].get(tok[1])
            if rd is None:
                return 'UNCLASSIFIED bpy.data.%s %s (not a Blender %s registry)' % (
                    tok[1], how, api['blender'])
            if how in ('get', 'getitem', 'iter', 'contains'):
                return ('uncensused lookup bpy.data.%s (builder-made/loaded %s only; '
                        'library-linked %s not in census)' % (tok[1], rd['type'], rd['type']))
            if how not in rd['functions']:
                return 'UNCLASSIFIED bpy.data.%s %s (not an RNA function of %s)' % (
                    tok[1], how, rd['type'])
            cls = {'new': 'created local (bpy.data.%s.new)',
                   'new_from_object': 'created local (bpy.data.%s.new_from_object)',
                   'remove': 'created local removal (bpy.data.%s.remove)',
                   'load': 'file load (bpy.data.%s.load: kit/spec path, not census)'}.get(how)
            return cls % tok[1] if cls else \
                'UNCLASSIFIED bpy.data.%s %s (RNA function with no seeding class)' % (tok[1], how)

        for node in ast.walk(tree):
            # every ID-collection attribute occurrence on a non-registry
            # receiver carries its own site, whatever the use (iter, get,
            # subscript, contains, link, assignment, bare pass)
            coll = idcoll_token(node) if isinstance(
                node, (ast.Attribute, ast.Call)) else None
            if coll:
                site(node, idcoll_cls(coll[1], coll[2]), what=coll[2])
            if isinstance(node, ast.Call):
                f, tok = node.func, resolve(node.func)
                if isinstance(f, ast.Name) and f.id == 'getattr' \
                        and len(node.args) >= 2 \
                        and not (isinstance(node.args[1], ast.Constant)
                                 and isinstance(node.args[1].value, str)):
                    kind = expr_kind(node.args[0])
                    lits = literal_args(node) if kind == 'object' else None
                    if lits:
                        site(node, 'object property read (getattr literal from every caller: '
                                   '%s; RNA non-collection)' % ','.join(sorted(lits)))
                    elif kind in id_valid:
                        site(node, 'UNCLASSIFIED computed getattr on %s '
                                   'receiver' % kind)
                if _computed_getattr_callable(f) or (
                        isinstance(f, ast.Call)
                        and _computed_getattr_callable(f)):
                    site(node, 'UNCLASSIFIED computed getattr callable')
                if tok and tok[0] == 'computed_callable':
                    site(node, 'UNCLASSIFIED computed getattr callable')
                if isinstance(f, ast.Attribute):
                    ftok = resolve(f.value)
                    if ftok and ftok[0] == 'idcoll':
                        site(node, idcoll_cls(ftok[1], ftok[2])
                             if f.attr in id_method_valid.get(
                                 (ftok[1], ftok[2]), ()) else
                             'UNCLASSIFIED %s.%s.%s method'
                             % (ftok[1], ftok[2], f.attr), what=ftok[2])
                if tok and tok[0] == 'helper':
                    site(node, named[tok[1]], what=tok[1])
                elif isinstance(f, ast.Attribute) and f.attr in named \
                        and not resolve(f.value):
                    site(node, named[f.attr], what=f.attr)
                elif isinstance(f, ast.Attribute) \
                        and f.attr == 'override_hierarchy_create':
                    site(node, 'override copies (own-library census members '
                               '+ ancestors)')
                elif tok and tok[0] == 'registry_method':
                    site(node, registry_cls(('registry', tok[1]), tok[2]))
                elif tok and tok[0] in ('view_layer_method',
                                        'context_method', 'ops_method',
                                        'path_method'):
                    site(node, 'context/ops/path (no name resolution): %s'
                         % tok[1])
                elif tok and tok[0] in ('bpy_attr', 'context_attr',
                                        'view_layer_attr', 'ops_attr',
                                        'path_attr', 'computed_getattr'):
                    site(node, 'UNCLASSIFIED %s' % (tok,))
                elif isinstance(f, ast.Name) and f.id in iterators:
                    for arg in node.args:
                        atok = resolve(arg)
                        if atok and atok[0] == 'registry':
                            site(node, registry_cls(atok, 'iter'))
                        elif atok and atok[0] == 'idcoll':
                            site(node, idcoll_cls(atok[1], atok[2]),
                                 what=atok[2])
                        elif atok and atok[0] != 'computed_callable':
                            site(node, 'UNCLASSIFIED %s() over %s'
                                 % (f.id, atok))
            elif isinstance(node, ast.Subscript):
                tok = resolve(node.value)
                if tok and tok[0] == 'registry':
                    site(node, registry_cls(tok, 'getitem'))
                elif tok and tok[0] == 'idcoll':
                    site(node, idcoll_cls(tok[1], tok[2]), what=tok[2])
                elif tok and tok[0] not in ('context_scene', 'view_layer',
                                            'computed_callable'):
                    site(node, 'UNCLASSIFIED subscript of %s' % (tok,))
            elif isinstance(node, ast.Compare) and any(
                    isinstance(op, (ast.In, ast.NotIn)) for op in node.ops):
                for comp in node.comparators:
                    tok = resolve(comp)
                    if tok and tok[0] == 'registry':
                        site(node, registry_cls(tok, 'contains'))
                    elif tok and tok[0] == 'idcoll':
                        site(node, idcoll_cls(tok[1], tok[2]), what=tok[2])
                    elif tok and tok[0] != 'computed_callable':
                        site(node, 'UNCLASSIFIED in %s' % (tok,))
            elif isinstance(node, (ast.comprehension, ast.For, ast.AsyncFor)):
                tok = resolve(node.iter)
                if tok and tok[0] == 'registry':
                    site(node, registry_cls(tok, 'iter'))
                elif tok and tok[0] == 'idcoll':
                    site(node, idcoll_cls(tok[1], tok[2]), what=tok[2])
                elif tok and tok[0] != 'computed_callable':
                    site(node, 'UNCLASSIFIED iterate %s' % (tok,))

        # fail-closed sweep: a maximal bpy/data/context/registry/helper
        # expression no classified site, alias assignment, wrapper return,
        # import or property access consumed is UNCLASSIFIED.
        def covered(node):
            while node is not None:
                if id(node) in consumed:
                    return True
                node = parents.get(id(node))
            return False

        for node in ast.walk(tree):
            tok = resolve(node)
            if not tok or covered(node):
                continue
            if isinstance(node, ast.Name) and isinstance(
                    node.ctx, (ast.Store, ast.Del)):
                continue  # assignment target, not a use
            if tok[0] in ('context_scene', 'view_layer'):
                continue  # scene/view layer passed around; its named
                # attributes above are the resolution surface, not the ID
            if tok[0] == 'computed_callable':
                continue  # only calling it is a resolution site (above)
            parent = parents.get(id(node))
            if parent is not None and resolve(parent):
                continue  # subpart of a larger token expression
            if isinstance(parent, ast.Attribute) and parent.value is node \
                    and tok[0] in ('context_scene', 'view_layer'):
                continue  # property of the scene/view layer, not a lookup
            if isinstance(parent, (ast.Assign, ast.AnnAssign)) \
                    and parent.value is node and tok[0] in (
                        'bpy', 'data', 'context', 'registry',
                        'registry_method', 'helper', 'idcoll',
                        'view_layer', 'context_scene'):
                continue  # alias assignment, tracked above
            if isinstance(parent, ast.Return) and tok[0] in (
                    'bpy', 'data', 'context', 'registry', 'helper',
                    'idcoll'):
                continue  # wrapper definition, tracked above
            if tok[0] == 'helper':
                site(node, named[tok[1]], what=tok[1])  # callback pass
                continue
            if tok[0] == 'registry_method':
                site(node, registry_cls(('registry', tok[1]), tok[2]))
                continue
            call = parents.get(id(parent)) if isinstance(parent, ast.keyword) else parent
            if tok == ('bpy',) and isinstance(call, ast.Call) and (
                    node in call.args or any(k.value is node for k in call.keywords)):
                callee = bpy_handoff(node, call)
                if callee:
                    site(node, 'bpy handed to scanned kit function (param bpy): %s' % callee,
                         what='bpy')
                    continue
            if tok[0] == 'registry' and container_registry_iter(node):
                site(node, registry_cls(tok, 'iter'))
                continue
            if tok[0] == 'idcoll':
                # bare ID-collection expression no classified parent
                # consumed (passed to an unknown function, stored, ...)
                site(node, 'UNCLASSIFIED bare %s.%s expression'
                     % (tok[1], tok[2]), what=tok[2])
                continue
            site(node, 'UNCLASSIFIED bare %s expression' % (tok,))
    return sites


# ------------------------------------------------------------------ selftest
def _mutated_copy(spec_dir, mutations):
    """Copy a spec dir to scratch and apply [(file, key_path)] deletions."""
    scratch = os.path.join(ROOT, 'work', 'dryrun-scratch')
    os.makedirs(scratch, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='spec-', dir=scratch)
    dst = os.path.join(tmp, 'spec')
    shutil.copytree(spec_dir, dst, ignore=shutil.ignore_patterns('*.lock'))
    for fname, keys in mutations:
        p = os.path.join(dst, fname)
        data = json.load(open(p))
        node = data
        for k in keys[:-1]:
            node = node[k]
        del node[keys[-1]]
        json.dump(data, open(p, 'w'))
    return tmp, dst


def selftest():
    u1 = os.path.join(ROOT, 'unit1-build', 'spec')
    u2 = os.path.join(ROOT, 'unit2-build', 'spec')
    fails = []

    def check(name, cond, detail=''):
        print('  %-58s %s %s' % (name, 'PASS' if cond else 'FAIL', detail))
        if not cond:
            fails.append(name)

    print('DRYRUN SELFTEST')
    rep = run_spec(u1)
    check('unit1 spec passes every layer', rep['ok'],
          '; '.join('%s %s' % (l['layer'], l.get('error', '')) for l in rep['layers']
                    if l['status'] != 'ok'))
    check('unit1 dereferences render.scene_props', 'render.scene_props' in rep['accessed'])
    rep2 = run_spec(u2)
    check('unit2 spec passes every layer (L5 colour look)', rep2['ok'],
          '; '.join('%s %s' % (l['layer'], l.get('error', '')) for l in rep2['layers']
                    if l['status'] != 'ok'))
    check('unit2 L5 keys one prop per colour component',
          any('L5 look ok 48 params' in s for s in rep2['log']), str(rep2['log'][-6:]))
    check('live specs seeded from real censuses (no census error)',
          all(not c['error'] and c['objects'] > 0
              for rep_ in (rep, rep2) for c in rep_['census'].values())
          and set(rep2['census']) == {'sets', 'assets', 'dictionary'},
          str(rep2['census']))
    sites = resolution_call_sites()
    unclassified = [s for s in sites if s['cls'].startswith('UNCLASSIFIED')]
    classes = sorted({s['cls'] for s in sites})
    check('resolution call sites enumerated, none unclassified (%d sites)'
          % len(sites), bool(sites) and not unclassified,
          '%s %s' % (classes, unclassified[:4]))

    # SYS-DRYRUN-CENSUS known-bads: pre-fix library shapes must fail at their
    # layer by name, in plain Python, before admission. Census overrides are
    # the real census with one ID removed/duplicated (the library as it was
    # when GEN died); spec mutations restore the pre-fix declaration.
    def census_mut(role_path, kind, name, mode):
        census, err = _census_file(os.path.join(ROOT, role_path))
        assert census and not err, (role_path, err)
        census = copy.deepcopy(census)
        if mode == 'remove':
            census[kind] = [n for n in census[kind] if n != name]
        elif mode == 'add':
            census[kind] = census[kind] + [name]
        elif mode == 'duplicate':
            census[kind] = census[kind] + [name]
        elif mode == 'empty':
            census = dict(objects=[], materials=[], collections=[])
        return census

    def layer_error(rep_, layer):
        hit = [l for l in rep_['layers'] if l['layer'] == layer]
        return hit[0].get('error', '') if hit and hit[0]['status'] != 'ok' else ''

    census_bads = [
        # GEN 08:33: static material owner orphaned out of u2_props
        ("census without 'Size | smaller' material -> L4 fails naming it",
         u2, {'assets': census_mut('unit2-build/assets/u2_props.blend',
                                   'materials', 'Size | smaller', 'remove')},
         'L4_anim', 'Size | smaller'),
        ("census with duplicate 'Size | smaller' -> L4 fails naming it x2",
         u2, {'assets': census_mut('unit2-build/assets/u2_props.blend',
                                   'materials', 'Size | smaller', 'duplicate')},
         'L4_anim', 'Size | smaller'),
        ("census without 'Workshop set' collection -> L1 fails naming it",
         u2, {'sets': census_mut('kit/workshop_set.blend',
                                 'collections', 'Workshop set', 'remove')},
         'L1_sets', 'Workshop set'),
        ("census without 'DICT | controls' -> L1 fails naming it",
         u2, {'dictionary': census_mut('kit/assets/dictionary.blend',
                                       'objects', 'DICT | controls', 'remove')},
         'L1_sets', 'DICT | controls'),
        ('empty assets census -> L2 fails naming the collection, never pass',
         u2, {'assets': census_mut('unit2-build/assets/u2_props.blend',
                                   'objects', '', 'empty')},
         'L2_assets', 'U2 | props'),
    ]
    anim2 = json.load(open(os.path.join(u2, 'anim.json')))
    keyed_owner = next(c['owner'] for c in anim2['channels']
                       if c.get('keys') is not None)
    census_bads.append(
        ('census without keyed anim owner %r -> L4 fails naming it' % keyed_owner,
         u2, {'assets': census_mut('unit2-build/assets/u2_props.blend',
                                   'objects', keyed_owner, 'remove')},
         'L4_anim', keyed_owner))
    census_bads.append(
        ('census with duplicate keyed owner %r -> L4 fails naming it' % keyed_owner,
         u2, {'assets': census_mut('unit2-build/assets/u2_props.blend',
                                   'objects', keyed_owner, 'duplicate')},
         'L4_anim', keyed_owner))
    for name, src, override, layer, needle in census_bads:
        rep_ = run_spec(src, censuses_override=override)
        check(name, needle in layer_error(rep_, layer),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    # SYS-DRYRUN-CENSUS-2 known-bads: which library/collection an ID came
    # through, not only that its name exists somewhere. Each shape passed
    # the whole dry run before the redo (reviewer probes, Dec 25 2026).
    cross_bads = [
        ("cross-library member 'Assignment | canoe' (assets->sets) -> L4 fails naming it",
         {'assets': census_mut('unit2-build/assets/u2_props.blend',
                               'objects', 'Assignment | canoe', 'remove'),
          'sets': census_mut('kit/workshop_set.blend',
                             'objects', 'Assignment | canoe', 'add')},
         'L4_anim', 'Assignment | canoe'),
        ("cross-library member 'Assignment | canoe' (assets->dictionary) -> L4 fails naming it",
         {'assets': census_mut('unit2-build/assets/u2_props.blend',
                               'objects', 'Assignment | canoe', 'remove'),
          'dictionary': census_mut('kit/assets/dictionary.blend',
                                   'objects', 'Assignment | canoe', 'add')},
         'L4_anim', 'Assignment | canoe'),
        ("cross-library control 'DICT | controls' (dictionary->sets) -> L1 fails naming it",
         {'dictionary': census_mut('kit/assets/dictionary.blend',
                                   'objects', 'DICT | controls', 'remove'),
          'sets': census_mut('kit/workshop_set.blend',
                             'objects', 'DICT | controls', 'add')},
         'L1_sets', 'DICT | controls'),
        ("cross-library material 'Size | smaller' (assets->sets) -> L4 fails naming it",
         {'assets': census_mut('unit2-build/assets/u2_props.blend',
                               'materials', 'Size | smaller', 'remove'),
          'sets': census_mut('kit/workshop_set.blend',
                             'materials', 'Size | smaller', 'add')},
         'L4_anim', 'Size | smaller'),
    ]
    for name, override, layer, needle in cross_bads:
        rep_ = run_spec(u2, censuses_override=override)
        check(name, needle in layer_error(rep_, layer),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    # KIT-SETS-OPTIONAL-2: malformed set containers refuse by name in
    # seed, never an unnamed AttributeError.
    for label, mutate, needle in (
            ('sets.library true -> seed refuses by name',
             lambda d: d.__setitem__('library', True), 'sets.library must'),
            ('rigged_assets string -> seed refuses by name',
             lambda d: d['groups'].__setitem__('rigged_assets', 'x'),
             'rigged_assets missing or not an object'),
            ('rigged_assets list -> seed refuses by name',
             lambda d: d['groups'].__setitem__('rigged_assets', []),
             'rigged_assets missing or not an object')):
        tmp, dst = _mutated_copy(u2, [])
        try:
            p = os.path.join(dst, 'sets.json')
            data = json.load(open(p))
            mutate(data)
            json.dump(data, open(p, 'w'))
            try:
                run_spec(dst)
                check(label, False, 'no refusal')
            except ValueError as e:
                check(label, needle in str(e), str(e)[:160])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    # an object in a library census but in no declared collection is not
    # linked in: it must not answer a static-owner lookup
    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'anim.json')
        data = json.load(open(p))
        data['static'].append(
            {'action': 'signAction', 'owner_kind': 'OBJECT',
             'owner': 'B007 | LANGUAGE MODELS', 'data': None,
             'path': 'location', 'index': 0, 'extend': 'CONSTANT',
             'keys': None, 'value': 0.0})
        json.dump(data, open(p, 'w'))
        rep_ = run_spec(dst)
        check("unlinked-collection object 'B007 | LANGUAGE MODELS' -> L4 fails naming it",
              'B007 | LANGUAGE MODELS' in layer_error(rep_, 'L4_anim'),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # a material owner no layout user declares a source library for fails
    # by name, never seeded from every census holding the name
    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'look.json')
        data = json.load(open(p))
        data['params'][0]['owner'] = 'No Source | material'
        json.dump(data, open(p, 'w'))
        rep_ = run_spec(dst)
        check('material owner with no declared source -> L5 fails naming it',
              'No Source | material' in layer_error(rep_, 'L5_look'),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'anim.json')
        data = json.load(open(p))
        data['static'].append(
            {'action': 'xAction', 'owner_kind': 'MATERIAL',
             'owner': 'No Source | material', 'data': None,
             'path': 'diffuse_color', 'index': 0, 'extend': 'CONSTANT',
             'keys': None, 'value': 0.0, 'replaced_by': 'declared elsewhere'})
        json.dump(data, open(p, 'w'))
        try:
            run_spec(dst)
            check('skipped sourceless material owner fails by name',
                  False, 'no raise')
        except ValueError as e:
            check('skipped sourceless material owner fails by name',
                  'No Source | material' in str(e), str(e)[:160])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # resolution enumeration spellings: each shape classified, or
    # UNCLASSIFIED by name -- never silently absent (reviewer probes)
    check('builder modules enumerated incl. render_preset',
          'render_preset' in _builder_modules()
          and 'build_unit' in _builder_modules(),
          str(_builder_modules()))
    shapes = [
        ('for-loop iteration', "import bpy\nfor o in bpy.data.objects: pass\n", False),
        ('list() iteration', "import bpy\nx = list(bpy.data.objects)\n", False),
        ('sorted() iteration', "import bpy\nx = sorted(bpy.data.materials)\n", False),
        ('data alias', "import bpy\ndata = bpy.data\nx = data.objects.get('a')\n", False),
        ('registry alias of alias',
         "import bpy\nobjs = bpy.data.objects\no2 = objs\nx = o2['a']\n", False),
        ('getattr literal registry',
         "import bpy\nx = getattr(bpy.data, 'objects').get('a')\n", False),
        ('aliased helper', "lo = local_obj\nx = lo('a')\n", False),
        ('wrapper returning bpy.data',
         "import bpy\ndef bd():\n    return bpy.data\nx = bd().objects.get('a')\n", False),
        ('from bpy import data', "from bpy import data\nx = data.objects.get('a')\n", False),
        ('import bpy as B', "import bpy as B\nx = B.data.objects.get('a')\n", False),
        ('children_recursive getattr',
         "x = list(getattr(ctl, 'children_recursive', []))\n", False),
        ('images load/remove',
         "import bpy\nim = bpy.data.images.load(p)\nbpy.data.images.remove(im)\n", False),
        ('context view_layer.objects',
         "import bpy\nx = bpy.context.view_layer.objects.get('a')\n", True),
        ('computed getattr on bpy.data',
         "import bpy\nx = getattr(bpy.data, kind)\n", True),
        ('bare registry to unknown function',
         "import bpy\nfoo(bpy.data.objects)\n", True),
        ('misspelt registry', "import bpy\nx = bpy.data.meshs.get('a')\n", True),
        ('misspelt registry new', "import bpy\nx = bpy.data.meshs.new('a')\n", True),
        ('not-a-Blender registry', "import bpy\nx = bpy.data.widgets.new('a')\n", True),
        ('RNA-absent registry method (fonts has load, not new)',
         "import bpy\nx = bpy.data.fonts.new('a')\n", True),
        ('RNA function with no seeding class', "import bpy\nbpy.data.meshes.tag(True)\n", True),
        ('real registry new (KIT-DRYRUN-SCANNER-ARROWS)',
         "import bpy\nme = bpy.data.meshes.new('a')\n", False),
        ('font file load', "import bpy\nf = bpy.data.fonts.load(p, check_existing=True)\n", False),
        ('uncensused registry lookup', "import bpy\nx = bpy.data.meshes.get('a')\n", False),
        ('census registry get (collections)', "import bpy\nx = bpy.data.collections.get('a')\n",
         False),
        ('obdata slots from meshes.new',
         "import bpy\nme = bpy.data.meshes.new('a')\nme.materials.append(m)\n", False),
        ('obdata slots via Object.data', "import bpy\nob.data.materials.append(m)\n", False),
        ('obdata slots via function return',
         "import bpy\ndef mk():\n    return bpy.data.meshes.new('a')\nme = mk()\n"
         "me.materials.append(m)\n", False),
        ('obdata slots invalid method', "import bpy\nob.data.materials.link(m)\n", True),
        ('obdata via bpy.data is the registry, not slots',
         "import bpy\nbpy.data.materials.append(m)\n", True),
        ('unknown receiver materials', "import bpy\nthing.materials.append(m)\n", True),
        ('bpy to local function param bpy',
         "import bpy\ndef f(bpy, n):\n    return bpy.data.objects.get(n)\nf(bpy, 'a')\n", False),
        ('bpy to local function keyword bpy',
         "import bpy\ndef f(n, bpy=None):\n    return bpy.data.objects.get(n)\nf('a', bpy=bpy)\n",
         False),
        ('bpy to local function param renamed (escape)',
         "import bpy\ndef f(b, n):\n    return b.data.objects.get(n)\nf(bpy, 'a')\n", True),
        ('bpy to unknown function', "import bpy\nfoo(bpy)\n", True),
        ('bpy to starred call', "import bpy\ndef f(bpy):\n    pass\nf(*xs, bpy)\n", True),
        ('bpy stored in container', "import bpy\nxs = [bpy]\n", True),
        ('registry container iterated via unpack',
         "import bpy\nwant = ((bpy.data.node_groups, 'n'),)\nfor reg, n in want:\n"
         "    x = [i for i in reg]\n", False),
        ('registry container unpack then get (escape)',
         "import bpy\nwant = ((bpy.data.node_groups, 'n'),)\nfor reg, n in want:\n"
         "    x = reg.get(n)\n", True),
        ('registry container passed on (escape)',
         "import bpy\nwant = ((bpy.data.node_groups, 'n'),)\nfoo(want)\n", True),
        ('getattr literal non-collection from every caller',
         "def w(obj, path):\n    v = list(getattr(obj, path))\nw(o, 'location')\nw(o, 'scale')\n",
         False),
        ('getattr literal collection prop (escape)',
         "def w(obj, path):\n    v = list(getattr(obj, path))\nw(o, 'location')\n"
         "w(o, 'users_collection')\n", True),
        ('getattr non-literal caller (escape)',
         "def w(obj, path):\n    v = list(getattr(obj, path))\nw(o, p)\n", True),
        ('getattr function passed as callback (escape)',
         "def w(obj, path):\n    v = list(getattr(obj, path))\nw(o, 'location')\ncb = w\n", True),
        ('layer collection children', "for c in vl.layer_collection.children: pass\n", False),
        ('unknown registry method',
         "import bpy\nx = bpy.data.objects.frobnicate('a')\n", True),
        ('unknown bpy attribute', "import bpy\nx = bpy.types.Object\n", True),
    ]
    for name, src, want_unclassified in shapes:
        ss = resolution_call_sites({'shape.py': src})
        un = [s for s in ss if s['cls'].startswith('UNCLASSIFIED')]
        check('resolution shape %s %s' % (
                  name, 'UNCLASSIFIED' if want_unclassified else 'classified'),
              bool(ss) and bool(un) == want_unclassified, str(ss)[:200])
    # SYS-DRYRUN-CENSUS-3 enumeration: ID-collection attributes on ANY
    # receiver x attribute x use, each classified by what seeds the
    # receiver or UNCLASSIFIED -- never no site. Expected matrix is
    # written here independently of the implementation's tables.
    receivers = {
        'scene': ('scene', {'objects', 'view_layers'}),
        'sc': ('scene', {'objects', 'view_layers'}),
        'collection': ('collection', {'objects', 'all_objects',
                                      'children_recursive', 'children'}),
        'coll': ('collection', {'objects', 'all_objects',
                                'children_recursive', 'children'}),
        'src': ('library_src', {'objects', 'materials', 'collections'}),
        'dst': ('library_dst', {'objects', 'materials', 'collections'}),
        'ctl': ('object', {'children_recursive', 'children'}),
        # RNA (bpy_api): an attribute ONE struct owns fixes the receiver kind -- all_objects only on
        # Collection, view_layers only on Scene; every other attribute on an unknown receiver stays
        # UNCLASSIFIED
        'thing': ('unknown', {'all_objects', 'view_layers'}),
    }
    uses = {
        'iter': 'x = list({r}.{a})\n',
        'for': 'for i in {r}.{a}: pass\n',
        'get': "x = {r}.{a}.get('n')\n",
        'subscript': "x = {r}.{a}[0]\n",
        'contains': "x = 'n' in {r}.{a}\n",
        'link': '{r}.{a}.link(i)\n',
        'bare': 'foo({r}.{a})\n',
        'getattr': "x = list(getattr({r}, '{a}'))\n",
    }
    # method validity per receiver/attr: link only collection
    # objects/children; get only prop-collections (not list/src/dst)
    def want_unclassified(kind, valid, attr, use):
        if attr not in valid:
            return True
        if use == 'link':
            return not (kind == 'collection'
                        and attr in ('objects', 'children'))
        if use == 'get':
            return attr in ('all_objects', 'children_recursive') \
                or (attr == 'children' and kind == 'object') \
                or kind in ('library_src', 'library_dst')
        if use == 'bare':
            # the attribute occurrence itself carries the classified
            # site (seeding known); an ALIAS passed bare is the escape
            # shape and stays UNCLASSIFIED (helper_shapes below)
            return False
        return False

    misses = []
    for recv, (kind, valid) in receivers.items():
        for attr in ('objects', 'materials', 'collections', 'view_layers',
                     'all_objects', 'children_recursive', 'children'):
            for use, template in uses.items():
                src = template.format(r=recv, a=attr)
                ss = resolution_call_sites({'shape.py': src})
                hit = [s for s in ss if s.get('what') == attr]
                un = [s for s in hit if s['cls'].startswith('UNCLASSIFIED')]
                if not hit or bool(un) != want_unclassified(
                        kind, valid, attr, use):
                    misses.append((recv, attr, use, ss))
    check('ID-collection receiver x attr x use enumeration (%d shapes)'
          % (len(receivers) * 7 * len(uses)), not misses,
          str(misses[:3])[:300])
    helper_shapes = [
        ('module helper alias', "lo = bu.local_obj\nx = lo('a')\n", False),
        ('module helper alias of alias',
         "lo = bu.local_obj\nlo2 = lo\nx = lo2('a')\n", False),
        ('getattr helper alias',
         "lo = getattr(bu, 'local_obj')\nx = lo('a')\n", False),
        ('partial helper alias',
         "from functools import partial\nlo = partial(bu.local_obj)\n"
         "x = lo('a')\n", False),
        ('functools.partial getattr helper',
         "import functools\n"
         "lo = functools.partial(getattr(bu, 'hide_carrier'))\n"
         "x = lo('a')\n", False),
        ('direct partial helper call',
         "from functools import partial\nx = partial(bu.local_obj)('a')\n",
         False),
        ('helper in container', "hs = [bu.local_obj]\nx = hs[0]('a')\n",
         False),
        ('wrapper returning module helper',
         "def get_lo():\n    return bu.local_obj\nlo = get_lo()\n"
         "x = lo('a')\n", False),
        ('computed getattr callable alias',
         "lo = getattr(bu, name)\nx = lo('a')\n", True),
        ('computed getattr direct call', "x = getattr(bu, name)('a')\n",
         True),
        ('computed getattr on scene receiver',
         "x = getattr(scene, kind)\n", True),
        ('scene objects link method invalid',
         "scene.objects.link(i)\n", True),
        ('alias of scene objects get',
         "objs = sc.objects\nx = objs.get('a')\n", False),
        ('alias of scene objects bare pass',
         "objs = sc.objects\nfoo(objs)\n", True),
        ('provenance via link_collection return',
         "coll = ap.link_collection(p, 'C')\nx = list(coll.all_objects)\n",
         False),
        ('provenance via hide_carrier return',
         "ctl = hide_carrier('a')\nx = list(ctl.children_recursive)\n",
         False),
        ('instance_collection receiver',
         "x = list(io.instance_collection.all_objects)\n", False),
        ('context scene objects',
         "import bpy\nx = list(bpy.context.scene.objects)\n", False),
        ('getattribute literal scene objects',
         "x = list(scene.__getattribute__('objects'))\n", False),
        ('walrus scene receiver', "x = list((s := scene).objects)\n",
         False),
        ('conditional receiver with unknown branch',
         "x = list((scene if a else other).objects)\n", True),
        ('tuple-unpack idcoll alias',
         "objs, other = scene.objects, 1\nx = objs.get('a')\n", False),
        ('conflicting provenance receiver',
         "x = ap.link_collection(p, 'C')\nx = hide_carrier('a')\n"
         "y = list(x.all_objects)\n", True),
        ('loop variable collection provenance',
         "for coll in dst.collections:\n    y = list(coll.all_objects)\n",
         False),
        ('subscript collection provenance',
         "coll = dst.collections[0]\ny = list(coll.objects)\n", False),
        ('scene objects remove method invalid',
         "scene.objects.remove(o)\n", True),
        ('src listing get method invalid',
         "x = src.collections.get('A')\n", True),
    ]
    for name, src, want_un in helper_shapes:
        ss = resolution_call_sites({'shape.py': src})
        un = [s for s in ss if s['cls'].startswith('UNCLASSIFIED')]
        check('resolution shape %s %s' % (
                  name, 'UNCLASSIFIED' if want_un else 'classified'),
              bool(ss) and bool(un) == want_un, str(ss)[:200])
    # live-module sweep: every ID-collection attribute occurrence in the
    # builder modules (non-registry receiver, incl. getattr literal)
    # carries a site at its line naming the attribute
    import ast as _ast
    site_keys = {(s['file'], s['line'], s.get('what')) for s in sites}
    sweep_misses = []
    for mod in _builder_modules():
        src = open(os.path.join(KIT, mod + '.py')).read()
        for node in _ast.walk(_ast.parse(src)):
            attr = None
            if isinstance(node, _ast.Attribute) and node.attr in (
                    'objects', 'materials', 'collections', 'view_layers',
                    'all_objects', 'children_recursive', 'children') \
                    and not (isinstance(node.value, _ast.Attribute)
                             and node.value.attr == 'data'):
                attr = node.attr
            elif isinstance(node, _ast.Call) \
                    and isinstance(node.func, _ast.Name) \
                    and node.func.id == 'getattr' and len(node.args) >= 2 \
                    and isinstance(node.args[1], _ast.Constant) \
                    and node.args[1].value in (
                        'objects', 'materials', 'collections',
                        'view_layers', 'all_objects', 'children_recursive',
                        'children'):
                attr = node.args[1].value
            if attr and (mod + '.py', node.lineno, attr) not in site_keys:
                sweep_misses.append((mod, node.lineno, attr))
    check('live builder modules: every ID-collection attribute line '
          'carries a site', not sweep_misses, str(sweep_misses[:5]))
    # FakeScene models scene.objects / scene.view_layers, seeded only by
    # what linking/creation put in the scene collection tree
    fake = make_bpy()
    fscene = fake.context.scene
    fa = fake.data.objects.new('SceneA', None)
    fscene.collection.objects.link(fa)
    fchild = fake.data.collections.new('SceneChild')
    fscene.collection.children.link(fchild)
    fb = fake.data.objects.new('SceneB', None)
    fchild.objects.link(fb)
    fake.data.objects.new('NotInScene', None)
    check('FakeScene.objects seeded via scene collection tree only',
          [o.name for o in fscene.objects] == ['SceneA', 'SceneB']
          and fscene.objects.get('SceneB') is fb
          and 'SceneA' in fscene.objects
          and fscene.objects['SceneA'] is fa
          and fscene.objects.get('NotInScene') is None,
          str([o.name for o in fscene.objects]))
    fvl = fscene.view_layers.new('Extra')
    check('FakeScene.view_layers subscript/list/remove',
          fscene.view_layers[0] is fake.context.view_layer
          and fscene.view_layers['Extra'] is fvl
          and [v.name for v in list(fscene.view_layers)]
          == ['ViewLayer', 'Extra']
          and (fscene.view_layers.remove(fscene.view_layers['Extra']),
               len(fscene.view_layers)) == (None, 1),
          str([v.name for v in fscene.view_layers]))
    # GEN 08:48: hide carrier declared in the spec, in no linked library
    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'u2-hide-render.json')
        data = json.load(open(p))
        data['objects']['B006 | next step'] = {'runs': [[1, 2748]],
                                               'group': 'static_set'}
        json.dump(data, open(p, 'w'))
        rep_ = run_spec(dst)
        check("hide carrier 'B006 | next step' in no library -> L4b fails naming it",
              'B006 | next step' in layer_error(rep_, 'L4b_hide'),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # GEN 08:02: per-group overrides (no animated_root) duplicate the shared
    # ancestor 'Assignment | canoe' as a second editable object
    tmp, dst = _mutated_copy(u2, [('assets.json', ['animated_root'])])
    try:
        rep_ = run_spec(dst)
        check("no animated_root -> L4 fails naming duplicate 'Assignment | canoe'",
              'Assignment | canoe' in layer_error(rep_, 'L4_anim'),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # declared library path missing -> collection lookup fails by name
    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'assets.json')
        data = json.load(open(p))
        data['library'] = 'unit2-build/assets/no-such-library.blend'
        json.dump(data, open(p, 'w'))
        rep_ = run_spec(dst)
        check('missing assets library file -> L2 fails naming collection+path',
              'U2 | props' in layer_error(rep_, 'L2_assets')
              and 'no-such-library' in layer_error(rep_, 'L2_assets'),
              str([l for l in rep_['layers'] if l['status'] != 'ok'])[:220])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    try:
        run_spec(u2, censuses_override={'assets': {'objects': 'garbage'}})
        check('malformed census override fails closed by name', False, 'no raise')
    except ValueError as e:
        check('malformed census override fails closed by name',
              'assets' in str(e), str(e)[:160])
    try:
        run_spec(u2, censuses_override={'nope': {'objects': [], 'materials': [],
                                                 'collections': []}})
        check('census override for undeclared role fails closed', False, 'no raise')
    except ValueError as e:
        check('census override for undeclared role fails closed',
              'nope' in str(e), str(e)[:160])
    # U2-BUILDER-CAMERA-KEYS: every key writer validates its key set; duplicate/unsorted/too-close
    # keys fail by name in the layer that writes them (anim L4, look L5, camera remap L6). The
    # live Unit 2 aim remap passes above only because rigs keys the controller in percent
    # (x100: tail gaps 0.78/0.20/0.069); in 0..1 Blender update() deduplicates it to 16 keys
    # (GEN 09:34, U2-BUILDER-CAMERA-KEYS-3) -- the fake update() models that merge now.
    for name, fname, layer, needle, mutate in [
            ('duplicate anim key x -> L4 fails naming it', 'anim.json', 'L4_anim',
             'strictly increasing',
             lambda d: d['channels'][0]['keys'][1].__setitem__('co', list(d['channels'][0]['keys'][0]['co']))),
            ('unsorted look keys -> L5 fails naming it', 'look.json', 'L5_look',
             'strictly increasing',
             lambda d: d['params'][0]['keys'].reverse()),
            ('duplicate aim remap key x -> L6 fails naming it', 'camera.json', 'L6_camera',
             'strictly increasing',
             lambda d: d['rig']['aim_remap_keys'][1].__setitem__(
                 'co', list(d['rig']['aim_remap_keys'][0]['co']))),
            ('aim remap gap still <=0.01 in percent -> L6 fails naming it', 'camera.json',
             'L6_camera', 'gap <= 0.01',
             lambda d: d['rig']['aim_remap_keys'][1]['co'].__setitem__(0, 0.00005))]:
        tmp, dst = _mutated_copy(u2, [])
        try:
            p = os.path.join(dst, fname)
            data = json.load(open(p)); mutate(data); json.dump(data, open(p, 'w'))
            rep = run_spec(dst)
            hit = [l for l in rep['layers'] if l['layer'] == layer]
            check(name, bool(hit) and hit[0]['status'] != 'ok'
                  and needle in hit[0].get('error', ''),
                  str(hit[0])[:200] if hit else 'layer missing')
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'look.json')
        data = json.load(open(p))
        data['params'][0]['index'] = 4
        data['params'][0]['prop'] = data['params'][0]['prop'].rsplit('|', 1)[0] + '|4'
        json.dump(data, open(p, 'w'))
        rep = run_spec(dst)
        hit = [l for l in rep['layers'] if l['layer'] == 'L5_look']
        check('look component index 4 -> L5 fails naming the prop',
              bool(hit) and hit[0]['status'] != 'ok' and '|4' in hit[0].get('error', ''),
              str(hit[0])[:200] if hit else 'layer missing')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    tmp, dst = _mutated_copy(u2, [])
    try:
        p = os.path.join(dst, 'look.json')
        data = json.load(open(p))
        data['params'][0]['index'] = 3
        data['params'][0]['prop'] = data['params'][0]['prop'].rsplit('|', 1)[0] + '|3'
        json.dump(data, open(p, 'w'))
        rep = run_spec(dst)
        hit = [l for l in rep['layers'] if l['layer'] == 'L5_look']
        check('look alpha component index 3 -> L5 fails naming the prop',
              bool(hit) and hit[0]['status'] != 'ok' and '|3' in hit[0].get('error', ''),
              str(hit[0])[:200] if hit else 'layer missing')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    tmp, dst = _mutated_copy(u2, [('assets.json', ['animated_root', 'groups'])])
    try:
        rep = run_spec(dst)
        hit = [l for l in rep['layers'] if l['layer'] == 'L2_assets']
        check('delete assets.animated_root.groups (unit2) -> L2 fails naming it',
              bool(hit) and hit[0]['status'] != 'ok'
              and 'animated_root' in hit[0].get('error', ''),
              str(hit[0])[:200] if hit else 'layer missing')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # KIT-TEXT-FACING: a declared facing layer runs at L6e; a missing object
    # fails there by name, a real label FONT passes the layer.
    import asset_place as _ap
    for label, names, want_ok, needle in [
            ('facing missing object -> L6e fails naming it',
             ['No such label'], False, 'No such label'),
            ('facing declared label FONT -> L6e ok',
             ['Ink | canoe'], True, '')]:
        tmp, dst = _mutated_copy(u2, [])
        try:
            json.dump(dict(layer='facing', method=_ap.FACING_METHOD, facing=names),
                      open(os.path.join(dst, 'u2-facing.json'), 'w'))
            rep_ = run_spec(dst)
            hit = [l for l in rep_['layers'] if l['layer'] == 'L6e_facing']
            check(label, bool(hit) and (hit[0]['status'] == 'ok') == want_ok
                  and needle in hit[0].get('error', ''),
                  str(hit[0])[:200] if hit else 'layer missing')
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    known_bads = [
        ('delete render.scene_props -> L0 gap naming it', u1,
         [('render.json', ['scene_props'])], 'L0_render', 'scene_props'),
        ('delete render.world -> L0 gap', u1,
         [('render.json', ['world'])], 'L0_render', 'world'),
        ('delete sets.library -> L1 gap', u1,
         [('sets.json', ['library'])], 'L1_sets', 'library'),
        ('delete assets.groups -> L2 gap', u1,
         [('assets.json', ['groups'])], 'L2_assets', 'groups'),
        ('delete anim.channels -> L4 gap', u1,
         [('anim.json', ['channels'])], 'L4_anim', 'channels'),
        ('delete look.params -> L5 gap', u1,
         [('look.json', ['params'])], 'L5_look', 'params'),
        ('delete camera.rig -> L6 gap', u1,
         [('camera.json', ['rig'])], 'L6_camera', 'rig'),
        ('delete sound.strips -> L7 gap', u1,
         [('sound.json', ['strips'])], 'L7_sound', 'strips'),
        ('delete fades.groups (unit2) -> L5b gap', u2,
         [('fades.json', ['groups'])], 'L5b_fades', 'groups'),
        ('delete dictionary_rig.rig (unit2) -> L1 gap', u2,
         [('dictionary_rig.json', ['rig'])], 'L1_sets', 'rig'),
    ]
    for name, src, muts, layer, key in known_bads:
        tmp, dst = _mutated_copy(src, muts)
        try:
            rep = run_spec(dst)
            hit = [l for l in rep['layers'] if l['layer'] == layer]
            check(name, bool(hit) and hit[0]['status'] == 'gap' and hit[0].get('key') == key,
                  str(hit[0])[:160] if hit else 'layer missing')
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    tmp, dst = _mutated_copy(u1, [])
    try:
        os.remove(os.path.join(dst, 'render.json'))
        rep = run_spec(dst)
        check('missing render.json -> L0 gap, never pass',
              rep['layers'][0]['status'] == 'gap' and not rep['ok'], str(rep['layers'][0])[:160])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    scratch = os.path.join(ROOT, 'work', 'dryrun-scratch')
    os.makedirs(scratch, exist_ok=True)
    empty = tempfile.mkdtemp(prefix='empty-', dir=scratch)
    try:
        rep = run_spec(empty)
        check('empty spec dir -> gaps, never vacuous pass', not rep['ok'])
    finally:
        shutil.rmtree(empty, ignore_errors=True)

    print('DRYRUN SELFTEST %s (%d failures)' % ('PASS' if not fails else 'FAIL', len(fails)))
    return not fails


def main(argv):
    if '--selftest' in argv:
        return 0 if selftest() else 1
    if '--ci' in argv:
        ok = selftest()
        rep = run_spec(os.path.join(ROOT, 'unit2-build', 'spec'))
        print_report(rep)
        print('DRYRUN CI %s' % ('PASS' if ok and rep['ok'] else 'FAIL'))
        return 0 if ok and rep['ok'] else 1
    rng = argv[argv.index('--range') + 1] if '--range' in argv and argv.index('--range') + 1 < len(argv) else None
    if '--range' in argv and rng is None:
        print('DRYRUN: --range needs A-B'); return 2
    args = [a for a in argv if not a.startswith('--') and a != rng]
    if not args:
        print(__doc__)
        return 2
    spec_dir = os.path.abspath(args[0])
    if rng:   # KIT-CHUNK-SCOPED-BUILD: dry-run exactly the scoped spec build_unit --range would build
        import chunk_scope
        try:
            a, b = chunk_scope.parse_range(rng)
            spec_dir, scope = chunk_scope.scope_spec(spec_dir, a, b, chunk_scope.default_dump(spec_dir))
        except chunk_scope.ScopeError as e:
            print('DRYRUN %s --range %s: SCOPE REFUSED: %s' % (args[0], rng, e)); return 1
        print('DRYRUN chunk %d-%d: %d rows skipped (not drawn in range), scoped spec %s'
              % (a, b, len(scope['skipped']), spec_dir))
    rep = run_spec(spec_dir)
    if '--json' in argv:
        print(json.dumps(rep, indent=1, default=str))
    else:
        print_report(rep)
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
