"""Painted-finish tuning vignette: an ashlar wall with windows, a slate mansard slope, a leaf-clump tree, water.
python3.13 env_finish_test.py --mode before|after [--pct 50]"""
import os
import sys
import math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import env_common as E  # noqa: E402
import bpy  # noqa: E402

mode = sys.argv[sys.argv.index('--mode') + 1]
pct = int(sys.argv[sys.argv.index('--pct') + 1]) if '--pct' in sys.argv else 100
sc = E.scene('finish_' + mode, spp=16, pct=pct, paint_sky=(mode == 'after'))
D = E.D
after = mode == 'after'


def brick_base(c1, c2, mortar, scale, row_h, w=2.0, mortar_size=0.015):
    def f(nt):
        N = nt.nodes
        tc = N.new('ShaderNodeTexCoord')
        mp = N.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
        mp.inputs['Rotation'].default_value = (math.radians(90), 0.0, 0.0)   # the x-z plane into the brick's x-y
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        br = N.new('ShaderNodeTexBrick')
        br.inputs['Color1'].default_value = E.lin(c1); br.inputs['Color2'].default_value = E.lin(c2)
        br.inputs['Mortar'].default_value = E.lin(mortar)
        br.inputs['Scale'].default_value = scale
        br.inputs['Mortar Size'].default_value = mortar_size
        br.inputs['Brick Width'].default_value = w
        br.inputs['Row Height'].default_value = row_h
        br.offset = 0.5; br.squash = 1.0
        nt.links.new(mp.outputs['Vector'], br.inputs['Vector'])
        return br.outputs['Color']
    return f


def mk(base, name, **kw):
    if after:
        return E.paint_mat(name, base if isinstance(base, str) else None,
                           base_socket=None if isinstance(base, str) else base, **kw)
    kk = {k: v for k, v in kw.items() if k in ('key', 'haze_scale')}
    return E.flat_mat(name, base, **kk)


wall = mk(brick_base('#C9B4B4', '#BBA6AE', '#A89098', 1.0, 0.5, w=1.1), 'wall')
roof = mk(brick_base('#5E5878', '#56506E', '#4A4560', 1.0, 0.33, w=0.45, mortar_size=0.03), 'roof')
leaf = mk('#6F7A58', 'leaf', Curved=1.0, Shadow_Tint=(0.55, 0.5, 0.78, 1.0), Lit_Tint=(1.15, 1.02, 0.78, 1.0), Break=0.24,
          Stroke_Px=18.0)
trunk = mk('#4A3E48', 'trunk', Curved=1.0)
water = mk('#6E6894', 'water', up=(0.0, 1.0, 0.0), Light_Mul=0.0, Light_Add=0.55, Value_Jitter=0.09)
glass_col = '#FFC879'
win = bpy.data.materials.new('win'); win.use_nodes = True
em = win.node_tree.nodes['Principled BSDF'] if 'Principled BSDF' in win.node_tree.nodes else None
win.node_tree.nodes.clear()
e = win.node_tree.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = E.lin(glass_col); e.inputs['Strength'].default_value = 1.4
o = win.node_tree.nodes.new('ShaderNodeOutputMaterial'); win.node_tree.links.new(e.outputs[0], o.inputs['Surface'])

# wall: 14 m wide (x -7..7), face at y = 0 facing -y, 0..13 m
V = [(-7, 0, 0), (7, 0, 0), (7, 0, 13), (-7, 0, 13)]
D.mesh('wall', np.array(V), [[0, 1, 2, 3]], mat=wall)
# mansard slope: from the eave (y 0, z 13) back and up at 70 deg to z 17
dy = 4.0 / math.tan(math.radians(70))
V = [(-7.3, -0.3, 13), (7.3, -0.3, 13), (7.3, dy, 17), (-7.3, dy, 17)]
D.mesh('roof', np.array(V), [[0, 1, 2, 3]], mat=roof)
# windows: 4 bays x 3 floors, 1.2 x 1.9 m, set 2 cm proud as lit glass in every third by the fixed rule (bay+floor)%3
wins = []
for f_ in range(3):
    for b_ in range(4):
        x = -5.25 + b_ * 3.5
        z = 2.0 + f_ * 3.6
        lit = (b_ + f_) % 3 == 0
        V = [(x - 0.6, -0.02, z), (x + 0.6, -0.02, z), (x + 0.6, -0.02, z + 1.9), (x - 0.6, -0.02, z + 1.9)]
        D.mesh('win%d%d' % (f_, b_), np.array(V), [[0, 1, 2, 3]], mat=win if lit else trunk)
# tree: trunk + 46 clumps on a golden-angle shell (radius 3.2 m, centre (-4.5, -9, 7)), clump radius 0.9-1.4 by hash
bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=6.0, location=(-4.5, -9.0, 3.0))
bpy.context.object.data.materials.append(trunk)
GA = math.pi * (3 - math.sqrt(5))
for i in range(46):
    t = (i + 0.5) / 46
    zz = 1 - 1.6 * t
    rr = math.sqrt(max(0.0, 1 - zz * zz))
    a = i * GA
    c = (-4.5 + 3.2 * rr * math.cos(a), -9.0 + 2.6 * rr * math.sin(a), 7.0 + 2.4 * zz)
    r = 0.9 + 0.5 * E.EP.h(i, 3.1)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=c)
    ob = bpy.context.object
    ob.data.materials.append(leaf)
    bpy.ops.object.shade_smooth()
# water: y -40..-1, z 0 (the wall stands on a quay at z 0.0 -> lift the wall by 1.5 m is not needed for the test)
V = [(-60, -60, -0.5), (60, -60, -0.5), (60, -1, -0.5), (-60, -1, -0.5)]
D.mesh('water', np.array(V), [[0, 1, 2, 3]], mat=water)
S = E.S
S.look_cam((0.0, -34.0, 1.5), (-1.0, 0.0, 8.0), 28)
if after:
    E.finish(sc, size=5.0)
out = os.path.join(E.RENDERS, 'finish_%s.png' % mode)
E.render(out, label='finish_' + mode)
