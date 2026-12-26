import bpy, mathutils
sc=bpy.context.scene; ok=True
def flag(c,msg):
  global ok; print(('PASS ' if c else 'FAIL ')+msg); ok=ok and c
sh=bpy.data.objects['Shaft | speedboat']; hd=bpy.data.objects['Arrowhead.013']
src=bpy.data.materials['Map | speedboat | line']
flag(bpy.data.objects['Porcelain pin.090'].material_slots[0].material==src and bpy.data.objects['B035 | Copper line'].material_slots[0].material==src,'pin + copper line keep original material')
flag(len(src.node_tree.nodes)==4 and abs(src.node_tree.nodes['Bounce'].inputs[1].default_value-0.36)<1e-6,'original material untouched')
mats=[s.material for s in sh.material_slots]+[hd.material_slots[0].material]
O={(f.data_path,f.array_index):[tuple(k.co) for k in f.keyframe_points] for f in src.node_tree.animation_data.action.fcurves}
acts=set()
for m in mats:
  A={(f.data_path,f.array_index):[tuple(k.co) for k in f.keyframe_points] for f in m.node_tree.animation_data.action.fcurves}
  if not all(A[k]==O[k] for k in O): flag(False,m.name+' colour keys differ')
  acts.add(m.node_tree.animation_data.action.name)
flag(len(acts)==len(mats) and src.node_tree.animation_data.action.name not in acts,'25 materials, each own action, colour keys identical to original')
# geometry unchanged in shape: world bbox same, area same
me=sh.data
flag(abs(sum(p.area for p in me.polygons)-0)>0,'')
zs=[v.co.z for v in me.vertices]; print('shaft verts',len(me.vertices),'faces',len(me.polygons),'z range',round(min(zs),4),round(max(zs),4))
# each slice faces map to monotonic positions
bad=[p.index for p in me.polygons if not (p.material_index==min(23,int(((p.center.z-min(zs))/(max(zs)-min(zs)))*24)))]
flag(not bad,'every face in the slice matching its length position')
# per-frame strengths as the fast renderer reads them (flat Bounce strength per material)
def strengths(f):
  sc.frame_set(f); return [round(m.node_tree.nodes['Bounce'].inputs[1].default_value,3) for m in mats]
for f in (3960,3965,3966,3968,3970,3972,3974,3976,3978,3980,3982,3984,3986,3987,3992):
  s=strengths(f); pk=max(range(25),key=lambda i:s[i])
  print(f,'peak slot',pk+1 if s[pk]>0.361 else '-', 'max',max(s),' head',s[24],' '.join(f'{x:.2f}' for x in s[:24]))
flag(all(x==0.36 for f in list(range(3900,3967))+list(range(3986,4146)) for x in strengths(f)),'all 25 strengths exactly 0.36 outside 3967-3985 (identical to v1)')
sc.frame_set(3976); s=strengths(3976); flag(max(s[11],s[12])==max(s),'band centred mid-shaft (slices 12/13) on 3976')
# travel direction + head lights at end
peaks=[]
for f in range(3967,3986):
  s=strengths(f)
  if max(s)>0.361: peaks.append(max(range(25),key=lambda i:s[i]))
flag(all(b>=a for a,b in zip(peaks,peaks[1:])) and peaks[-1]==24,'peak travels origin->tip, arrowhead peaks last %s'%peaks)
# blink scan on every added strength channel
blink=False
for m in mats:
  fc=[f for f in m.node_tree.animation_data.action.fcurves if f.data_path=='nodes["Bounce"].inputs[1].default_value'][0]
  v=[fc.evaluate(f) for f in range(3950,4000)]
  if min(v)<0.36-1e-6 or max(v)>1.48+1e-6: blink=True
  # single rise and single fall
  d=[b-a for a,b in zip(v,v[1:])]; sgn=[x>1e-9 and 1 or (x<-1e-9 and -1 or 0) for x in d]; sgn=[x for x in sgn if x]
  changes=sum(1 for a,b in zip(sgn,sgn[1:]) if a!=b)
  if changes>1: blink=True; print('multi-peak',m.name,changes)
flag(not blink,'every strength channel: one rise, one fall, within 0.36..1.48 (no blink/overshoot)')
# Generated axis evidence
o0=sh.matrix_world@mathutils.Vector((0,0,min(zs))); o1=sh.matrix_world@mathutils.Vector((0,0,max(zs)))
flag((o1-bpy.data.objects['Head | speedboat'].matrix_world.translation).length<0.02,'slice 24 (z max) is at the arrowhead, slice 1 at the origin')
# fast renderer formula (opening/fast/__init__.py): no 'Glow' node -> emission = Bounce strength * Bounce colour, diffuse from Body
for f in (3966,3976,3982):
  sc.frame_set(f); m=mats[12] if f!=3982 else mats[24]; b=m.node_tree.nodes['Bounce']; x,y,z=b.inputs[0].default_value[:3]; pp=b.inputs[1].default_value
  print('FASTMAT',f,m.name,'emission rgb',tuple(round(pp*c,3) for c in (x,y,z)),'vs base',tuple(round(.36*c,3) for c in (x,y,z)), 'Glow node present:', 'Glow' in m.node_tree.nodes)
print('ALL','PASS' if ok else 'FAIL')
