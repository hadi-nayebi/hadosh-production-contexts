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
 f=sc.frame_current
 if k not in worst or worst[k][0]<e:worst[k]=[e,f]
 if e>limit and len(errors)<20: errors.append([f,k,e])
if N==6:
 from audit06 import Audit
 extra=Audit(sc,S,json.loads((D/'spec/entrance.json').read_text()),grids,check,report)
if N==5:
 A=S['opening'];opening_off=[i for i in sc.objects if i.name.startswith(('Tag | ','Lift | ','Foot | ','Projection | ','Identity | ','Label leader | ','Axis pill','Axis word')) and i.type in {'MESH','CURVE','FONT'}]
 shutter=o['Memory 02 • speed']
 ref=None;prev_sep=0.;speed=[[],[]]
for frame in range(1,last+1):
 f=frame
 sc.frame_set(frame)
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
  edit=S['timing_edit']
  original_end=edit['rig_frames']
  assert sc['shorter_pause_frames']==edit['remove']==80 and original_end-last==80
  # The editable source uses its legacy frame indices. The saved timeline and
  # all measured frame numbers refer to the shorter, final picture.
  if frame>=edit['motion_out'][1]:f=frame+edit['remove']
  t=o['Tail | fleet'].matrix_world.translation
  check('travel off common direction',(t-L).cross(D4).length,f,.00001)
  a0,a1,b0,b1=S['handoff']
  if f<=a0 or a1<=f<=b0 or f>=b1:check('settled tail',(t-(L if f<=a0 or f>=b1 else F)).length,f,.00001)
  if a0<=f<=a1 or b0<=f<=b1:
   check('mean sightline on local transfer',(m.col[2].xyz.normalized()-D4).length,f,.00001)
  def angle(h):
   p=m.translation-h
   return math.degrees(math.atan2(p.z,p.xy.length))
  def screen(p):
   v=m.inverted()@p
   return V((640-1280*cam.data.lens*v.x/(cam.data.sensor_width*v.z),360+1280*cam.data.lens*v.y/(cam.data.sensor_width*v.z)))
  def vis(name):return not o[name].hide_render
  if 1726<=f<=2034:
   for k in names:
    check('bend grid and curve timing',int(vis('Origin grid | bend')!=vis('Bend | '+k)),f,0)
    check('one shaft per tip',int(vis('Shaft | '+k)==vis('Bend | '+k)),f,0)
    if vis('Bend | '+k):
     arc=o['Bend | '+k];points=arc.data.splines[0].bezier_points
     check('bent shaft at true origin',(arc.matrix_world@points[0].co-F).length,f,.00002)
  if 1351<=f<=1605 or 2150<=f<=2972:
   check('low angle error',abs(angle(F)-18.),f,1.0)
   check('distant grid during comparison',int(not any(g.parent==far and not g.hide_render for g in grids)),f,0)
  if 187<=frame<=219:check('first print angle error',abs(angle(L)-S['opening']['reference_elevation'][0]),f,.02)
  if edit['camera_start']<=frame<=edit['camera_end']:
   height=angle(L)
   if frame>edit['camera_start']:check('opening elevation reversal',max(0.,height-previous_height),frame,.001)
   previous_height=height
   if frame in (220,231,241,251,261,266):
    report.setdefault('opening_elevation_degrees',{})[frame]=height
   if frame==241:check('opening camera still',max(0.,height-30.),frame,0.)
   if frame==266:check('opening camera arrival',abs(height-18.),frame,.02)
  if frame==edit['speed_start']+10:
   check('speed axis visible on cue',int(not vis('Map axis | speed +')),frame,0)
  if 1727<=f<=2033:
   check('local angle error',abs(angle(L)-33.),f,.6)
  if 370<=f<=535:check('lift angle error',abs(angle(L)-18.),f,.35)
  if a0<=f<3135 and vis('Origin grid | bend')==False:
   check('no phantom local grid',int(any(g.parent==local and not g.hide_render for g in grids)),f,0)
  if 2972<=f<=b0:
   x,y=screen(F)
   check('far center kept inside return',max(0.,35-x,x-1245.,35-y,y-685.),f,0.)
  if f in [205,221,411,551,751,950,1085,1196,1241,1291,1351,1821,2151,2972,3135,original_end]:
   report.setdefault('sightlines',{})[frame]={'local_elevation':angle(L),'far_elevation':angle(F),'displayed':[g.name for g in grids if not g.hide_render],'origin_separation_px':(screen(F)-screen(L)).length}
  if 3136<=f<=3234:
   # Project the evaluated type, including the return at the larger map scale.
   # The hovercraft tip and its neighbour share a bearing in the second exposure.
   dots={k:screen(o['Tip | '+k].matrix_world.translation) for k in names}
   for key in names:
    label=o['Identity | '+key]
    if label.hide_render:continue
    box=[screen(label.matrix_world@V(pt)) for pt in label.bound_box]
    for k,pin in dots.items():
     x,y=pin
     gap=max(min(v.x for v in box)-x,x-max(v.x for v in box),min(v.y for v in box)-y,y-max(v.y for v in box))
     check('label and boat tip margin',max(0.,8.-gap),f,0.)
  if frame==last:
   p=S['photograph_layout']
   for k,(u,v) in p['points'].items():
    desired=(V((u,v))-V(p['center_px']))*p['magnification']+V((640,360))
    check('print registration px',(screen(o['Tip | '+k].matrix_world.translation)-desired).length,f,.01)
  if S['bend'][1]<=f<=S['straighten'][0]:
   for k in names:
    arc=o['Bend | '+k];b=arc.data.splines[0].bezier_points;hd=o['Head | '+k]
    check('curve start',(arc.matrix_world@b[1].co-o['Common run'].matrix_world@V((0,0,1))).length,f,.00002)
    check('curve neck',(arc.matrix_world@b[-1].co-hd.matrix_world@V((0,0,-1))).length,f,.00031)
  if f<=1350:
   check('visible extra labels or guides',sum(not item.hide_render for item in opening_off),f,0)
   first_grid=o['Origin grid | first map']
   if frame>=first_grid['full_window'][1] and not first_grid.hide_render:
    check('near-black grid on exit',int(first_grid['grid_alpha']<.045),f,0)
   if f==531:
    entry_vec=m.col[2].xyz.copy()
    raised_pts={k:o['Tip | '+k].matrix_world.translation.copy() for k in names}
   if 531<=f<=769:
    check('camera while local axes visible',(m.col[2].xyz-entry_vec).length,f,1e-5)
    for k in names:check('rigid fleet while grid visible',(o['Tip | '+k].matrix_world.translation-raised_pts[k]).length,f,1e-5)
   if 769<=f<=941:check('rotating grid in alignment',int(not first_grid.hide_render),f,0)
   u,b,c,v=A['second_flash']
   check('second print outside exposure',int((f<=u or f>=v) and not shutter.hide_render),f,0)
   if b<=f<=c:check('missing print',int(shutter.hide_render or abs(shutter.color[3]-A['second_opacity'])>.01),f,0)
   if f==205 or u<=f<=v:
    layer='flat_tips' if f==205 else 'raised_pins'
    pins=A[layer]
    for k,pin in pins.items():
     if k=='tray':continue
     expected=(V(pin)-V(pins['tray']))*A['plate_scale']+V((640,360))
     check(layer+' registration px',(screen(o['Tip | '+k].matrix_world.translation)-expected).length,f,.04)
     check(layer+' missing heads',int(not vis('Head | '+k)),f,0)
    if f==205:check('premature cutter',int(vis('Head | cutter')),f,0)
    else:
     corners=[screen(shutter.matrix_world@V(pt)) for pt in shutter.bound_box]
     if ref is None:ref=corners
     check('second photo corner movement px',max((i-j).length for i,j in zip(corners,ref)),f,.02)
  start,peek,finish=A['reveal']
  if start<=f<=finish:
   sep=(screen(F)-screen(L)).length
   check('reverse travel px',max(0,prev_sep-sep),f,.02)
   if f>start:speed[int(f>peek)].append(sep-prev_sep)
   if f==peek:check('first glimpse px',abs(sep-118),f,.05)
   if f==finish:
    means=[sum(x)/len(x)*30 for x in speed]
    report['origin_separation_px_per_second']=means
    check('second camera move too slow',int(means[1]<2.8*means[0]),f,0)
   prev_sep=sep
  if f==a1:check('handoff alignment',(m.col[2].xyz.normalized()-D4).length,f,.0001)
  if frame==last:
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
 if frame%250==0:print('WORLD',frame,errors[:1],flush=True)
report.update(maximum=worst,errors=errors)
(D/'transforms.json').write_text(json.dumps(report,indent=2)+'\n')
print('WORLD CHECK',worst,errors[:3],flush=True)
assert not errors,errors
