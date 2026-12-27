import bpy, sys, json, re
from mathutils import Vector
out = sys.argv[sys.argv.index('--')+1]
pat = re.compile(r'arrow|shaft|vector|head|tip|cone|spoke|tether|stroke', re.I)
rows=[]
for o in bpy.data.objects:
    if not pat.search(o.name): continue
    d=o.dimensions
    info={'name':o.name,'type':o.type,'parent':o.parent.name if o.parent else None,
          'dims':[round(x,4) for x in d],'mats':[s.material.name if s.material else None for s in o.material_slots][:2]}
    if o.type=='MESH': info['verts']=len(o.data.vertices)
    if o.type=='CURVE': info['bevel']=o.data.bevel_depth; info['ext']=o.data.extrude; info['splines']=len(o.data.splines)
    if o.type=='GPENCIL': info['gp']=True
    ad=o.animation_data
    if ad and ad.action: info['fc']=sorted({f.data_path for f in ad.action.fcurves})
    rows.append(info)
json.dump({'scene':bpy.context.scene.name,'frames':[bpy.context.scene.frame_start,bpy.context.scene.frame_end],
  'cam':bpy.context.scene.camera.name if bpy.context.scene.camera else None,'n':len(rows),'rows':rows},open(out,'w'),indent=0)
