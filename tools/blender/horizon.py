"""World backdrop: the same night city seen low across its roofs, as one wide strip (3840 x 1280).
The compiler places it as a far panel in its 3D space, so the camera's moves give it true parallax and fog.
Why: every shot needs a real place (motion-graphics-explainer, section 2); the tokens are humanity's language,
so they move above the city of the people who write it. Usage: horizon.py [spp=N] [scale=1]"""
import sys, math, random, json; sys.path.insert(0, '/home/claude/q4/blender')
from scene_u1 import *
import bpy_extras
args = dict(a.split('=') for a in sys.argv[1:] if '=' in a)
SPP = int(args.get('spp', '48')); SCL = float(args.get('scale', '1')); LAY = args.get('layers', 'base,net,ind').split(',')
OUT = '/home/claude/q4/render/horizon/'
W, Hh = int(3840*SCL), int(1280*SCL)
IND = (2300.0, -2500.0, 950.0)                 # industrial district: centre x, y, half-size (south of the river)
reset()
city(clear=(cx, cy, s*0.72+60), extent=8000, core=(cx, cy), core_r=3200, carve=[(IND[0], IND[1], IND[2])])
for o in list(bpy.data.objects):
    if o.name.startswith('doomed'): bpy.data.objects.remove(o)
# night facades on the city: a window grid at real floor scale, ~18% lit, dim warm white
cm = bpy.data.objects['city'].data.materials[0]; nt = cm.node_tree; b = nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.42, 0.41, 0.39, 1)
geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sp.inputs[0])
def M(op, a, bb=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate([a, bb]):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
cu = M('DIVIDE', M('ADD', sp.outputs['X'], sp.outputs['Y']), 5.0); cz = M('DIVIDE', sp.outputs['Z'], 3.6)
cell = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M('FLOOR', cu), cell.inputs[0]); nt.links.new(M('FLOOR', cz), cell.inputs[1])
wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.noise_dimensions = '3D'; nt.links.new(cell.outputs[0], wn.inputs['Vector'])
nz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], nz.inputs[0])
side = M('LESS_THAN', M('ABSOLUTE', nz.outputs['Z']), 0.5)
lit = M('MULTIPLY', M('MULTIPLY', M('GREATER_THAN', wn.outputs['Value'], 0.88), side), M('GREATER_THAN', sp.outputs['Z'], 4.0))
b.inputs['Emission Color'].default_value = (1.0, 0.88, 0.72, 1); nt.links.new(M('MULTIPLY', lit, 0.42), b.inputs['Emission Strength'])
from mathutils import Vector

# ---- moonlight, sky, haze ----
sun(elev=22, azim=150, energy=0.7, angle=1.0, col=(0.60, 0.70, 1.0))
sky(top=(0.004, 0.006, 0.016), horizon=(0.03, 0.036, 0.062), strength=1.0)
apply_haze(600, 7000, col=(0.02, 0.026, 0.05), amount=0.95, power=1.1)
# camera: just above the roofs at the city's edge, looking across it to the horizon (a long, low skyline)
TGT = Vector((cx, cy + 3000.0, 60.0)); CAM = Vector((cx, cy - 4200.0, 180.0))
cam = camera(CAM, TGT, lens=24, clip=60000); cam.data.sensor_fit = 'HORIZONTAL'
render(OUT + 'horizon.png', W, Hh, samples=SPP)
print('horizon done')
