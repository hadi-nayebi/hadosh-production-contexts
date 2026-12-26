"""Measure an actual reopened scene in world space, including the endpoints of every shaft."""
import pathlib,sys,json,bpy,math,hashlib
from mathutils import Vector as V, Matrix
P=pathlib.Path(__file__).resolve().parent
sys.path[:0]=[str(P),str(P/'kit')]
import hubgrid as G
sc=bpy.context.scene;N=int(sc['unit']);D=P/f'unit{N}-build';S=json.loads((D/'spec/map.json').read_text());last=S['frames']
assert sc.frame_start==1 and sc.frame_end==last and sc.render.fps==30
for link in bpy.data.libraries:
 assert link.filepath.startswith('//') and not link.is_missing,(link.name,link.filepath)
for i in list(bpy.data.images)+list(bpy.data.fonts):
 if i.filepath and i.filepath!='<builtin>':
  assert i.packed_file or (i.filepath.startswith('//') and pathlib.Path(bpy.path.abspath(i.filepath)).is_file()),(i.name,i.filepath)
assert not [o.name for o in sc.objects if o.is_missing]
# Reunite the two render layers for numerical inspection only. The saved compositor stays unchanged.
# Excluded objects keep stale transforms in the foreground dependency graph.
fg=sc.view_layers[0]
for child in fg.layer_collection.children:child.exclude=False
for item in sc.objects:
 if 'world_size' in item:
  # Hidden grids still need an evaluated world matrix for the out-of-shot check.
  a=item.animation_data.action
  for fc in list(a.fcurves):
   if fc.data_path=='hide_viewport':a.fcurves.remove(fc)
  item.hide_viewport=False
 for mod in item.modifiers:
  if mod.type=='NODES':mod.show_viewport=False
fg.update()
o=sc.objects;cam=sc.camera;local=o['Hub | local'];far=o.get('Hub | distant') or o['Hub | common']
L=V(S['origin']);D4=V(S['direction']).normalized();F=L-S['distance']*D4
grids=[g for g in sc.objects if 'world_size' in g and 'window' in g]
assert grids and any(b.name.startswith('grid') for b in bpy.data.libraries)
names=S['fleet'];shafts=[o['Shaft | '+k] for k in names]
def mat(m):return [list(r) for r in m]
def pose(f):
 return dict(frame=f,camera=mat(cam.matrix_world),lens=cam.data.lens,sensor_width=cam.data.sensor_width,local=mat(local.matrix_world),distant=mat(far.matrix_world),grids={g.name:mat(g.matrix_world) for g in grids if not g.hide_render},tips={k:list(o['Tip | '+k].matrix_world.translation) for k in names})
report=dict(unit=N,count=last,cadence=5,scene_sha256=hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest(),links=[l.filepath for l in bpy.data.libraries],poses={},tested_shafts=0)
worst={};errors=[];qprev=None;data=[]
def check(k,e,f,limit):
 if k not in worst or worst[k][0]<e:worst[k]=[e,f]
 if e>limit and len(errors)<20: errors.append([f,k,e])
if N==6:
 from audit06 import Audit
 extra=Audit(sc,S,json.loads((D/'spec/entrance.json').read_text()),grids,check,report)
for f in range(1,last+1):
 sc.frame_set(f)
 if N==6:extra.frame(f)
 if f in (1,last):report['poses'][str(f)]=pose(f)
 check('local drift',(local.matrix_world.translation-L).length,f,.00001)
 check('distant drift',(far.matrix_world.translation-F).length,f,.00001)
 check('grid drift',G.check_frame(grids,f),f,.00001)
 m=cam.matrix_world;q=m.to_quaternion();right=m.col[0].xyz.normalized()
 check('roll sine',abs(right.z),f,.001)
 if qprev:check('rotation step in degrees',math.degrees(2*math.acos(min(1,abs(qprev.dot(q))))),f,6.)
 qprev=q
 if N==5:
  t=o['Tail | fleet'].matrix_world.translation
  check('travel off common direction',(t-L).cross(D4).length,f,.00001)
  if f<=879 or 880<=f<=3220 or f==last:check('settled tail',(t-(L if f<=879 or f==last else F)).length,f,.00001)
  if S['bend'][1]<=f<=S['straighten'][0]:
   for k in names:
    arc=o['Bend | '+k];b=arc.data.splines[0].bezier_points;hd=o['Head | '+k]
    check('curve start',(arc.matrix_world@b[0].co-o['Common run'].matrix_world@V((0,0,1))).length,f,.00002)
    check('curve neck',(arc.matrix_world@b[-1].co-hd.matrix_world@V((0,0,-1))).length,f,.00031)
  if 202<=f<=543:
   for k in ('houseboat','speedboat'):
    line=o['Tag | '+k+' • leader'];edge=o['Leader seat | '+k]
    check('leader seat',(line.matrix_world@V((0,0,1))-edge.matrix_world.translation).length,f,.000025)
    check('leader origin',(line.matrix_world.translation-o['Tip | '+k].matrix_world.translation).length,f,.000025)
    tip=edge.parent.matrix_world.inverted()@line.matrix_world.translation
    check('leader outside card',max(0,abs(edge.location.x)-tip.x*(1 if k=='houseboat' else -1)),f,.0001)
  if f==880:check('handoff alignment',(m.col[2].xyz.normalized()-D4).length,f,.0001)
  if f==last:
   check('alignment',(m.col[2].xyz.normalized()-D4).length,f,.0001)
  if 1345<=f<=1650 or 2225<=f<=2971:
   for k in names:check('side angle',math.degrees((o['Tip | '+k].matrix_world.translation-F).angle(D4)),f,5.0)
 else:t=L
 for k,shaft in zip(names,shafts):
  if shaft.hide_render:continue
  check('shaft start',(shaft.matrix_world.translation-t).length,f,1e-5)
  hd=o['Head | '+k]
  check('shaft end',(shaft.matrix_world@V((0,0,1))-hd.matrix_world@V((0,0,-1))).length,f,.000025)
  check('head seat',(hd.matrix_world.translation-o['Tip | '+k].matrix_world.translation).length,f,.000025)
  report['tested_shafts']+=1
 if f%250==0:print('WORLD',f,errors[:1],flush=True)
report.update(maximum=worst,errors=errors)
(D/'transforms.json').write_text(json.dumps(report,indent=2)+'\n')
print('WORLD CHECK',worst,errors[:3],flush=True)
assert not errors,errors
