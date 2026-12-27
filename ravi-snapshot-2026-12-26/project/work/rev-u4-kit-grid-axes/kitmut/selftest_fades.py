#!/usr/bin/env python3
"""U2-FADES-KIT self-test of kit/fades.py with fake bpy objects (no Blender, seconds).

Proves:
 1. key_fade writes 2 Bezier keys per event with flat 1/3-span handles; evaluating that cubic Bezier reproduces FIX1's
    smoothstep within 1e-9 on every frame; events merge (enter then exit), overlap is refused, presence goes through
    add_presence (CONSTANT, shown through the fade, hidden after). exits.exit_dissolve keys the control the same way.
 2. drive_members: 1:1 SINGLE_PROP driver from the control, refuses linked originals and members with own keys.
 3. ensure_fade_material: inserts Attribute(INSTANCER, sz_fade) -> ADD 0 (clamped) -> Mix(surface, white Transparent)
    -> Output; idempotent; a material with no surface link is left alone.
 4. check_spec / groups_from_fix1 / strip_old_dissolve on fakes.
 5. Link to the check: a fake scene built by apply_spec from a spec, exported as a GEN dump by evaluating the fake
    curves/drivers/presence, PASSES unit2-build/check_fades.py; the same scene built with the OLD exit_dissolve
    (per-object colour alpha) FAILS it.
"""
import copy, importlib.util, json, os, sys, types

K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)
res = []


def t(name, cond, info=''):
    res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info)


# ------------------------------------------------------------------ fake bpy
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
        for k in self.keyframe_points:     # mimic Blender recomputing AUTO handles (must not touch FREE ones)
            if k.handle_left_type != 'FREE': k.handle_left = (k.co[0] - 99, 7.0)
            if k.handle_right_type != 'FREE': k.handle_right = (k.co[0] + 99, 7.0)
    def evaluate(self, f):
        kp = sorted(self.keyframe_points, key=lambda k: k.co[0])
        if f <= kp[0].co[0]: return kp[0].co[1]
        if f >= kp[-1].co[0]: return kp[-1].co[1]
        for a, b in zip(kp, kp[1:]):
            if a.co[0] <= f < b.co[0]:
                if a.interpolation == 'CONSTANT': return a.co[1]
                if a.interpolation == 'LINEAR': return a.co[1] + (b.co[1] - a.co[1]) * (f - a.co[0]) / (b.co[0] - a.co[0])
                lo, hi = 0.0, 1.0                        # solve x(u) = f by bisection (x monotonic for sane handles)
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
    def remove(self, c): list.remove(self, c)


class Action:
    def __init__(self, name): self.name = name; self.fcurves = FCs()


class AD:
    def __init__(self): self.action = None; self.drivers = []


class Var:
    def __init__(self): self.name = ''; self.type = ''; self.targets = [types.SimpleNamespace(id_type='', id=None, data_path='')]


class Vars(list):
    def new(self): v = Var(); self.append(v); return v
    def remove(self, v): list.remove(self, v)


class Drv:
    def __init__(self): self.type = 'SCRIPTED'; self.variables = Vars()


class Obj:
    def __init__(self, name, library=None, type='MESH', parent=None, materials=()):
        self.name = name; self.library = library; self.override_library = None; self.animation_data = None
        self.type = type; self.instance_type = 'NONE'; self.parent = parent; self.color = [1, 1, 1, 1]
        self.hide_render = False; self._d = {}; self.materials = list(materials)
    @property
    def children_recursive(self):
        return [o for o in SCENE.objects if self._anc(o)]
    def _anc(self, o):
        p = o.parent
        while p is not None:
            if p is self: return True
            p = p.parent
        return False
    def animation_data_create(self): self.animation_data = AD(); return self.animation_data
    def get(self, k, d=None): return self._d.get(k, d)
    def __setitem__(self, k, v): self._d[k] = v
    def __getitem__(self, k): return self._d[k]
    def driver_add(self, path):
        ad = self.animation_data or self.animation_data_create()
        d = types.SimpleNamespace(data_path=path, driver=Drv()); ad.drivers.append(d); return d
    def keyframe_insert(self, path, index=-1, frame=0):
        ad = self.animation_data or self.animation_data_create()
        if ad.action is None: ad.action = Action(self.name + ' Action')
        val = getattr(self, path); vals = list(val) if isinstance(val, (list, tuple)) else [val]
        for i in (range(len(vals)) if index == -1 else [index]):
            c = ad.action.fcurves.find(path, i) or ad.action.fcurves.new(path, i)
            c.keyframe_points.insert(float(frame), float(vals[i]))


# node tree fakes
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
            'ShaderNodeBsdfPrincipled': ('BSDF_PRINCIPLED', ['Base Color', 'Alpha'], ['BSDF']),
            'ShaderNodeOutputMaterial': ('OUTPUT_MATERIAL', ['Surface', 'Volume'], [])}
    def __init__(self, idn):
        self.type, ins, outs = self.SPEC[idn]; self.name = idn; self.is_active_output = True
        self.inputs = Socks(Sock(self, n, 0.0) for n in ins); self.outputs = Socks(Sock(self, n) for n in outs)


class Link:
    def __init__(self, a, b): self.from_socket = a; self.to_socket = b; self.from_node = a.node; self.to_node = b.node


class Nodes(list):
    def new(self, idn): n = Node(idn); self.append(n); return n
    def __contains__(self, name): return any(n.name == name for n in self)
    def remove(self, n): list.remove(self, n)


class Links(list):
    def new(self, a, b):
        for l in list(b.links): self.remove(l)
        l = Link(a, b); self.append(l); a.links.append(l); b.links.append(l); return l
    def remove(self, l):
        list.remove(self, l); l.from_socket.links.remove(l); l.to_socket.links.remove(l)


class Mat:
    def __init__(self, name, surface=True):
        self.name = name; self.node_tree = types.SimpleNamespace(nodes=Nodes(), links=Links())
        nt = self.node_tree; p = nt.nodes.new('ShaderNodeBsdfPrincipled'); o = nt.nodes.new('ShaderNodeOutputMaterial')
        if surface: nt.links.new(p.outputs['BSDF'], o.inputs['Surface'])


SCENE = types.SimpleNamespace(objects=[])
fake = types.ModuleType('bpy')
fake.data = types.SimpleNamespace(actions=types.SimpleNamespace(new=lambda n: Action(n)),
                                  objects=types.SimpleNamespace(remove=lambda o, do_unlink=True: SCENE.objects.remove(o)))
sys.modules['bpy'] = fake
for m in ('asset_place', 'exits', 'fades'):
    sys.modules.pop(m, None)
import asset_place as AP
AP.bpy = fake
import fades as F
import exits as X

def curve(o, path):
    return o.animation_data.action.fcurves.find(path, 0)


# ------------------------------------------------------------------ 1. key_fade
c = Obj('Card A', type='EMPTY')
F.key_fade(c, 419, 455, 'exit')
fc = curve(c, F.PATH)
t('key_fade: 2 BEZIER keys, FREE flat handles at 1/3 span', len(fc.keyframe_points) == 2 and all(
    k.interpolation == 'BEZIER' and k.handle_left_type == 'FREE' and k.handle_left[1] == k.co[1] == k.handle_right[1]
    for k in fc.keyframe_points) and abs(fc.keyframe_points[0].handle_right[0] - 431.0) < 1e-9)
err = max(abs(fc.evaluate(f) - F.smoothstep((f - 419) / 36.0)) for f in range(419, 456))
t('2-key flat-handle Bezier == FIX1 smoothstep on every span frame', err < 1e-9, 'max err %.2e' % err)
err2 = max(abs(fc.evaluate(f + 0.37) - F.smoothstep((f + 0.37 - 419) / 36.0)) for f in range(419, 455))
t('... and between frames (motion blur / subframes)', err2 < 1e-9, '%.2e' % err2)
pc = curve(c, 'hide_render')
t('exit presence: shown 419-455, hidden from 456, CONSTANT', all(k.interpolation == 'CONSTANT' for k in pc.keyframe_points)
  and pc.evaluate(455) == 0 and pc.evaluate(456) == 1 and pc.evaluate(100) == 0)
a = Obj('Arrow B', type='EMPTY')
F.key_fade(a, 300, 320, 'exit'); F.key_fade(a, 100, 115, 'enter')
fa = curve(a, F.PATH); ev = F.events_from(a[F.EVENTS])
vals = {f: round(fa.evaluate(f), 6) for f in (1, 100, 115, 200, 300, 320, 500)}
t('events merge in any order: enter 100-115 then exit 300-320', ev == [(100, 115, 'enter'), (300, 320, 'exit')] and
  vals == {1: 1.0, 100: 1.0, 115: 0.0, 200: 0.0, 300: 0.0, 320: 1.0, 500: 1.0} and len(fa.keyframe_points) == 4, vals)
t('fade_value mirrors the written curve', all(abs(F.fade_value(ev, f) - fa.evaluate(f)) < 1e-9 for f in range(1, 600)))
pa = curve(a, 'hide_render')
t('enter+exit presence: hidden <=99, shown 100-320, hidden 321+', [pa.evaluate(f) for f in (1, 99, 100, 320, 321)] == [1, 1, 0, 0, 1])
try:
    F.key_fade(a, 310, 330, 'exit'); t('overlap on one control refused', False)
except AssertionError:
    t('overlap on one control refused', True)
# U2-FADES-C2-MEASURED: measured handle ratio, independent anchor = the fake FC's own Bezier evaluator
hm = Obj('Measured', type='EMPTY'); F.key_fade(hm, 419, 455, 'exit', handle=0.3904)
fm = curve(hm, F.PATH)
t('key_fade handle=0.3904: flat FREE handles at 0.3904 of the span',
  abs(fm.keyframe_points[0].handle_right[0] - (419 + 0.3904 * 36)) < 1e-9
  and abs(fm.keyframe_points[1].handle_left[0] - (455 - 0.3904 * 36)) < 1e-9 and hm[F.HANDLES] == [0.3904])
e3 = max(abs(fm.evaluate(f) - F.bezier_flat((f - 419) / 36.0, 0.3904)) for f in range(419, 456))
t('written curve (fake-Blender Bezier) == fades.bezier_flat(h) on every span frame', e3 < 1e-6, '%.2e' % e3)
e4 = max(abs(F.bezier_flat(i / 36.0, 0.3904) - F.smoothstep(i / 36.0)) for i in range(37))
t('h 0.3904 differs from smoothstep by more than the C2 tolerance 0.01', e4 > 0.01, '%.4f' % e4)
h_fit, r_fit = F.fit_handle([fm.evaluate(f) for f in range(419, 456)])
t('fit_handle recovers the ratio from samples of the written curve', abs(h_fit - 0.3904) < 1e-3 and r_fit < 1e-4, (h_fit, r_fit))
ss_ = Obj('Same kind', type='EMPTY'); F.key_fade(ss_, 100, 115, 'exit')
try:
    F.key_fade(ss_, 300, 320, 'exit'); t('two exits in a row on one control refused', False)
except AssertionError:
    t('two exits in a row on one control refused', True)
try:
    F.normalise_measured([0.8, 0.5, 0.0], 'exit'); t('partial-amplitude measured fade refused', False)
except AssertionError:
    t('partial-amplitude measured fade refused', True)
# U2-BUILDER-CAMERA-KEYS: a fade curve whose event keys collide fails by name
try:
    F._write_fade_curve(Obj('Collide', type='EMPTY'), [(100, 115, 'exit'), (115, 130, 'enter')])
    t('colliding fade event keys refused', False)
except AssertionError as e:
    t('colliding fade event keys refused', 'strictly increasing' in str(e), str(e)[:100])
d = Obj('Dissolve via exits', type='EMPTY'); X.exit_dissolve(d, 200, frames=14)
t('exits.exit_dissolve keys the control sz_fade (2 keys) + presence, no colour alpha',
  len(curve(d, F.PATH).keyframe_points) == 2 and curve(d, 'color') is None and curve(d, 'hide_render').evaluate(215) == 1
  and curve(d, 'hide_render').evaluate(214) == 0)

# ------------------------------------------------------------------ 2. drive_members
m1 = Obj('m1'); m2 = Obj('m2')
F.drive_members(c, [c, m1, m2])
dr = m1.animation_data.drivers[0]
t('drive_members: 1:1 SINGLE_PROP driver from the control, rest prop 0', dr.data_path == F.PATH and dr.driver.type == 'AVERAGE'
  and len(dr.driver.variables) == 1 and dr.driver.variables[0].targets[0].id is c and m1[F.PROP] == 0.0 and not c.animation_data.drivers)
try:
    F.drive_members(c, [Obj('lnk', library='lib')]); t('drive_members refuses linked original', False)
except AssertionError:
    t('drive_members refuses linked original', True)
mk = Obj('keyed'); F.key_fade(mk, 10, 20)
try:
    F.drive_members(c, [mk]); t('drive_members refuses a member with its own sz_fade keys', False)
except AssertionError:
    t('drive_members refuses a member with its own sz_fade keys', True)

# ------------------------------------------------------------------ 3. ensure_fade_material
mt = Mat('M ink')
r1 = F.ensure_fade_material(mt); r2 = F.ensure_fade_material(mt)
nt = mt.node_tree; nm = {n.name: n for n in nt.nodes}
out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); mx = nm[F.NODE['mix']]
wired = (out.inputs['Surface'].links[0].from_node is mx and mx.inputs[0].links[0].from_node is nm[F.NODE['add']]
         and nm[F.NODE['add']].inputs[0].links[0].from_node is nm[F.NODE['attr']]
         and mx.inputs[1].links[0].from_node.type == 'BSDF_PRINCIPLED' and mx.inputs[2].links[0].from_node is nm[F.NODE['tr']])
t('ensure_fade_material wires Attribute -> ADD0 -> Mix(surface, transparent) -> Output', r1 == 'added' and wired)
at = nm[F.NODE['attr']]; ad_ = nm[F.NODE['add']]
t('attribute INSTANCER sz_fade, ADD 0 clamped, transparent white', at.attribute_type == 'INSTANCER' and at.attribute_name == 'sz_fade'
  and ad_.operation == 'ADD' and ad_.use_clamp and ad_.inputs[1].default_value == 0.0
  and tuple(nm[F.NODE['tr']].inputs['Color'].default_value) == (1, 1, 1, 1))
t('ensure_fade_material idempotent (second call adds nothing)', r2 == 'present' and len(nt.nodes) == 6)
t('material without a surface link left alone', F.ensure_fade_material(Mat('M none', surface=False)) == 'no-surface')

# ------------------------------------------------------------------ 4. check_spec / groups_from_fix1 / strip
good_g = dict(id='G1', control='Card A', members='children_recursive', kind='exit', first=419, last=455, curve='smoothstep',
              asset_type='card layer', reason='whole card layer clears at once')
t('check_spec accepts a good spec', F.check_spec(dict(schema=F.SCHEMA, groups=[good_g])) == [])
bads = [dict(good_g, kind='fade'), dict(good_g, first=455, last=419), dict(good_g, curve='linear'), dict(good_g, reason=''),
        dict(good_g, members=[])]
t('check_spec rejects bad kind/span/curve/reason/members (5 cases)', all(F.check_spec(dict(schema=F.SCHEMA, groups=[b])) for b in bads))
t('check_spec rejects overlapping events on one control',
  bool(F.check_spec(dict(schema=F.SCHEMA, groups=[good_g, dict(good_g, id='G2', first=440, last=470)]))))
t('check_spec rejects wrong schema', bool(F.check_spec(dict(schema='x', groups=[]))))
t('check_spec rejects two exits in a row on one control',
  bool(F.check_spec(dict(schema=F.SCHEMA, groups=[good_g, dict(good_g, id='G2', first=500, last=520)]))))
t('check_spec: bezier_flat needs handle + handle_source; accepted with both',
  bool(F.check_spec(dict(schema=F.SCHEMA, groups=[dict(good_g, curve='bezier_flat')])))
  and bool(F.check_spec(dict(schema=F.SCHEMA, groups=[dict(good_g, curve='bezier_flat', handle=0.39)])))
  and not F.check_spec(dict(schema=F.SCHEMA, groups=[dict(good_g, curve='bezier_flat', handle=0.39,
                                                          handle_source='fit to measured FIX1 alpha')])))
fx = {'Card A': dict(dissolves=[419, 455, 0], parent=None), 'Card A | t': dict(dissolves=[419, 455, 0], parent='Card A'),
      'Lone': dict(dissolves=[419, 455, 0], parent=None), 'Desk': dict(parent=None)}
rows = F.groups_from_fix1(fx)
t('groups_from_fix1: groups by event + faded ancestor', [(r['control'], r['members']) for r in rows] ==
  [('Card A', ['Card A', 'Card A | t']), ('Lone', ['Lone'])], [(r['control'], r['members']) for r in rows])

vl = [types.SimpleNamespace(name='View Layer'), types.SimpleNamespace(name='Under the prints')]
class VLs(list):
    def __getitem__(self, k): return list.__getitem__(self, k) if isinstance(k, int) else next(v for v in self if v.name == k)
    def remove(self, v): list.remove(self, v)
sc = types.SimpleNamespace(view_layers=VLs(vl), objects=[], use_nodes=False, node_tree=None)
SCENE.objects = sc.objects
p = Obj('Clear plate | Card A'); o = Obj('Card'); o.color[3] = 1; o.keyframe_insert('color', index=3, frame=5)
o.hide_render = False; o.keyframe_insert('hide_viewport' if hasattr(o, 'hide_viewport') else 'hide_render', frame=5)
o.hide_viewport = False; o.keyframe_insert('hide_viewport', frame=6)
sc.objects += [p, o]
rep = F.strip_old_dissolve(sc)
t('strip_old_dissolve: 2nd layer, Clear plate copy, color[3] + hide_viewport curves removed; hide_render kept',
  rep['view_layers_removed'] == ['Under the prints'] and rep['clear_plates'] == 1 and len(sc.view_layers) == 1
  and curve(o, 'color') is None and curve(o, 'hide_viewport') is None and curve(o, 'hide_render') is not None, rep)

# Blender-like compositor fake: nt.links is iterable, each link has from/to node+socket, removing a node drops
# every link touching it (as Blender does). Sockets use Blender's REAL names/order/types (REV-U2-STRIP): MixRGB and
# AlphaOver inputs are Fac(VALUE), Image(RGBA), Image(RGBA) -- input 0 is Fac, NOT the kept picture. FIX1 wiring
# (dissolve.py): plate/live layer -> mix.inputs[1], clean/'Under the prints' -> mix.inputs[2], Fac keyed unlinked.
# Test walks the graph through IMAGE sockets only: does the kept layer's image reach Composite?
class _Sock:
    def __init__(self, node, name, type_='RGBA'): self.node = node; self.name = name; self.type = type_; self.links = []
class _Node:
    def __init__(self, name, type_, layer=None):
        self.name = name; self.type = type_; self.layer = layer
        if type_ == 'COMPOSITE':
            ins = {'Image': _Sock(self, 'Image')}
        elif type_ in ('MIX_RGB', 'ALPHAOVER'):
            ins = {0: _Sock(self, 'Fac', 'VALUE'), 1: _Sock(self, 'Image'), 2: _Sock(self, 'Image_001')}
        elif type_ == 'MIX':
            ins = {0: _Sock(self, 'Factor', 'VALUE'), 1: _Sock(self, 'A'), 2: _Sock(self, 'B')}
        else:
            ins = {}
        self.inputs = type('I', (dict,), {'__iter__': lambda d: iter(d.values())})(ins)
        self.outputs = {'Image': _Sock(self, 'Image'), 'Value': _Sock(self, 'Value', 'VALUE')}
class _Links(list):
    def new(self, a, b):
        l = types.SimpleNamespace(from_node=a.node, to_node=b.node, from_socket=a, to_socket=b)
        b.links.append(l); self.append(l); return l
class _Nodes(list):
    def __init__(self, items, links): super().__init__(items); self._l = links
    def remove(self, n):
        list.remove(self, n)
        for l in [l for l in self._l if l.from_node is n or l.to_node is n]:
            self._l.remove(l)
            if l in l.to_socket.links: l.to_socket.links.remove(l)
def _reaches(node, target, seen=()):
    """Image path only: Fac/Factor sockets never carry the picture (REV-U2-STRIP)."""
    if node is target: return True
    return any(_reaches(l.from_node, target, seen + (node.name,)) for i in node.inputs for l in i.links
               if i.name not in ('Fac', 'Factor') and l.from_socket.name == 'Image'
               and l.from_node.name not in seen)
def _comp_scene(layout):
    lk = _Links(); rl_keep = _Node('RL keep', 'R_LAYERS', 'View Layer'); rl_dead = _Node('RL under', 'R_LAYERS', 'Under the prints')
    mix_dead = _Node('Dissolve mix', 'MIX_RGB'); comp = _Node('Composite', 'COMPOSITE'); nodes = [rl_keep, rl_dead, mix_dead, comp]
    if layout.startswith('fac'):   # Fac animated by a Value node instead of keyed: kept image must still win
        val = _Node('Fac value', 'VALUE'); nodes.append(val); lk.new(val.outputs['Value'], mix_dead.inputs[0])
    lk.new(rl_keep.outputs['Image'], mix_dead.inputs[1]); lk.new(rl_dead.outputs['Image'], mix_dead.inputs[2])
    if layout.endswith('grade'):
        grade = _Node('Grade mix', 'MIX_RGB'); nodes.insert(3, grade)
        lk.new(mix_dead.outputs['Image'], grade.inputs[1]); lk.new(grade.outputs['Image'], comp.inputs['Image'])
    else:  # FIX1's real layout: dissolve mix straight into Composite
        lk.new(mix_dead.outputs['Image'], comp.inputs['Image'])
    vls = VLs([types.SimpleNamespace(name='View Layer'), types.SimpleNamespace(name='Under the prints')])
    return types.SimpleNamespace(view_layers=vls, objects=[], use_nodes=True,
                                 node_tree=types.SimpleNamespace(nodes=_Nodes(nodes, lk), links=lk)), rl_keep, comp
for layout, want in (('direct', ['Composite', 'RL keep']), ('grade', ['Composite', 'Grade mix', 'RL keep']),
                     ('fac', ['Composite', 'Fac value', 'RL keep']),
                     ('fac-grade', ['Composite', 'Fac value', 'Grade mix', 'RL keep'])):
    sc2, rl_keep, comp = _comp_scene(layout)
    rep2 = F.strip_old_dissolve(sc2)
    names2 = sorted(n.name for n in sc2.node_tree.nodes)
    t('strip_old_dissolve (%s layout): removes only the dissolve mix + dead layer, kept IMAGE reaches Composite' % layout,
      names2 == want and rep2['compositor_nodes'] == 2 and _reaches(comp, rl_keep), (names2, rep2, _reaches(comp, rl_keep)))
    if layout == 'grade':
        g = next(n for n in sc2.node_tree.nodes if n.name == 'Grade mix')
        t('grade mix Image input (1) now fed directly by the kept Render Layers, Fac untouched',
          [l.from_node.name for l in g.inputs[1].links] == ['RL keep'] and g.inputs[0].links == [])
    if layout == 'fac':
        t('Fac Value node is NOT wired into Composite',
          [l.from_node.name for l in comp.inputs['Image'].links] == ['RL keep'])
# No surviving image source: both image inputs from removed layers, mix feeds a grade mix -> raise, drop nothing.
sc3, rl_keep3, comp3 = _comp_scene('grade')
grade3 = next(n for n in sc3.node_tree.nodes if n.name == 'Grade mix')
mix3 = next(n for n in sc3.node_tree.nodes if n.name == 'Dissolve mix')
lk3 = sc3.node_tree.links
for l in [l for l in lk3 if l.to_node is mix3 and l.to_socket.name == 'Image']:
    lk3.remove(l); l.to_socket.links.remove(l)
rl_dead3 = next(n for n in sc3.node_tree.nodes if n.name == 'RL under')
lk3.new(rl_dead3.outputs['Image'], mix3.inputs[1])   # now both image inputs are the removed layer
try:
    F.strip_old_dissolve(sc3); raised3 = ''
except ValueError as e:
    raised3 = str(e)
t('strip_old_dissolve: no surviving image source raises instead of silently dropping the grade link',
  'no image source survives' in raised3 and grade3 in sc3.node_tree.nodes and mix3 in sc3.node_tree.nodes, raised3)

# ------------------------------------------------------------------ 5. link: kit-built fake scene -> GEN dump -> check_fades
spec_ = importlib.util.spec_from_file_location('check_fades', os.path.join(K, '..', 'unit2-build', 'check_fades.py'))
CF = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(CF)
N = 600
FIX1 = dict(frames=[1, N], objects={
    'Card A': dict(dissolves=[419, 455, 0], parent=None), 'Card A | text': dict(dissolves=[419, 455, 0], parent='Card A'),
    'Card A | rule': dict(dissolves=[419, 455, 0], parent='Card A'),
    'Arrow B': dict(dissolves=[100, 115, 1, 300, 320, 0], parent=None), 'Desk': dict(parent=None)})
CF.add_measured(FIX1, 1.0 / 3.0)      # measured FIX1 opacity (independent evaluator), what export_fades_input writes
SPEC = dict(schema=F.SCHEMA, property=F.PROP, groups=[
    dict(id='F-0419-cardA', control='Card A', members='children_recursive', kind='exit', first=419, last=455,
         curve='smoothstep', asset_type='card layer', reason='whole card layer clears at once'),
    dict(id='F-0100-arrowB', control='Arrow B', members=['Arrow B'], kind='enter', first=100, last=115,
         curve='smoothstep', asset_type='arrow', reason='arrow appears with its word'),
    dict(id='F-0300-arrowB', control='Arrow B', members=['Arrow B'], kind='exit', first=300, last=320,
         curve='smoothstep', asset_type='arrow', reason='arrow leaves with its card')])


def build(old=False):
    global SCENE
    ink = Mat('M ink'); F.ensure_fade_material(ink)
    ca = Obj('Card A', materials=['M ink']); objs = [ca, Obj('Card A | text', parent=ca, materials=['M ink']),
                                                     Obj('Card A | rule', parent=ca, materials=['M ink']),
                                                     Obj('Arrow B', materials=['M ink']), Obj('Desk', materials=['M ink'])]
    SCENE = types.SimpleNamespace(objects=objs)
    by = {o.name: o for o in objs}
    if old:   # the pre-U2-FADES-KIT exit_dissolve: per-object colour alpha, hidden after
        for o in objs:
            for a_, b_, k in F.events_from(FIX1['objects'][o.name].get('dissolves', [])):
                o.color[3] = 1.0 if k == 'exit' else 0.0; o.keyframe_insert('color', index=3, frame=a_)
                o.color[3] = 0.0 if k == 'exit' else 1.0; o.keyframe_insert('color', index=3, frame=b_)
                AP.add_presence(o, [(a_, 0), (b_ + 1, 1)] if k == 'exit' else [(a_ - 1, 1), (a_, 0)])
    else:
        F.apply_spec(SPEC, lambda n: by[n])
    return by, {'M ink': ink}


def dump(by, mats):
    def fade_of(o, f):
        ad = o.animation_data
        if ad and ad.drivers:
            src = ad.drivers[0].driver.variables[0].targets[0].id; return fade_of(src, f)
        fc = ad.action.fcurves.find(F.PATH, 0) if ad and ad.action else None
        return fc.evaluate(f) if fc else 0.0

    def hidden_of(o):
        cur = [o] + ([o.parent] if o.parent is not None else [])   # parent carrier stands for an instancer empty here
        tr = {}
        for x in cur:
            fc = x.animation_data.action.fcurves.find('hide_render', 0) if x.animation_data and x.animation_data.action else None
            if fc:
                for k in fc.keyframe_points: tr[k.co[0]] = 1
        out = []; prev = None
        for f in range(1, N + 1):
            h = 0
            for x in cur:
                fc = x.animation_data.action.fcurves.find('hide_render', 0) if x.animation_data and x.animation_data.action else None
                if fc and fc.evaluate(f): h = 1
            if h != prev: out.append([f, h]); prev = h
        return out
    g = dict(frames=[1, N], view_layers=[dict(name='View Layer', use=True)], compositor_mix=False, objects={},
             presence_curves={}, materials={})
    for n, mt in mats.items():
        names = [x.name for x in mt.node_tree.nodes]
        g['materials'][n] = dict(reads_sz_fade=F.NODE['attr'] in names, add_zero=F.NODE['add'] in names)
    for n, o in by.items():
        fc = o.animation_data.action.fcurves.find(F.PATH, 0) if o.animation_data and o.animation_data.action else None
        drv = o.animation_data.drivers[0].driver.variables[0].targets[0].id.name if o.animation_data and o.animation_data.drivers else None
        fd = {str(f): v for f in range(1, N + 1) for v in [fade_of(o, f)] if v}
        g['objects'][n] = dict(fade=fd, hidden=hidden_of(o), hide_viewport_keyed=False,
                               sz_fade_keys=[[k.co[0], k.co[1]] for k in fc.keyframe_points] if fc else [],
                               driven_from=drv, instanced_by=None, materials=o.materials, bbox={})
        pc = o.animation_data.action.fcurves.find('hide_render', 0) if o.animation_data and o.animation_data.action else None
        if pc:
            g['presence_curves'][n] = dict(interp=[k.interpolation for k in pc.keyframe_points])
    return g


# instancer path: control is a collection-instance empty -> no drivers, presence on the empty only
emp = Obj('02.01 / slip', type='EMPTY'); emp.instance_type = 'COLLECTION'
SCENE = types.SimpleNamespace(objects=[emp])
r = F.apply_spec(dict(schema=F.SCHEMA, groups=[dict(id='F-0419-slip', control='02.01 / slip', members='children_recursive',
    kind='exit', first=419, last=455, curve='smoothstep', asset_type='card layer', reason='whole card layer clears at once')]),
    lambda n: emp)
t('apply_spec instancer path: keys the empty only, no drivers, presence on the empty',
  r[0]['path'] == 'instancer' and r[0]['driven'] == 0 and len(curve(emp, F.PATH).keyframe_points) == 2
  and curve(emp, 'hide_render').evaluate(456) == 1, r)

by, mats = build()
fl, fg = CF.check(FIX1, dump(by, mats), SPEC)
t('kit-built scene (apply_spec) -> GEN dump PASSES check_fades C1-C6', all(not v for v in fl.values()),
  {k: v[:2] for k, v in fl.items() if v})
rep = F.apply_spec  # noqa
by2, mats2 = build(old=True)
fl2, _ = CF.check(FIX1, dump(by2, mats2), SPEC)
t('known-bad: same scene with the OLD per-object colour-alpha exit_dissolve FAILS check_fades',
  any(fl2.values()), sorted(k for k, v in fl2.items() if v))
# measured auto-clamped-like FIX1: kit built with the FITTED handle passes; built as smoothstep fails C2
FIX1_AC = CF.add_measured(copy.deepcopy(FIX1), 0.3904)
SPEC_SMOOTH = SPEC
SPEC = copy.deepcopy(SPEC_SMOOTH)
for g in SPEC['groups']:
    mem = ['Card A', 'Card A | text', 'Card A | rule'] if g['members'] == 'children_recursive' else g['members']
    g.update(F.fit_group(FIX1_AC['objects'], mem, (g['first'], g['last'], g['kind'])))
by3, mats3 = build()
fl3, _ = CF.check(FIX1_AC, dump(by3, mats3), SPEC)
t('measured h 0.39: kit built from the fitted spec PASSES C1-C6', all(not v for v in fl3.values()),
  ({k: v[:1] for k, v in fl3.items() if v}, [g['handle'] for g in SPEC['groups']]))
SPEC = SPEC_SMOOTH
by4, mats4 = build()
fl4, _ = CF.check(FIX1_AC, dump(by4, mats4), SPEC)
t('known-bad: measured h 0.39, kit built as smoothstep -> C2 FAIL', bool(fl4['C2']) and not fl4['C1'], fl4['C2'][:1])
# ------------------------------------------------------------------ 6. U2-FADE-DRIVER-INVALID
# sz_fade must live on the library reference; a shot-added prop on an override dies at reload resync and its
# drivers reload invalid (GEN: 29 invalid drivers, evaluated flat 0, pop-in). Enumerate the driver shapes:
# local control/member, override with reference prop, override without (control and member), linked original.
def ovr(name, ref_prop):
    o = Obj(name)
    ref = Obj(name + ' (ref)', library='lib')
    if ref_prop:
        ref[F.PROP] = 0.0
    o.override_library = types.SimpleNamespace(reference=ref, is_system_override=True)
    return o

lc = Obj('local ctl', type='EMPTY')
t('ensure_fade_property adds once, then present (asset session)',
  F.ensure_fade_property(lc) == 'added' and lc[F.PROP] == 0.0 and F.ensure_fade_property(lc) == 'present')
for bad, why in [(Obj('lnk2', library='lib'), 'linked original'), (ovr('ovr2', True), 'override')]:
    try:
        F.ensure_fade_property(bad); t('ensure_fade_property refuses %s' % why, False)
    except AssertionError:
        t('ensure_fade_property refuses %s' % why, True)
oc, om = ovr('ovr ctl', True), ovr('ovr mem', True)
F.key_fade(oc, 1453, 1468, 'enter', carriers=[om])
t('override control with reference sz_fade keys (2 keys)', len(curve(oc, F.PATH).keyframe_points) == 2)
t('override member with reference sz_fade drives 1:1', F.drive_members(oc, [om]) == ['ovr mem']
  and om.animation_data.drivers[0].driver.variables[0].targets[0].id is oc
  and om.override_library.is_system_override is False)
for make, why in [(lambda: F.key_fade(ovr('bad ctl', False), 1453, 1468, 'enter'), 'key_fade override control without reference sz_fade'),
                  (lambda: F.drive_members(oc, [ovr('bad mem', False)]), 'drive_members override member without reference sz_fade'),
                  (lambda: F.drive_members(ovr('bad ctl2', False), [Obj('loc mem')]), 'drive_members override control without reference sz_fade')]:
    try:
        make(); t('%s refused by name' % why, False)
    except AssertionError as e:
        t('%s refused by name' % why, 'library reference' in str(e) and 'ensure_fade_property' in str(e), str(e)[:90])
half = [Obj('half ok'), ovr('half bad', False)]
try:
    F.drive_members(lc, half)
except AssertionError:
    pass
t('refused group leaves no half-driven member', not (half[0].animation_data and half[0].animation_data.drivers))
# evaluated gate: good values pass; the GEN known-bad (flat 0), absent prop, missing member/frame all fail by name
EG = [dict(id='F-1453', control='Ctl', member_names=['Pin.043', 'Pin.044'], kind='enter',
           first=1453, last=1468, curve='bezier_flat', handle=1.0 / 3.0)]
EF = F.sample_frames(EG, 1, 2748)
t('sample_frames: holds + ends + mid', EF == [1452, 1453, 1460, 1468, 1469], EF)
good_vals = {n: {f: F.fade_value([(1453, 1468, 'enter', 1.0 / 3.0)], f) for f in EF}
             for n in ('Ctl', 'Pin.043', 'Pin.044')}
t('eval_problems: spec-curve values pass', F.eval_problems(EG, good_vals, 1, 2748) == [])
flat = copy.deepcopy(good_vals)
for n in flat:
    flat[n] = {f: 0.0 for f in EF}
t('eval_problems known-bad: evaluated flat 0 (GEN defect) fails naming member+frame',
  any('Pin.043' in p and '1453' in p for p in F.eval_problems(EG, flat, 1, 2748)))
absent = copy.deepcopy(good_vals); absent['Pin.044'][1460] = None
t('eval_problems known-bad: absent sz_fade fails, never read as 0',
  any('absent' in p for p in F.eval_problems(EG, absent, 1, 2748)))
miss = copy.deepcopy(good_vals); del miss['Pin.043']; del miss['Ctl'][1469]
mp = F.eval_problems(EG, miss, 1, 2748)
t('eval_problems known-bad: missing member and missing frame fail by name',
  any('Pin.043' in p and 'missing' in p for p in mp) and any('1469' in p for p in mp), mp)
t('eval_problems known-bad: empty groups / unresolved members fail (empty evidence)',
  bool(F.eval_problems([], {}, 1, 2748))
  and bool(F.eval_problems([dict(EG[0], member_names=[])], good_vals, 1, 2748)))
# ------------------------------------------------------------------ 7. U2-FADE-DRIVER-INVALID-2 gate holes
# Enumeration: control/member x local / override(reference ok|None|missing|wrong-type) / linked, at both
# entry points (key_fade, drive_members); ensure_fade_property repair shapes; eval_problems value shapes;
# group_path x path driver/instancer/auto. Every known-bad refused/problem by name, nothing created on a
# refused group; valid shapes (int/float reference prop) still pass.
import math
NAN, INF = float('nan'), float('inf')
BAD_PROPS = [('string', 'x'), ('bool', True), ('array', [0.0]), ('nan', NAN), ('inf', INF), ('-inf', -INF)]


def ovr_ref(name, ref):
    """Override whose reference is `ref` (an Obj, or None)."""
    o = Obj(name)
    o.override_library = types.SimpleNamespace(reference=ref, is_system_override=True)
    return o


def refused(fn):
    try:
        fn()
    except AssertionError as e:
        return str(e)
    return ''


# ensure_fade_property: present wrong-type/non-finite repaired to 0.0 with a named return, never 'present'
for why, bad in BAD_PROPS + [('dict', {'a': 1})]:
    o = Obj('repair ' + why); o[F.PROP] = bad
    r = F.ensure_fade_property(o)
    t('ensure_fade_property repairs %s prop (named return, reset 0.0, then present)' % why,
      r.startswith('repaired:') and o[F.PROP] == 0.0 and F.ensure_fade_property(o) == 'present', r)
for why, okv in [('int 0', 0), ('float 0.5', 0.5)]:
    o = Obj('present ' + why); o[F.PROP] = okv
    t('ensure_fade_property present %s untouched' % why,
      F.ensure_fade_property(o) == 'present' and o[F.PROP] == okv)

# reference shapes at both entry points, control and member
for why, refval in [('missing', None)] + BAD_PROPS:
    def mk(name, refval=refval):
        ref = Obj(name + ' (ref)', library='lib')
        if refval is not None:
            ref[F.PROP] = refval
        return ovr_ref(name, ref)
    ctl = mk('ref-%s ctl' % why)
    e = refused(lambda: F.key_fade(ctl, 1453, 1468, 'enter'))
    t('key_fade override control, reference sz_fade %s: refused by name, nothing created' % why,
      'library reference' in e and ctl.get(F.PROP) is None and ctl.get(F.EVENTS) is None, e[:80])
    good_ctl = ovr('ref-%s good ctl' % why, True); mem = mk('ref-%s mem' % why)
    e = refused(lambda: F.drive_members(good_ctl, [mem]))
    t('drive_members override member, reference sz_fade %s: refused by name, no driver/prop' % why,
      'library reference' in e and mem.get(F.PROP) is None
      and not (mem.animation_data and mem.animation_data.drivers), e[:80])
    loc_mem = Obj('ref-%s loc mem' % why)
    e = refused(lambda: F.drive_members(mk('ref-%s drv ctl' % why), [loc_mem]))
    t('drive_members override control, reference sz_fade %s: refused by name, member untouched' % why,
      'library reference' in e and loc_mem.get(F.PROP) is None
      and not (loc_mem.animation_data and loc_mem.animation_data.drivers), e[:80])

# override with reference None: the exact resync-dropped shape
for make, why in [(lambda o: F.key_fade(o, 1453, 1468, 'enter'), 'key_fade control'),
                  (lambda o: F.drive_members(ovr('rn good ctl', True), [o]), 'drive_members member'),
                  (lambda o: F.drive_members(o, [Obj('rn loc mem')]), 'drive_members control')]:
    o = ovr_ref('ref-none ' + why, None)
    e = refused(lambda: make(o))
    t('%s override reference None refused by name, no shot-added prop' % why,
      'no reference' in e and o.get(F.PROP) is None, e[:80])

# linked-original control (members were already asserted; control was not)
lnk_ctl = Obj('linked ctl', library='lib', type='EMPTY')
e = refused(lambda: F.key_fade(lnk_ctl, 1453, 1468, 'enter'))
t('key_fade linked-original control refused by name, nothing created',
  'linked original' in e and lnk_ctl.get(F.PROP) is None and lnk_ctl.get(F.EVENTS) is None, e[:80])
loc_mem2 = Obj('linked-ctl loc mem')
e = refused(lambda: F.drive_members(Obj('linked drv ctl', library='lib'), [loc_mem2]))
t('drive_members linked-original control refused by name, member untouched',
  'linked original' in e and loc_mem2.get(F.PROP) is None
  and not (loc_mem2.animation_data and loc_mem2.animation_data.drivers), e[:80])

# present wrong-type prop on the object itself (local, and override with a good reference)
for why, bad in BAD_PROPS:
    o = Obj('local bad ' + why, type='EMPTY'); o[F.PROP] = bad
    e = refused(lambda: F.key_fade(o, 1453, 1468, 'enter'))
    t('key_fade local control sz_fade %s refused by name' % why,
      'not a finite numeric scalar' in e and o.get(F.EVENTS) is None, e[:80])
    m = Obj('local bad mem ' + why); m[F.PROP] = bad
    e = refused(lambda: F.drive_members(Obj('local bad drv ctl ' + why), [m]))
    t('drive_members local member sz_fade %s refused by name, no driver' % why,
      'not a finite numeric scalar' in e and not (m.animation_data and m.animation_data.drivers), e[:80])
own_bad = ovr('own bad mem', True); own_bad[F.PROP] = 'x'
e = refused(lambda: F.drive_members(ovr('own bad ctl', True), [own_bad]))
t('drive_members override member own sz_fade string (reference ok) refused by name',
  'not a finite numeric scalar' in e and not (own_bad.animation_data and own_bad.animation_data.drivers), e[:80])

# valid reference shapes still pass: int and float reference prop, local int prop
for why, refval in [('int 0', 0), ('float 0.0', 0.0), ('float 0.25', 0.25)]:
    ref = Obj('ok ref ' + why, library='lib'); ref[F.PROP] = refval
    o = ovr_ref('ok ctl ' + why, ref)
    F.key_fade(o, 1453, 1468, 'enter', carriers=[o])
    t('key_fade override control, reference sz_fade %s: keys' % why,
      len(curve(o, F.PATH).keyframe_points) == 2)

# eval_problems value shapes: non-finite/bool/non-numeric named, never pass, never crash; int passes
for why, bad in BAD_PROPS + [('dict', {'v': 1})]:
    vals = copy.deepcopy(good_vals); vals['Pin.043'][1468] = bad
    probs = F.eval_problems(EG, vals, 1, 2748)
    t('eval_problems known-bad: evaluated %s fails naming member+frame' % why,
      any('Pin.043' in q and '1468' in q and 'not a finite number' in q for q in probs), probs[:1])
vals = copy.deepcopy(good_vals); vals['Pin.043'][1452] = 1; vals['Ctl'][1468] = 0
t('eval_problems: evaluated int 1/0 passes (finite scalar)', F.eval_problems(EG, vals, 1, 2748) == [])
t('eval_problems known-bad: non-finite tol refused by name',
  bool(F.eval_problems(EG, good_vals, 1, 2748, tol=NAN)) and bool(F.eval_problems(EG, good_vals, 1, 2748, tol=-1)))

# group_path + path-aware eval: instancer checks control only, driver requires members, auto/bogus named
t('group_path enumeration: auto x COLLECTION/NONE/None, explicit wins',
  F.group_path({}, 'COLLECTION') == 'instancer' and F.group_path({}, 'NONE') == 'driver'
  and F.group_path({}, None) == 'driver' and F.group_path({'path': 'auto'}, 'COLLECTION') == 'instancer'
  and F.group_path({'path': 'driver'}, 'COLLECTION') == 'driver'
  and F.group_path({'path': 'instancer'}, 'NONE') == 'instancer')
IG = [dict(EG[0], path='instancer', member_names=[])]
ctl_vals = {'Ctl': good_vals['Ctl']}
t('eval_problems instancer: empty member_names + control values pass (no false-fail)',
  F.eval_problems(IG, ctl_vals, 1, 2748) == [])
IG2 = [dict(EG[0], path='instancer', member_names=['Pin.043', 'Pin.044'])]
t('eval_problems instancer: undriven members need no evaluated evidence',
  F.eval_problems(IG2, ctl_vals, 1, 2748) == [])
flat_ctl = {'Ctl': {f: 0.0 for f in EF}}
t('eval_problems instancer known-bad: control flat 0 still fails',
  any('Ctl' in q and '1453' in q for q in F.eval_problems(IG, flat_ctl, 1, 2748)))
t('eval_problems driver known-bad: empty member_names still fails (empty evidence)',
  bool(F.eval_problems([dict(EG[0], path='driver', member_names=[])], good_vals, 1, 2748)))
for why, path in [('auto unresolved', 'auto'), ('bogus', 'sideways')]:
    probs = F.eval_problems([dict(EG[0], path=path)], good_vals, 1, 2748)
    t('eval_problems known-bad: path %s refused by name' % why,
      any('path' in q and repr(path) in q for q in probs), probs[:1])
print('SELFTEST fades %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
sys.exit(0 if all(res) else 1)
