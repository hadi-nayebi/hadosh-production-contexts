"""Plain-Python selftest for the pure helpers in kit/eval_state.py (EVAL-STATE-ATTRS /
RSE-SCENE-PROPS, Dec 25, 2026). Run: python3 kit/selftest_eval_state_plain.py

No Blender: fakes mirror the bpy surface eval_state uses (foreach_get, attributes,
DepsgraphObjectInstance fields, ID custom properties via keys()/__getitem__).
The Blender-side cases live in kit/selftest_eval_state.py.
Known-bad first: against the pre-fix code the attribute-only case hashed EQUAL
(frame would be false-reused); after the fix every case below must pass.
"""
import hashlib, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_state as E

fails = []
def chk(name, cond):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond:
        fails.append(name)

class Coll(list):
    """bpy_prop_collection stand-in with foreach_get."""
    def foreach_get(self, prop, seq):
        flat = []
        for item in self:
            v = getattr(item, prop)
            if hasattr(v, '__len__') and not isinstance(v, str):
                flat += list(v)
            else:
                flat.append(v)
        for i, v in enumerate(flat):
            seq[i] = v

class V:
    def __init__(self, co): self.co = co
class Item:
    def __init__(self, **kw): self.__dict__.update(kw)
class Attr:
    def __init__(self, name, data_type, domain, items):
        self.name, self.data_type, self.domain = name, data_type, domain
        self.data = Coll(items)
class Poly:
    def __init__(self, material_index): self.material_index = material_index
class Loop:
    def __init__(self, vertex_index): self.vertex_index = vertex_index
class Mat:
    def __init__(self, name): self.name = name

def mesh(colour=(1.0, 0.0, 0.0, 1.0), alpha=0.5, mat_index=0, mats=('Ink',), extra_attrs=()):
    me = Item()
    me.vertices = Coll([V((0, 0, 0)), V((1, 0, 0)), V((0, 1, 0))])
    me.attributes = [
        Attr('Col', 'FLOAT_COLOR', 'POINT', [Item(color=colour)] * 3),
        Attr('fade', 'FLOAT', 'POINT', [Item(value=alpha)] * 3),
        Attr('flag', 'BOOLEAN', 'FACE', [Item(value=True)]),
        Attr('id', 'INT', 'POINT', [Item(value=7)] * 3),
        Attr('vel', 'FLOAT_VECTOR', 'POINT', [Item(vector=(0.1, 0.2, 0.3))] * 3),
        Attr('uv', 'FLOAT2', 'CORNER', [Item(vector=(0.25, 0.75))] * 3),
    ] + list(extra_attrs)
    me.polygons = Coll([Poly(mat_index)])
    me.loops = Coll([Loop(0), Loop(1), Loop(2)])
    me.materials = [Mat(m) for m in mats]
    return me

class EO:
    def __init__(self, me): self._me = me
    def to_mesh(self): return self._me
    def to_mesh_clear(self): pass

def mesh_hash(me):
    h = hashlib.md5(); E._mesh_hash(EO(me), h); return h.hexdigest()

base = mesh_hash(mesh())
chk('deterministic: same mesh -> same hash', base == mesh_hash(mesh()))
chk('attribute-only colour change -> hash differs (known-bad pre-fix)',
    base != mesh_hash(mesh(colour=(0.0, 1.0, 0.0, 1.0))))
chk('attribute-only alpha/float change -> hash differs',
    base != mesh_hash(mesh(alpha=0.6)))
chk('polygon material_index change -> hash differs',
    base != mesh_hash(mesh(mat_index=1)))
chk('mesh material identity change -> hash differs',
    base != mesh_hash(mesh(mats=('Other',))))
chk('new attribute appearing -> hash differs',
    base != mesh_hash(mesh(extra_attrs=[Attr('glow', 'FLOAT', 'POINT', [Item(value=1.0)] * 3)])))
reordered = mesh(); reordered.attributes = list(reversed(reordered.attributes))
chk('attribute order alone -> same hash', base == mesh_hash(reordered))
try:
    mesh_hash(mesh(extra_attrs=[Attr('mystery', 'WAT', 'POINT', [Item()])]))
    chk('unreadable attribute raises (caller marks frame unique)', False)
except Exception:
    chk('unreadable attribute raises (caller marks frame unique)', True)

# --- instance identity beyond name+matrix ---
def inst(obj='Grid', data='grid_mesh', mats=('GridMat',), parent='Hub', pid=(1, 2, 3), rid=42):
    o = Item(name=obj, type='MESH', data=Item(name=data),
             material_slots=[Item(material=Mat(m)) for m in mats])
    return Item(object=o, parent=Item(name=parent), instance_object=o,
                persistent_id=pid, random_id=rid, is_instance=True)

ident = E._instance_identity
chk('instance identity deterministic', ident(inst()) == ident(inst()))
chk('instance data identity change -> differs', ident(inst()) != ident(inst(data='other_mesh')))
chk('instance material identity change -> differs', ident(inst()) != ident(inst(mats=('Red',))))
chk('instance parent change -> differs', ident(inst()) != ident(inst(parent='OtherHub')))
chk('instance persistent_id change -> differs', ident(inst()) != ident(inst(pid=(9, 9, 9))))

# --- scene / view-layer custom properties ---
class Props(dict):
    pass

def props_hash(owner):
    h = hashlib.md5(); E._hash_custom_props('T', owner, h); return h.hexdigest()

chk('custom props deterministic', props_hash(Props(crt_glow=0.5)) == props_hash(Props(crt_glow=0.5)))
chk('view-layer prop value change -> hash differs',
    props_hash(Props(crt_glow=0.5)) != props_hash(Props(crt_glow=0.6)))
chk('custom prop appearing -> hash differs',
    props_hash(Props()) != props_hash(Props(crt_glow=0.5)))
chk('vector custom prop change -> hash differs',
    props_hash(Props(tint=[1.0, 0.5, 0.0])) != props_hash(Props(tint=[1.0, 0.5, 0.1])))
chk('nested custom prop change -> hash differs',
    props_hash(Props(cfg=Props(a=1))) != props_hash(Props(cfg=Props(a=2))))
chk('custom prop order alone -> same hash',
    props_hash(Props(a=1, b=2)) == props_hash(Props(b=2, a=1)))

print('RESULT', 'PASS' if not fails else 'FAIL ' + ', '.join(fails))
sys.exit(1 if fails else 0)
