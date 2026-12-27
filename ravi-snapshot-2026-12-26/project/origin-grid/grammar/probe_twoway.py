import bpy, json, sys
from mathutils import Vector
sc=bpy.context.scene; out={}
def ctr(o): return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector())/8
shafts=[o for o in sc.objects if o.name.startswith('Shaft |')]
arcs=[o for o in sc.objects if o.name.startswith('Arc |')]
print('SHAFTNAMES',[o.name for o in shafts][:13]); print('ARC0',arcs[0].name if arcs else None, len(arcs))
s0=shafts[0]; ad=s0.animation_data
print('SHAFT FC',[(fc.data_path,fc.array_index) for fc in ad.action.fcurves] if ad and ad.action else None)
print('SHAFT MAT',[(m.name) for m in s0.data.materials] if s0.data else None, s0.type)
a0=arcs[0]; ad=a0.animation_data
print('ARC FC',[(fc.data_path,fc.array_index) for fc in ad.action.fcurves][:12] if ad and ad.action else None, a0.type)
others=sorted({o.name.split(' |')[0] for o in sc.objects if o.animation_data and o.animation_data.action})
print('PREFIXES',others[:80])
for f in (1500,1600,1650,1680,1700,1720,1740,1760,1780,1800,1840,1900,2000,2100,2200,3000,3060,3120,3180,3240,3330):
    sc.frame_set(f)
    vs=[o for o in shafts if not o.hide_render and max(o.scale)>1e-4]
    va=[o for o in arcs if not o.hide_render and max(o.scale)>1e-4]
    out[f]=dict(shafts=len(vs), arcs=len(va), s0=[round(x,3) for x in s0.matrix_world.translation], s0scale=[round(x,3) for x in s0.scale], cam=[round(x,3) for x in sc.camera.matrix_world.translation])
    print('F',f,out[f])
