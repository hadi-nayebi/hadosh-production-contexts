import bpy, json, sys
SRC_SAVE=sys.argv[sys.argv.index('--')+1]; DUMP=sys.argv[sys.argv.index('--')+2]
def allfc():
  d={}
  for coll in (bpy.data.objects,bpy.data.materials,bpy.data.meshes,bpy.data.curves,bpy.data.node_groups,bpy.data.cameras,bpy.data.lights,bpy.data.worlds):
    for idb in coll:
      for owner,tag in ((idb,''),(getattr(idb,'node_tree',None),'nt')):
        ad=getattr(owner,'animation_data',None) if owner else None
        if ad and ad.action:
          for fc in ad.action.fcurves:
            d[f"{idb.name}|{tag}|{fc.data_path}|{fc.array_index}"]=[(k.co[0],k.co[1]) for k in fc.keyframe_points]
  return d
before=allfc()
F0,F1=3966,3986
L_SHAFT=0.723; L_HEAD=0.077
# true geometric ratio 0.1065 would leave the head tip at 1.1065, inside the band (|1.1065-1.22|<0.143) after the sweep ends -> head stuck lit.
# compress head to 1.00..1.07 so at c=1.22 every head point is >0.143 away (strength back to exactly 0.36).
k=0.07
src=bpy.data.materials['Map | speedboat | line']
def make(objname,newname,headoffset):
  o=bpy.data.objects[objname]
  m=src.copy(); m.name=newname
  nt=m.node_tree
  if nt.animation_data and nt.animation_data.action:
    nt.animation_data.action=nt.animation_data.action.copy()
    nt.animation_data.action.name=newname+' | colour+glint'
  n=nt.nodes; l=nt.links.new
  coord=n.new('ShaderNodeTexCoord'); coord.location=(-1540,-250)
  sep=n.new('ShaderNodeSeparateXYZ'); sep.location=(-1350,-250); l(coord.outputs['Generated'],sep.inputs[0])
  axis=sep.outputs[2]   # Generated.Z = along the shaft (verified: X runs across the 0.018 thickness)
  if headoffset:
    ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.name='Head offset'; ma.location=(-1250,-400)
    l(axis,ma.inputs[0]); ma.inputs[1].default_value=k; ma.inputs[2].default_value=1.0; axis=ma.outputs[0]
  delta=n.new('ShaderNodeMath'); delta.operation='SUBTRACT'; delta.name='Glint c'; delta.location=(-1140,-250); l(axis,delta.inputs[0])
  diff=n.new('ShaderNodeMath'); diff.operation='ABSOLUTE'; diff.location=(-950,-250); l(delta.outputs[0],diff.inputs[0])
  mr=n.new('ShaderNodeMapRange'); mr.location=(-730,-250); mr.clamp=True
  l(diff.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=0.0; mr.inputs[2].default_value=.143; mr.inputs[3].default_value=1.48; mr.inputs[4].default_value=.36
  l(mr.outputs[0],n['Bounce'].inputs[1])
  s=delta.inputs[1]
  for f,v in ((F0,-.22),(F1,1.22)):
    s.default_value=v; s.keyframe_insert('default_value',frame=f)
  for fc in nt.animation_data.action.fcurves:
    if 'Glint c' in fc.data_path:
      for kp in fc.keyframe_points: kp.interpolation='BEZIER'
  if o.data.users>1:
    o.material_slots[0].link='OBJECT'
  o.material_slots[0].material=m
  return m,o.data.users
r1=make('Shaft | speedboat','Map | speedboat | line | glint shaft',False)
r2=make('Arrowhead.013','Map | speedboat | line | glint head',True)
after=allfc()
changed=[kk for kk in before if before[kk]!=after.get(kk)]
added=[kk for kk in after if kk not in before]
json.dump({'changed_existing':changed,'added':{kk:after[kk] for kk in added},'mesh_users':[r1[1],r2[1]]},open(DUMP,'w'),indent=1)
print('CHANGED',changed); print('ADDED',added)
bpy.ops.wm.save_as_mainfile(filepath=SRC_SAVE,relative_remap=True,copy=True)
print('SAVED',SRC_SAVE)
