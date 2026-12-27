#!/usr/bin/env python3
"""U2-LEADER-FADE self-test (Dec 25 2026). Plain Python, fake bpy, no Blender, seconds.

labels.animate_leader(mode='fade') must fade the leader through kit/fades (one view layer): the leader is its own
control, 2 Bezier keys on ['sz_fade'] (1 -> 0, smoothstep), presence through asset_place.add_presence (CONSTANT,
hidden before), its local material given the ADD-0 fade node; no colour-alpha keys, no 'dissolves' triplet.
Proof link: the fake scene is exported as a GEN dump and run through unit2-build/check_fades.py:
  new animate_leader  -> C1, C2, C3 (and C4-C6) PASS
  old animate_leader  (kit/backup_src/labels.pre-leaderfade-20261225.py, per-object colour alpha) -> FAILS.
Also: grow mode unchanged (scale keys + hidden on the 1e-5 hold frame).
"""
import importlib.util, os, sys, types

K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)
OLD = os.path.join(K, 'backup_src', 'labels.pre-leaderfade-20261225.py')
res = []


def t(name, cond, info=''):
    res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info)


# ------------------------------------------------------------------ fake bpy (API used by labels/fades/asset_place)
class KP:
    def __init__(self):
        self.co = (0.0, 0.0); self.interpolation = 'BEZIER'
        self.handle_left_type = self.handle_right_type = 'AUTO_CLAMPED'; self.handle_left = self.handle_right = (0.0, 0.0)


class KPs(list):
    def clear(self): del self[:]
    def add(self, n): self.extend(KP() for _ in range(n))
    def insert(self, f, v):
        for k in self:
            if k.co[0] == f: k.co = (f, v); return k
        k = KP(); k.co = (f, v); self.append(k); self.sort(key=lambda k: k.co[0]); return k


def bez(p0, p1, p2, p3, u):
    a = (1 - u) ** 3; b = 3 * (1 - u) ** 2 * u; c = 3 * (1 - u) * u * u; d = u ** 3
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


class FC:
    def __init__(self, path, index=0):
        self.data_path = path; self.array_index = index; self.keyframe_points = KPs(); self.extrapolation = 'CONSTANT'
    def update(self):
        self.keyframe_points.sort(key=lambda k: k.co[0])
        for k in self.keyframe_points:      # AUTO handles recomputed (smooth-ish), FREE untouched
            if k.handle_left_type != 'FREE': k.handle_left = (k.co[0] - 1.0, k.co[1])
            if k.handle_right_type != 'FREE': k.handle_right = (k.co[0] + 1.0, k.co[1])
    def evaluate(self, f):
        kp = sorted(self.keyframe_points, key=lambda k: k.co[0])
        if f <= kp[0].co[0]: return kp[0].co[1]
        if f >= kp[-1].co[0]: return kp[-1].co[1]
        for a, b in zip(kp, kp[1:]):
            if a.co[0] <= f < b.co[0]:
                if a.interpolation == 'CONSTANT': return a.co[1]
                if a.interpolation == 'LINEAR': return a.co[1] + (b.co[1] - a.co[1]) * (f - a.co[0]) / (b.co[0] - a.co[0])
                lo, hi = 0.0, 1.0
                for _ in range(60):
                    m = (lo + hi) / 2
                    if bez(a.co, a.handle_right, b.handle_left, b.co, m)[0] < f: lo = m
                    else: hi = m
                return bez(a.co, a.handle_right, b.handle_left, b.co, (lo + hi) / 2)[1]


class FCs(list):
    def find(self, path, index=0):
        return next((c for c in self if c.data_path == path and c.array_index == index), None)
    def new(self, path, index=0):
        c = FC(path, index); self.append(c); return c


class Action:
    def __init__(self, name): self.name = name; self.fcurves = FCs()


class AD:
    def __init__(self): self.action = None; self.drivers = []


class Sock:
    def __init__(self, node, name, default=None): self.node = node; self.name = name; self.links = []; self.default_value = default


class Socks(list):
    def __getitem__(self, k):
        if isinstance(k, int): return list.__getitem__(self, k)
        return next(s for s in self if s.name == k)


class Node:
    SPEC = {'ShaderNodeAttribute': ('ATTRIBUTE', [], ['Color', 'Vector', 'Fac', 'Alpha']),
            'ShaderNodeMath': ('MATH', ['Value', 'Value_001'], ['Value']),
            'ShaderNodeBsdfTransparent': ('BSDF_TRANSPARENT', ['Color'], ['BSDF']),
            'ShaderNodeMixShader': ('MIX_SHADER', ['Fac', 'Shader', 'Shader_001'], ['Shader']),
            'ShaderNodeAddShader': ('ADD_SHADER', ['Shader', 'Shader_001'], ['Shader']),
            'ShaderNodeOutputMaterial': ('OUTPUT_MATERIAL', ['Surface', 'Volume'], [])}
    def __init__(self, idn):
        self.type, ins, outs = self.SPEC[idn]; self.name = idn; self.is_active_output = True
        self.inputs = Socks(Sock(self, n, 0.0) for n in ins); self.outputs = Socks(Sock(self, n) for n in outs)


class Link:
    def __init__(self, a, b): self.from_socket = a; self.to_socket = b; self.from_node = a.node; self.to_node = b.node


class Nodes(list):
    def new(self, idn): n = Node(idn); self.append(n); return n
    def __contains__(self, name): return any(n.name == name for n in self)


class Links(list):
    def new(self, a, b):
        for l in list(b.links): self.remove(l)
        l = Link(a, b); self.append(l); a.links.append(l); b.links.append(l); return l
    def remove(self, l):
        list.remove(self, l); l.from_socket.links.remove(l); l.to_socket.links.remove(l)


class Mat:
    """labels.material contract: Body diffuse + Bounce emission -> Add Shader -> Output."""
    def __init__(self, name):
        self.name = name; self.library = None; self.node_tree = types.SimpleNamespace(nodes=Nodes(), links=Links())
        nt = self.node_tree; add = nt.nodes.new('ShaderNodeAddShader'); out = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(add.outputs['Shader'], out.inputs['Surface'])


class Obj:
    def __init__(self, name, mat):
        self.name = name; self.library = None; self.override_library = None; self.animation_data = None
        self.type = 'MESH'; self.instance_type = 'NONE'; self.parent = None; self.color = [1.0, 1.0, 1.0, 1.0]
        self.scale = [0.005, 0.005, 0.5]; self.hide_render = False; self._d = {'kit_leader_length': 0.5, 'kit_leader_radius': 0.005}
        self.material_slots = [types.SimpleNamespace(material=mat)]
    def animation_data_create(self): self.animation_data = AD(); return self.animation_data
    def get(self, k, d=None): return self._d.get(k, d)
    def keys(self): return list(self._d)
    def __contains__(self, k): return k in self._d
    def __setitem__(self, k, v): self._d[k] = v
    def __getitem__(self, k): return self._d[k]
    def keyframe_insert(self, path, index=-1, frame=0, group=None):
        ad = self.animation_data or self.animation_data_create()
        if ad.action is None: ad.action = Action(self.name + ' Action')
        val = getattr(self, path); vals = list(val) if isinstance(val, (list, tuple)) else [val]
        for i in (range(len(vals)) if index == -1 else [index]):
            c = ad.action.fcurves.find(path, i) or ad.action.fcurves.new(path, i)
            c.keyframe_points.insert(float(frame), float(vals[i]))


fake = types.ModuleType('bpy')
fake.data = types.SimpleNamespace(actions=types.SimpleNamespace(new=lambda n: Action(n)))
sys.modules['bpy'] = fake
for m in ('asset_place', 'fades', 'labels'):
    sys.modules.pop(m, None)
import asset_place as AP
AP.bpy = fake
import fades as F
import labels as L
spec_ = importlib.util.spec_from_file_location('labels_old', OLD)
LO = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(LO)
cspec = importlib.util.spec_from_file_location('check_fades', os.path.join(K, '..', 'unit2-build', 'check_fades.py'))
CF = importlib.util.module_from_spec(cspec); cspec.loader.exec_module(CF)

N, S, FR = 120, 20, 8


def fc_of(o, path, idx=0):
    ad = o.animation_data
    return ad.action.fcurves.find(path, idx) if ad and ad.action else None


def gen_dump(o, mat):
    pc = fc_of(o, 'hide_render'); fz = fc_of(o, F.PATH)
    fade = {str(f): v for f in range(1, N + 1) for v in [fz.evaluate(f) if fz else 0.0] if v}
    hidden, prev = [], None
    for f in range(1, N + 1):
        h = int(bool(pc.evaluate(f))) if pc else 0
        if h != prev: hidden.append([f, h]); prev = h
    names = [n.name for n in mat.node_tree.nodes]
    return dict(frames=[1, N], view_layers=[dict(name='View Layer', use=True)], compositor_mix=False,
                objects={o.name: dict(fade=fade, hidden=hidden, hide_viewport_keyed=False,
                                      sz_fade_keys=[[k.co[0], k.co[1]] for k in fz.keyframe_points] if fz else [],
                                      driven_from=None, instanced_by=None, materials=[mat.name], bbox={})},
                presence_curves={o.name: dict(interp=[k.interpolation for k in pc.keyframe_points])} if pc else {},
                materials={mat.name: dict(reads_sz_fade=F.NODE['attr'] in names, add_zero=F.NODE['add'] in names)})


FIX1 = dict(frames=[1, N], objects={'Leader': dict(dissolves=[S, S + FR, 1], parent=None)})
CF.add_measured(FIX1, 1.0 / 3.0)   # measured FIX1 opacity (U2-FADES-C2-MEASURED: C2 needs the measured curve)
SPEC = dict(schema=F.SCHEMA, property=F.PROP, groups=[dict(
    id='F-0020-leader', control='Leader', members=['Leader'], kind='enter', first=S, last=S + FR, curve='smoothstep',
    hide_after=True, asset_type='leader line', reason='leader comes in with its tag over the tag grow frames')])

# ---- new
m = Mat('Inlay | #33271C'); ln = Obj('Leader', m)
r = L.animate_leader(ln, S, FR, 'fade')
fz = fc_of(ln, F.PATH); pc = fc_of(ln, 'hide_render')
t('returns (start, end)', r == (S, S + FR), r)
t('2 sz_fade keys 1 -> 0, FREE flat handles', fz is not None and [(k.co[0], k.co[1]) for k in fz.keyframe_points] == [(20.0, 1.0), (28.0, 0.0)]
  and all(k.handle_left_type == 'FREE' for k in fz.keyframe_points))
err = max(abs((1 - fz.evaluate(f)) - F.smoothstep((f - S) / FR)) for f in range(S, S + FR + 1))
t('opacity = FIX1 smoothstep on every span frame', err < 1e-9, '%.1e' % err)
t('presence CONSTANT: hidden <= 19, shown from 20', all(k.interpolation == 'CONSTANT' for k in pc.keyframe_points)
  and [pc.evaluate(f) for f in (1, 19, 20, 28, 119)] == [1, 1, 0, 0, 0])
t('no colour-alpha keys, no dissolves triplet', fc_of(ln, 'color', 3) is None and 'dissolves' not in ln.keys())
t('material got the ADD-0 fade node (Add Shader kept as the solid branch)', F.NODE['mix'] in m.node_tree.nodes
  and F.NODE['add'] in m.node_tree.nodes)
fl, fg = CF.check(FIX1, gen_dump(ln, m), SPEC)
t('new leader -> check_fades C1, C2, C3 PASS (and C4-C6)', all(not v for v in fl.values()), {k: v[:2] for k, v in fl.items() if v})

# ---- old (known-bad)
m2 = Mat('Inlay | #33271C'); lo = Obj('Leader', m2)
LO.animate_leader(lo, S, FR, 'fade')
fl2, _ = CF.check(FIX1, gen_dump(lo, m2), SPEC)
bad = sorted(k for k, v in fl2.items() if v)
t('OLD leader (colour alpha) FAILS check_fades (C2 curve not on sz_fade)', 'C2' in bad, bad)

# ---- grow unchanged
g = Obj('Leader grow', Mat('Inlay | #000000')); L.animate_leader(g, 20, 9, 'grow')
sz = fc_of(g, 'scale', 2); hp = fc_of(g, 'hide_render')
t('grow mode unchanged: z scale 1e-5 -> 0.5, hidden on the hold frame only', sz.evaluate(20) == 1e-5 and sz.evaluate(29) == 0.5
  and [hp.evaluate(f) for f in (19, 20, 21)] == [1, 1, 0] and fc_of(g, F.PATH) is None)
try:
    L.animate_leader(g, 50, 8, 'pop'); t('bad mode refused', False)
except ValueError:
    t('bad mode refused', True)

# ---- U4-KIT-LEADER-EXIT: leader leaves with its label (Unit 4 SO-5 values from unit4-build/spec-rows-B-fill.json:
# enter f-7 over 8 (leaders.json), exit f3 over 14 = the tray name labels' shrink f3-17, gone after f16/17)
import arrow_layer as AL
import leader_rig as LR
ENT, EXV = {'frame': -7, 'frames': 8, 'mode': 'fade'}, {'frame': 3, 'frames': 14, 'mode': 'fade'}


def leader_gone_with_label(o):
    """The check: drawn (sz_fade 0, shown) through the hold, fading 0 -> 1 over f3-17, hidden from f18 on."""
    fz = fc_of(o, F.PATH); pc = fc_of(o, 'hide_render')
    if fz is None or pc is None:
        return False
    return (abs(fz.evaluate(2)) < 1e-9 and abs(fz.evaluate(3)) < 1e-9 and 0 < fz.evaluate(10) < 1
            and abs(fz.evaluate(17) - 1) < 1e-9 and [pc.evaluate(f) for f in (2, 3, 17, 18, 46)] == [0, 0, 0, 1, 1])


mx = Mat('Map | carrack | line'); lx = Obj('Leader thread | carrack', mx)
L.animate_leader(lx, ENT['frame'], ENT['frames'], 'fade')
rx = AL.key_leader_exit(lx, EXV)
fz = fc_of(lx, F.PATH); pc = fc_of(lx, 'hide_render')
t('EXIT returns (3, 17)', rx == (3, 17), rx)
t('EXIT sz_fade keys: enter 1 -> 0 kept, exit 0 -> 1 over f3-17',
  [(k.co[0], k.co[1]) for k in fz.keyframe_points] == [(-7.0, 1.0), (1.0, 0.0), (3.0, 0.0), (17.0, 1.0)],
  [(k.co[0], k.co[1]) for k in fz.keyframe_points])
err = max(abs(fz.evaluate(f) - F.smoothstep((f - 3) / 14.0)) for f in range(3, 18))
t('EXIT opacity = smoothstep over the label shrink frames', err < 1e-9, '%.1e' % err)
t('EXIT presence CONSTANT: hidden <= -8, shown -7..17, hidden from 18 (enter presence kept)',
  all(k.interpolation == 'CONSTANT' for k in pc.keyframe_points)
  and [pc.evaluate(f) for f in (-8, -7, 1, 17, 18, 46)] == [1, 0, 0, 0, 1, 1], [pc.evaluate(f) for f in (-8, -7, 1, 17, 18, 46)])
t('EXIT new kit: leader gone with its label', leader_gone_with_label(lx))
# known-bad: the pre-change kit built enter only (labels.animate_leader); old LEADER_ITEM_KEYS refused `exit` outright
lo2 = Obj('Leader thread | houseboat', Mat('Map | houseboat | line'))
L.animate_leader(lo2, ENT['frame'], ENT['frames'], 'fade')
t('KB OLD kit (enter only) FAILS the check: leader still drawn at f18-46', not leader_gone_with_label(lo2))
ospec = importlib.util.spec_from_file_location('arrow_layer_old', os.path.join(K, 'backup_src', 'arrow_layer.pre-leaderexit-20261226.py'))
ALO = importlib.util.module_from_spec(ospec); ospec.loader.exec_module(ALO)
t('KB OLD LEADER_ITEM_KEYS had no exit route (new adds exactly exit)', 'exit' not in ALO.LEADER_ITEM_KEYS
  and AL.LEADER_ITEM_KEYS - ALO.LEADER_ITEM_KEYS == {'exit'})
ok_v = LR.leader_exit({'exit': EXV}, 'Leader thread | carrack', ENT) == EXV
t('EXIT Unit 4 values validate (frame 3 > enter end -7+8 = 1)', ok_v)
for bad in ({'frame': 3, 'frames': 0}, {'frame': 3, 'frames': -14}, {'frame': 3, 'frames': '14'},
            {'frame': 3, 'frames': 14.0}, {'frame': 3, 'frames': None}, {'frame': 1, 'frames': 14}):
    try:
        LR.leader_exit({'exit': bad}, 'Leader thread | carrack', ENT); t('EXIT refuses %r' % (bad,), False)
    except ValueError as e:
        t('EXIT refuses %r by name' % (bad,), 'Leader thread | carrack' in str(e) and 'exit.' in str(e), str(e))
t('EXIT absent -> None', LR.leader_exit({}, 'x', ENT) is None and LR.leader_exit({'exit': None}, 'x', ENT) is None)
print('SELFTEST leader_fade %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
sys.exit(0 if all(res) else 1)
