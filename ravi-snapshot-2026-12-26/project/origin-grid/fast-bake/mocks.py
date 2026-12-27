"""Minimal mathutils + bpy stand-ins: enough for origin_grid.bake_objects, records keyframes."""
import sys, types, math
import numpy as np

class Vector:
    __slots__ = ('v',)
    def __init__(self, v=(0., 0., 0.)): self.v = tuple(float(x) for x in v)
    def __iter__(self): return iter(self.v)
    def __len__(self): return len(self.v)
    def __getitem__(self, i): return self.v[i]
    def __add__(self, o): return Vector(a + b for a, b in zip(self.v, o))
    def __sub__(self, o): return Vector(a - b for a, b in zip(self.v, o))
    def __neg__(self): return Vector(-a for a in self.v)
    def __mul__(self, k): return Vector(a * k for a in self.v)
    __rmul__ = __mul__
    def dot(self, o): return sum(a * b for a, b in zip(self.v, o))
    def cross(self, o):
        a, b = self.v, tuple(o)
        return Vector((a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]))
    @property
    def length(self): return math.sqrt(self.dot(self))
    def normalized(self):
        l = self.length; return Vector(a / l for a in self.v) if l else Vector(self.v)
    def normalize(self):
        l = self.length
        if l: self.v = tuple(a / l for a in self.v)
    def copy(self): return Vector(self.v)
    def orthogonal(self):
        x, y, z = self.v
        return Vector((-y, x, 0.)) if abs(z) < .9 else Vector((0., -z, y))

class Quaternion:
    def __init__(self, wxyz): self.q = tuple(float(x) for x in wxyz)
    def __iter__(self): return iter(self.q)
    def __matmul__(self, v):
        w, x, y, z = self.q
        R = np.array([[1-2*(y*y+z*z), 2*(x*y-w*z), 2*(x*z+w*y)],
                      [2*(x*y+w*z), 1-2*(x*x+z*z), 2*(y*z-w*x)],
                      [2*(x*z-w*y), 2*(y*z+w*x), 1-2*(x*x+y*y)]])
        return Vector(R @ np.array(tuple(v)))

def _mat_to_quat(m):
    m = np.asarray(m, dtype='f8')[:3, :3]
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1.) * 2; w = .25 * s
        x = (m[2,1]-m[1,2]) / s; y = (m[0,2]-m[2,0]) / s; z = (m[1,0]-m[0,1]) / s
    elif m[0,0] > m[1,1] and m[0,0] > m[2,2]:
        s = math.sqrt(1. + m[0,0]-m[1,1]-m[2,2]) * 2; w = (m[2,1]-m[1,2]) / s; x = .25*s; y = (m[0,1]+m[1,0])/s; z = (m[0,2]+m[2,0])/s
    elif m[1,1] > m[2,2]:
        s = math.sqrt(1. + m[1,1]-m[0,0]-m[2,2]) * 2; w = (m[0,2]-m[2,0]) / s; x = (m[0,1]+m[1,0])/s; y = .25*s; z = (m[1,2]+m[2,1])/s
    else:
        s = math.sqrt(1. + m[2,2]-m[0,0]-m[1,1]) * 2; w = (m[1,0]-m[0,1]) / s; x = (m[0,2]+m[2,0])/s; y = (m[1,2]+m[2,1])/s; z = .25*s
    return Quaternion((w, x, y, z))

class Matrix:
    def __init__(self, rows): self.m = np.array([tuple(r) for r in rows], dtype='f8')
    def transposed(self): return Matrix(self.m.T)
    def to_quaternion(self): return _mat_to_quat(self.m)
    def normalized(self):
        m = self.m.copy()
        for j in range(3): m[:3, j] /= np.linalg.norm(m[:3, j])
        return Matrix(m)
    @property
    def translation(self): return Vector(self.m[:3, 3])
    def to_scale(self): return Vector([np.linalg.norm(self.m[:3, j]) for j in range(3)])
    def __matmul__(self, v):
        p = self.m @ np.array(tuple(v) + (1.,)); return Vector(p[:3])
    def identity(self): self.m = np.eye(4)

mathutils = types.ModuleType('mathutils'); mathutils.Vector = Vector; mathutils.Matrix = Matrix; mathutils.Quaternion = Quaternion

# ---------------- bpy
class KP:
    def __init__(self): self.co = np.zeros((0, 2))
    def add(self, n): self.co = np.zeros((n, 2))
    def foreach_set(self, name, arr):
        if name == 'co': self.co = np.asarray(arr, dtype='f4').reshape(-1, 2).astype('f8')
    def __len__(self): return len(self.co)
class FC:
    def __init__(self, prop, index): self.data_path, self.array_index, self.keyframe_points = prop, index, KP()
    def update(self): pass
    def evaluate(self, f):
        co = self.keyframe_points.co
        return float(np.interp(f, co[:, 0], co[:, 1]))
class FCs(list):
    def new(self, prop, index=0, action_group=None):
        fc = FC(prop, index); self.append(fc); return fc
class Action:
    def __init__(self, name): self.name, self.fcurves = name, FCs()
class AD:
    def __init__(self): self.action = None
class Coll:
    def __init__(self, name): self.name = name; self.objects = Linker(); self.children = Linker()
class Linker(list):
    def link(self, o): self.append(o)
    def __contains__(self, name): return any(getattr(x, 'name', None) == name for x in self)
class Obj(dict):
    def __init__(self, name, data=None, type_='MESH'):
        super().__init__()
        self.name, self.data, self.type = name, data, type_
        self.location = (0., 0., 0.); self.rotation_quaternion = (1., 0., 0., 0.); self.scale = (1., 1., 1.)
        self.color = (1., 1., 1., 1.); self.hide_render = False; self.parent = None
        self.matrix_parent_inverse = Matrix(np.eye(4)); self.animation_data = None
        self.rotation_mode = 'XYZ'; self.empty_display_size = 1.; self.visible_shadow = True
        self.matrix_world = Matrix(np.eye(4)); self.bound_box = []
    def animation_data_clear(self): self.animation_data = None
    def animation_data_create(self):
        self.animation_data = AD(); return self.animation_data
    def value(self, prop, i, f):
        ad = self.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                if fc.data_path == prop and fc.array_index == i: return fc.evaluate(f)
        return float(getattr(self, prop)[i])
class Store(dict):
    def __init__(self, factory): super().__init__(); self.factory = factory
    def get(self, name, d=None): return dict.get(self, name, d)
    def new(self, name, *a):
        x = self.factory(name, *a); self[name] = x; return x
class Mesh:
    def __init__(self, name): self.name = name; self.materials = []
    def from_pydata(self, v, e, f): pass
    def update(self): pass
class Mat:
    def __init__(self, name): self.name = name

def make_bpy():
    bpy = types.ModuleType('bpy'); data = types.SimpleNamespace()
    data.collections = Store(Coll); data.objects = Store(lambda n, d=None: Obj(n, d, 'EMPTY' if d is None else 'MESH'))
    data.meshes = Store(Mesh); data.materials = Store(Mat); data.actions = Store(Action)
    bpy.data = data
    return bpy

class Cam:
    def __init__(self): self.data = types.SimpleNamespace(lens=50., sensor_width=36.); self.matrix_world = None
class Render: resolution_x, resolution_y, resolution_percentage = 1280, 720, 100

def look_at(eye, target):
    eye, target = np.array(eye, 'f8'), np.array(target, 'f8')
    back = eye - target; back /= np.linalg.norm(back)
    right = np.cross((0, 0, 1.), back); right /= np.linalg.norm(right)
    up = np.cross(back, right)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = right, up, back, eye
    return Matrix(m)

class Scene:
    """Camera eye(f) path; label/head/shaft objects whose matrix_world/colour come from functions of f."""
    def __init__(self, frame_start, frame_end, eye, target, movers):
        self.frame_start, self.frame_end = frame_start, frame_end
        self.render = Render(); self.camera = Cam(); self.collection = Coll('Scene')
        self.eye, self.target, self.movers = eye, target, movers   # movers: [(obj, fn(f, obj))]
        self.objects = [o for o, _ in movers]
        self.frame_current = None; self.frame_set(frame_start)
    def frame_set(self, f):
        self.frame_current = f
        self.camera.matrix_world = look_at(self.eye(f), self.target(f))
        for o, fn in self.movers: fn(f, o)
