"""Direction 07. A single Blender scene at 30 fps. All intervals below use local seconds."""
import sys,pathlib,os
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from fleet import *
from math import exp,log
from statistics import mean
import concept_space as stage
from clock07 import retime, shot_frame
assert unit==7 and sc.frame_end==end
revision=B.spec(str(S),"revision")
assert end==revision["frames"]==3160
end=2620  # R1 choreography clock until all picture keys have been generated
E=B.spec(str(S),'entrance'); start=E['next_entrance']; hub=E['shared_scene']
pin=B.spec(str(S),'pins')
for k,digest in {**pin["filmwork"],**{k:pin["rig"][k] for k in ["sources/fleet06.blend","fleet.py","hubgrid.py"]}}.items():
 assert hashlib.sha256((P/k).read_bytes()).hexdigest()==digest,k
load_assets(lambda n:n.startswith(('Shaft | ','Head | ','Pin | ','House 0','House 1','Home 0','Home 1','Mean • shaft','Mean • head','houseboat |','cutter |','carrack |','kayak |')) or n in ('Camera • continuous','Distant | hearth'))
assert not [o.name for o in sc.objects if o.name.startswith(("Home pin ","Home tie "))], "Unit 6 overlay animation is local to Unit 6"
import dwellings05
dwellings05.install([w["word"] for w in start["homes"]])
night()
homecolors={o.name:tuple(o.color[:3]) for o in sc.objects if o.name.startswith("Home ")}
local,far=stage.install()
base=V(hub['origin']); far.location=base
Q=Matrix(start['world']).to_quaternion()
house=V(hub['active']['house']['tip']); R=hub['radius']
N=(house-base).normalized();Y=Q@V((0,1,0));X=Q@V((1,0,0))
plane=empty('Hub | house map',house);plane.rotation_mode='QUATERNION';plane['planar_house_map']=True
cam=solid(ob('Camera • continuous'),(1,1,1,1));sc.camera=cam;cam.data.animation_data_clear()
cam.data.sensor_width=36;cam.data.lens=35;cam.data.shift_x=0;cam.data.shift_y=0;cam.data.clip_start=.0005;cam.data.clip_end=80;cam.data.dof.use_dof=False
sc.frame_set(1);sc.view_layers[0].update()
# The plane is perpendicular to house. Keep the linked R8 grid fixed on that basis.
grid=G.occurrence(sc,plane,start['grid']['size'],dict(name="Era and size",window=[-152,952],open=59,exit=55,level=.91,z_axis=False,reason="Carry the full R8 exit into the word association example."))
# Reuse the grid asset, true common hub and scale from the paired
# comparison. The new axis set opens only after the local plane is clear.
# These times are on the design clock and will move with the same retime().
ground=G.occurrence(sc,far,stage.record['grid_scale']*R,
 dict(name="common part",window=[1069,1903],open=54,exit=37,level=.56,
      z_axis=False,reason="Locate the returning copies and cutter at the common origin."))
plane.rotation_quaternion=Q
F=lambda t:max(1,round(t*30)+1)
def time(f):return (f-1)/30
def ease(t,a,b):return smooth((t-a)/(b-a))
def interp(a,b,u):return a+(b-a)*u
def mix(a,b,t):return tuple(interp(x,y,t) for x,y in zip(a,b))
def path(obj,prop,pts,how='BEZIER'):vec(obj,prop,[(F(t),v) for t,v in pts],how)
def values(obj,prop,index,pts,how='BEZIER'):keys(obj,prop,index,[(F(t),v)for t,v in pts],how)
def fade(o,pts):
 values(o,'color',3,pts)
 visible(o,[(F(pts[0][0]),F(pts[-1][0]))])
 # Visibility is consistent in the viewport and the render.
 keys(o,'hide_viewport',0,[(0,1),(F(pts[0][0]),0),(F(pts[-1][0])+1,1)],'CONSTANT')
def tint(o,pts):
 for i in range(3):values(o,'color',i,[(t,c[i]) for t,c in pts])
def size(o,pts):
 path(o,'scale',[(t,(n,)*3) for t,n in pts])
def point(n,v):return empty(n,v,'01 • Coordinates')
def dup(src,n,c,g='06 • Concept geometry'):
 o=add(ob(src).copy(),g);o.name=n
 solid(o,(*c[:3],1));return o
ink=(1,.91,.71);bronze=(1,.65,.18);gold=(1,.61,.09);milk=(.96,.91,.74)
palette=dict(wood=(.98,.43,.115),brick=(1,.137,.082),stone=(.54,.79,1.),house=gold,boat=milk,patrol=(.19,.51,1.),sport=(.31,1,.47),transport=(1,.285,.61),size=(.13,.86,1.),age=(.68,.41,1),speed=(.15,1,.84),water=(.20,.58,.91),glass=(.76,.85,.73))
# Each head is pivoted at the tip. The neck and shaft solve from live endpoints.
def arrow(n,a,b,c,dims,vis,src=None):
 if src:
  h=solid(ob(src+' • head'),(*c[:3],1));s=solid(ob(src+' • shaft'),(*c[:3],1))
 else:
  h=dup('Mean • head',n+' • head',c);s=dup('Mean • shaft',n+' • shaft',c)
 neck=cap(h,a,b,[(F(t),r,l)for t,d,r,l in dims])
 shaft(s,a,neck,[(F(t),d)for t,d,r,l in dims])
 for p in [h,s]:fade(p,vis)
 return h,s
def dot(n,source,col,scales,vis):
 z=dup('Distant | hearth',n,col);z.parent=source;size(z,scales);fade(z,vis);return z
def rot(ax,d):return Matrix.Rotation(radians(d),3,ax).to_quaternion()
cam0=V([row[3] for row in start['camera']['world'][:3]])
def hinge(t):
 # Evaluate tilt in elapsed film time. The denser keys near the axis entrance
 # cannot change angular velocity when the spoken beats have different lengths.
 return ease(shot_frame(t*30+1),shot_frame(15.26*30+1),shot_frame(21.70*30+1))
def initial(t):
 # Hold the inherited projection through the whole question. Then gently
 # hinge the plane to make room for the third dimension.
 turn=hinge(t)
 q=Q@rot('Z',-19*turn)@rot('X',62*turn)
 dist=interp((cam0-house).length,.202,turn)
 return (cam0 if t<15.26 else house+q@V((0,0,dist))),q,35.,(0.,0.)
exec((P/'orbit07.py').read_text())
samples={f:pose(time(f)) for f in range(1,end+1)}
def screen(p,t):
 e,q,l,(u,v)=samples[min(end,F(t))];x,y,z=q.inverted()@(p-e)
 return (640-u*1280-x*1280*l/(36*z),360+v*1280+y*1280*l/(36*z))
samples[458.8]=samples[1]
source=sorted(set(range(1,end+1,2))|{458.8,end})
for f1,f2 in zip(range(1,end),range(2,end+1)):
 if samples[f1][1].dot(samples[f2][1])<0:samples[f2][1].negate()
vec(cam,'location',[(f,samples[f][0])for f in source],'LINEAR')
vec(cam,'rotation_quaternion',[(f,samples[f][1]) for f in source],'LINEAR')
for k,i in [('lens',2),('shift_x',0),('shift_y',1)]:
 keys(cam.data,k,0,[(f,samples[f][2]if k=='lens'else samples[f][3][i])for f in source],'LINEAR')
fontcache={};tags=[]
def label(name,text,pos,height,col,a,b,font='Lora',enter=.38,leave=.33):
 if font not in fontcache:fontcache[font]=bpy.data.fonts.load(str(P/'kit/fonts'/(font+'_700Bold.ttf')),check_existing=True)
 data=bpy.data.curves.new(name,'FONT');data.font=fontcache[font];data.body=text;data.align_x='CENTER';data.align_y='CENTER';data.resolution_u=8
 o=add(bpy.data.objects.new('Type | '+name,data),'04 • Lettering');data.materials.append(ob('Mean • shaft').active_material)
 solid(o,(*col[:3],1));root=empty('Text position | '+name,g='04 • Lettering');root.parent=cam
 o.parent=root
 sc.view_layers[0].update();bb=[V(v) for v in o.bound_box];h=max(v.y for v in bb)-min(v.y for v in bb);w=max(v.x for v in bb)-min(v.x for v in bb)
 # Fixed type scales for siblings. Equal box heights would enlarge words without
 # ascenders and shrink words with descenders. Preserve the registered Unit 8 exit.
 family_scale=None
 if not name.startswith('end '):
  if font=='Caveat': family_scale=54
  if font=='Lora':
   family_scale=46 if name.startswith(('reading ','estimate ','same estimate ')) else 51
   if name.startswith(('key ','priced ')): family_scale=55
   if name.startswith(('Material in ','step ')): family_scale=49
 if name.startswith('word '): family_scale=40 if name!='word villa' else 35
 if name.startswith('cue '):family_scale=45
 if name in ['Size','Era','Third axis']: family_scale=40
 if name.startswith('score '):family_scale=44
 if name.startswith('association '):family_scale=46
 if name.startswith('ask '):family_scale=51
 if name.startswith('level '):family_scale=37
 if name.startswith('family '):family_scale=46
 if name.startswith('intro '):family_scale=43
 if name.startswith('keyidea '):family_scale=63
 if family_scale:height=family_scale*h
 center=sum(bb,V())/8;o.location=-center*(height/h);o.scale=(height/h,)*3
 tags.append((name,a,b,w*height/h,height))
 track=[];zs=[]
 for f in list(range(F(a-enter),min(end,F(b))+1,2))+[min(end,F(b))]:
  t=time(f);u,v=pos(t) if callable(pos)else pos;_,_,lens,(dx,dy)=samples[f]
  pp=.000012;z=1280*lens/36*pp
  s=.86+.14*ease(t,a-enter,a)-.035*ease(t,b-leave,b) if not name.startswith('end ') else .045+.955*ease(t,a-enter,a)+.039*math.sin(pi*ease(t,a-.14,a+.25))-.06*ease(t,b-leave,b)
  track.append((f,((u-640+dx*1280)*pp,(360-v+dy*1280)*pp,-z)))
  zs.append((f,(pp*s,)*3))
 vec(root,'location',track,'LINEAR');vec(root,'scale',zs,'LINEAR')
 fade(o,[(a-enter,0),(a-.03,1),(b-leave,1),(b,0)])
 return o
for name in names:
 for prefix in ('Shaft | ','Head | ','Pin | '):ob(prefix+name).hide_render=True;ob(prefix+name).hide_viewport=True
for n in ['Mean • shaft','Mean • head','Distant | hearth']:
 obj=ob(n);solid(obj,(*ink,1));obj.hide_render=obj.hide_viewport=True
for n in ['houseboat','cutter','kayak','carrack']:
 for p in ['rim','line','gold','detail']:
  o=ob(n+' | '+p);o.animation_data_clear();o.hide_render=o.hide_viewport=True
exec((P/'light07.py').read_text())
exec((P/'houses07.py').read_text())
# A guide render can precede the pickup. Portable delivery requires the
# revised purpose line and the same cue times as the packed soundtrack.
cue_sheet=json.loads((P.parent/'audio-work/cues07.json').read_text())
readback=cue_sheet['beats']
assert [b['id'] for b in readback]==list(spec['cues'])
assert all(b['start']==spec['cues'][b['id']] for b in readback)
sc['mix_sha256']=cue_sheet['sha256']
purpose_words=[w['word'] for w in readback[15]['words']]
sc['purpose_pickup']=purpose_words[-8:]==('Patrol. Other boats point toward sport and transport.').split()
recall={w['word'].strip('.,').lower():w['start'] for b in readback[15:17] for w in b['words']} if sc['purpose_pickup'] else {}
exec((P/'concepts07.py').read_text())
ga,gd=G._kit();ga.setup_layers(sc)
retime(bpy.data.actions)
exec((P/'comparison07.py').read_text())
for task in turns:solve_turn(*task)
sc.timeline_markers.clear()
for cue,sec in spec['cues'].items():sc.timeline_markers.new(cue,frame=round(sec*48000)//1600+1)
end=sc.frame_end
from framecheck07 import edit
sc['edit_identity']=json.dumps(edit(P),sort_keys=True)
sc["unit_revision"]="R8-candidate"
sc["cue_clock"]=json.dumps(revision["design_seconds"])
track=sc.sequence_editor_create().sequences.new_sound("07 • Stereo",str(P.parent/"audio-work"/"Unit-07.wav"),1,1)
assert track.frame_final_duration==end
sc.render.use_sequencer=False;sc.sync_mode="AUDIO_SYNC";sc.render.fps=30
sc["dominant_origin"]="Hub | common"; sc["hand_off"]="continuity.json";sc["current_concepts"]=",".join(main)
for k,tip in main.items():tip["concept_id"]=k
for k,ar in arrows.items():
 for z in ar:z["concept_id"]=k
for a in bpy.data.sounds:
 if not a.packed_file:a.pack()
sc["grid_done"]=math.ceil(shot_frame(ground["window"][1]+1))
sc["common_guide"]=ground.name
sc['active_scene']='house words · era · size · wood · concept space'
(D/'type.json').write_text(json.dumps(tags,indent=1))
save()
