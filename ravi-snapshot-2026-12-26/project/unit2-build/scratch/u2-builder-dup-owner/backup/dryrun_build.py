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
exactly this). The fakes are permissive about SCENE state (linked-library contents,
material node trees, override state, static values in libraries -- seeded from the
spec's own declarations) and strict about SPEC shape: spec dicts are wrapped in
tracing dicts, so a missing key raises the same KeyError Blender would raise, named
by layer and key path. Out of scope: Blender evaluation, library contents, render
output, present-but-wrong values (roundtrip/compare own those), and the post-build
verify() (evaluated depsgraph; admitted session only).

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


class FakeMatrix:
    is_identity = True
    translation = FakeVector()

    def to_3x3(self):
        return self

    def __matmul__(self, other):
        return self


class FakeCo(tuple):
    @property
    def x(self):
        return self[0]

    @property
    def y(self):
        return self[1]


class FakeKP:
    def __init__(self, x=0.0, y=0.0):
        self.co = FakeCo((x, y))
        self.interpolation = 'BEZIER'
        self.handle_left = self.co
        self.handle_right = self.co
        self.handle_left_type = 'FREE'
        self.handle_right_type = 'FREE'


class FakeKPList:
    def __init__(self):
        self._kp = []

    def clear(self):
        self._kp = []

    def add(self, n):
        self._kp += [FakeKP() for _ in range(n)]

    def insert(self, x, y, options=None):
        kp = FakeKP(x, y)
        self._kp.append(kp)
        return kp

    def remove(self, kp):
        self._kp.remove(kp)

    def __iter__(self):
        return iter(list(self._kp))

    def __len__(self):
        return len(self._kp)


class FakeVar:
    def __init__(self):
        self.name = ''
        self.type = 'SINGLE_PROP'
        self.targets = [types.SimpleNamespace(id_type='OBJECT', id=None, data_path='')]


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
        pass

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
        self.dof = types.SimpleNamespace(use_dof=False)
        self.splines = FakeSplines()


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
        self.material_slots = []
        self.constraints = FakeConstraints()
        self.modifiers = FakeModifiers()
        self.instance_type = 'NONE'
        self.instance_collection = None
        self.matrix_world = FakeMatrix()
        self.location = (0.0, 0.0, 0.0)
        self.rotation_euler = (0.0, 0.0, 0.0)
        self.rotation_mode = 'XYZ'
        self.scale = (1.0, 1.0, 1.0)
        self.hide_render = False
        self.hide_viewport = False


class FakeLinkList:
    def __init__(self):
        self._items = []

    def link(self, item):
        if item.name not in [i.name for i in self._items]:
            self._items.append(item)

    def __contains__(self, item):
        name = item if isinstance(item, str) else item.name
        return name in [i.name for i in self._items]

    def __iter__(self):
        return iter(list(self._items))


class FakeCollection(FakeID):
    def __init__(self, name=''):
        super().__init__(name)
        self.children = FakeLinkList()
        self.objects = FakeLinkList()
        self.instance_offset = FakeVector()

    @property
    def all_objects(self):
        return list(ALL_OBJECTS)

    def override_hierarchy_create(self, scene, view_layer, do_fully_editable=False):
        ov = FakeCollection(self.name + ' override')
        ov.override_library = types.SimpleNamespace(reference=self, is_system_override=False)
        return ov


class FakeMaterial(FakeID):
    def __init__(self, name=''):
        super().__init__(name)
        self.node_tree = FakeNodeTree(name)
        self.use_nodes = True


class FakeRegistry:
    def __init__(self, kind, factory, bpy_ref):
        self.kind = kind
        self.factory = factory
        self._bpy = bpy_ref
        self._items = {}

    def get(self, name, default=None):
        return self._items.get(name, default)

    def new(self, name, *args):
        if name in self._items:
            return self._items[name]
        item = self.factory(name, *args)
        self._items[name] = item
        if self.kind == 'objects':
            ALL_OBJECTS.append(item)
        return item

    def __getitem__(self, name):
        if name not in self._items:
            raise KeyError(name)
        return self._items[name]

    def __contains__(self, name):
        return name in self._items

    def __iter__(self):
        return iter(list(self._items.values()))

    def remove(self, item, do_unlink=False):
        self._items.pop(getattr(item, 'name', item), None)


class _AnyContains:
    def __contains__(self, name):
        return True


class _LibrariesLoad:
    def __init__(self, bpy_ref, path):
        self._bpy = bpy_ref
        self._path = path
        self.src = types.SimpleNamespace(collections=_AnyContains(), objects=_AnyContains(),
                                         materials=_AnyContains())
        outer = self

        class Dst:
            @property
            def collections(self):
                return [outer._linked(n) for n in getattr(self, '_names', [])]

            @collections.setter
            def collections(self, names):
                self._names = list(names)

        self.dst = Dst()

    def _linked(self, name):
        coll = self._bpy.data.collections.new(name)
        coll.library = types.SimpleNamespace(filepath=self._path)
        return coll

    def __enter__(self):
        return self.src, self.dst

    def __exit__(self, *exc):
        return False


class FakeScene(FakeID):
    def __init__(self, name='Scene'):
        super().__init__(name)
        self.collection = FakeCollection('Scene Collection')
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

    def sequence_editor_create(self):
        self.sequence_editor = types.SimpleNamespace(
            sequences=types.SimpleNamespace(
                new_sound=lambda name, src, channel, start: types.SimpleNamespace(
                    name=name, volume=1.0)))
        return self.sequence_editor

    def frame_set(self, f):
        pass


def make_bpy():
    bpy = types.ModuleType('bpy')
    data = types.SimpleNamespace()
    bpy.data = data
    data.objects = FakeRegistry('objects', lambda name, d=None: FakeObject(name, d), bpy)
    data.collections = FakeRegistry('collections', lambda name: FakeCollection(name), bpy)
    data.materials = FakeRegistry('materials', lambda name: FakeMaterial(name), bpy)
    data.worlds = FakeRegistry('worlds', lambda name: FakeMaterial(name), bpy)
    data.actions = FakeRegistry('actions', lambda name: FakeAction(name), bpy)
    data.cameras = FakeRegistry('cameras', lambda name: FakeDataBlock(name), bpy)
    data.curves = FakeRegistry('curves', lambda name, *a: FakeDataBlock(name), bpy)
    data.node_groups = FakeRegistry('node_groups', lambda name, t=None: _node_group(name), bpy)
    data.libraries = types.SimpleNamespace(load=lambda path, link=True: _LibrariesLoad(bpy, path))
    scene = FakeScene()
    view_layer = FakeID('ViewLayer')
    view_layer.update = lambda: None
    bpy.context = types.SimpleNamespace(scene=scene, view_layer=view_layer)
    bpy.ops = types.SimpleNamespace(
        wm=types.SimpleNamespace(read_factory_settings=lambda use_empty=True: None,
                                 save_as_mainfile=lambda **kw: None))
    bpy.path = types.SimpleNamespace(abspath=lambda p: os.path.abspath(p))
    bpy._scene = scene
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


# ------------------------------------------------------------------ seeding (tolerant)
def _load(spec_dir, name):
    path = os.path.join(spec_dir, name + '.json')
    if not os.path.exists(path):
        return {}
    try:
        return json.load(open(path))
    except Exception:
        return {}


def seed(bpy, spec_dir):
    """Seed scene/library state the builder asserts on, from the spec's own declarations.
    Tolerant (.get) by design: seeding is not the check -- if a key is missing, the
    builder's own dereference must be what raises. Seeding never invents spec keys."""
    objs = bpy.data.objects
    mats = bpy.data.materials

    def obj(name):
        if isinstance(name, str) and name:
            return objs.new(name)
        return None

    def mat(name):
        if isinstance(name, str) and name:
            return mats.new(name)
        return None

    layout = _load(spec_dir, 'layout')
    for name in (layout.get('objects') or {}):
        obj(name)
    anim = _load(spec_dir, 'anim')
    for ch in (anim.get('channels') or []) + (anim.get('static') or []):
        if not isinstance(ch, dict):
            continue
        owner, kind = ch.get('owner'), ch.get('owner_kind')
        if kind == 'MATERIAL':
            mat(owner)
        else:
            o = obj(owner)
            if o is not None and kind == 'DATA' and isinstance(ch.get('path'), str):
                o['data|%s|%d' % (ch['path'], ch.get('index', 0))] = 0.0
            if o is not None and kind == 'SHAPE_KEY' and o.data.shape_keys is None:
                sk = FakeID(owner + ' shape_keys')
                sk._resolve_name = owner
                o.data.shape_keys = sk
        if 'value' in ch and isinstance(owner, str) and isinstance(ch.get('path'), str):
            VALUES.setdefault((owner, ch['path']), {})[ch.get('index', 0)] = ch['value']
    sets = _load(spec_dir, 'sets')
    for group in (sets.get('groups') or {}).values():
        if isinstance(group, dict):
            for entry in group.values():
                if isinstance(entry, dict):
                    for name in entry.get('members') or []:
                        obj(name)
    drig = _load(spec_dir, 'dictionary_rig')
    obj(drig.get('control_object'))
    assets = _load(spec_dir, 'assets')
    for entry in assets.get('procedural') or []:
        if isinstance(entry, dict) and entry.get('spec'):
            ds = {}
            p = os.path.join(ROOT, entry['spec'])
            if os.path.exists(p):
                try:
                    ds = json.load(open(p))
                except Exception:
                    ds = {}
            obj(ds.get('parent'))
            mat(ds.get('material'))
            for st in ds.get('strokes') or []:
                if isinstance(st, dict):
                    obj(st.get('name'))
            for name in ds.get('replaces') or []:
                obj(name)
    dw = assets.get('desk_words') or {}
    if isinstance(dw, dict):
        for v in (dw.get('words') or {}).values():
            if isinstance(v, dict):
                obj(v.get('root'))
                obj(v.get('instancer'))
    look = _load(spec_dir, 'look')
    look_groups = {}
    for ch in look.get('params') or []:
        if isinstance(ch, dict) and not ch.get('replaced_by') and isinstance(ch.get('prop'), str):
            node, inp, idx = ch['prop'].rsplit('|', 3)[1:]
            if inp.isdigit() and idx.isdigit():
                look_groups.setdefault((ch.get('owner'), node, int(inp)), {})[int(idx)] = ch
    for (owner, node, inp), group in look_groups.items():
        m = mat(owner)
        if m is None:
            continue
        sock = m.node_tree.nodes[node].inputs[inp]
        if set(group) == {0}:
            # scalar look input, library-exposed as Math ADD(Attribute View Layer, rest)
            # (Unit 1 pattern; the exposed prop is the spec's prop)
            ad = FakeNode('Look add | ' + group[0]['prop'], 'ShaderNodeMath')
            ad.operation = 'ADD'
            attr = types.SimpleNamespace(bl_idname='ShaderNodeAttribute', attribute_type='VIEW_LAYER',
                                         attribute_name=group[0]['prop'], type='ATTRIBUTE')
            ad.inputs[0].is_linked = True
            ad.inputs[0].links = [types.SimpleNamespace(from_node=attr)]
            ad.inputs[1].is_linked = False
            ad.inputs[1].links = []
            ad.inputs[1].default_value = 0.25
            sock.is_linked = True
            sock.links = [types.SimpleNamespace(from_node=ad)]
        else:
            # colour look input, unprepared in its library (measured Dec 25 2026: no 'look|'
            # props in unit2-build/assets/u2_props.blend) on an editable material: the builder's
            # ensure_look_input must build Attribute+ADD per component into a Combine Color
            sock.is_linked = False
            sock.links = []
            sock.default_value = [0.9, 0.8, 0.5, 1.0]
    fades = _load(spec_dir, 'fades')
    import fades as FD
    for g in fades.get('groups') or []:
        if not isinstance(g, dict):
            continue
        obj(g.get('control'))
        members = g.get('members') if isinstance(g.get('members'), list) else []
        for name in members:
            o = obj(name)
            if o is not None and not o.material_slots:
                m = mat(name + ' | fade material')
                m.library = types.SimpleNamespace(filepath='dryrun-library')
                m.node_tree.nodes[FD.NODE['mix']]  # prepared in its asset session
                o.material_slots = [types.SimpleNamespace(material=m)]
    camera = _load(spec_dir, 'camera')
    obj(camera.get('object'))
    for rig in anim.get('rigs') or []:
        if isinstance(rig, dict) and rig.get('spec'):
            p = os.path.join(ROOT, rig['spec'])
            if os.path.exists(p):
                try:
                    ps = json.load(open(p))
                except Exception:
                    ps = {}
                stroke, pen = obj(ps.get('stroke')), obj(ps.get('pencil'))
                obj(ps.get('tilt_child'))
                if stroke is not None:
                    ad = stroke.data.animation_data_create()
                    drv = FakeFCurve('bevel_factor_end', 0)
                    var = drv.driver.variables.new()
                    var.targets[0].id = stroke
                    ad.drivers = [drv]
                    draw = ps.get('draw') or {}
                    if draw.get('prop'):
                        stroke[draw['prop']] = 0.0
                if pen is not None and stroke is not None:
                    c = pen.constraints.new('FOLLOW_PATH')
                    c.target = stroke
    for f in sorted(os.listdir(spec_dir)) if os.path.isdir(spec_dir) else []:
        if f.endswith('-hide-render.json'):
            hide = _load(spec_dir, f[:-5])
            for name in (hide.get('objects') or {}):
                obj(name)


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


def run_spec(spec_dir):
    """Run every builder layer against spec_dir. Returns a report dict."""
    global ACCESSED, ALL_OBJECTS
    ACCESSED = set()
    ALL_OBJECTS = []
    VALUES.clear()
    bpy = make_bpy()
    bu = _import_builder(bpy)
    seed(bpy, spec_dir)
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
    run_layer('L4_anim', lambda: bu.L4_anim(sc, d, so))
    run_layer('L4b_hide', lambda: bu.L4b_hide(sc, d))
    hp = state.get('L4b_hide')
    run_layer('L5_look', lambda: bu.L5_look(sc, d))
    run_layer('L5b_fades', lambda: bu.L5b_fades(sc, d, hp))
    run_layer('L6_camera', lambda: bu.L6_camera(sc, d))
    run_layer('L6b_rigs', lambda: bu.L6b_rigs(sc, d))
    run_layer('L7_sound', lambda: bu.L7_sound(sc, d))

    first_bad = next((i for i, l in enumerate(layers) if l['status'] != 'ok'), None)
    for i, l in enumerate(layers):
        l['cascade'] = bool(first_bad is not None and i > first_bad and l['status'] != 'ok')
    return dict(spec=spec_dir, ok=all(l['status'] == 'ok' for l in layers), layers=layers,
                accessed=sorted(ACCESSED), log=list(bu.LOG))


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
    args = [a for a in argv if not a.startswith('--')]
    if not args:
        print(__doc__)
        return 2
    rep = run_spec(os.path.abspath(args[0]))
    if '--json' in argv:
        print(json.dumps(rep, indent=1, default=str))
    else:
        print_report(rep)
    return 0 if rep['ok'] else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
