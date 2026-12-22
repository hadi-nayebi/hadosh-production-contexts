"""The exact end of the register turns into the plane. Only the camera changes units."""
from motifs import *
import revision,placement,plane,move

def register(s):
 # Re-evaluate the closing pose at the source frame and keep those object transforms.
 old=set(bpy.data.objects)
 p=group('03.01   /   Inherited size register')
 revision.size_scene(p)
 revision.question(p)
 s.frame_set(2782)
 for o in set(bpy.data.objects)-old:
  if o.animation_data:o.animation_data_clear()
  if o.name.startswith('Rank | print '):
   for child in o.children_recursive:
    child['print']=True
 for a in list(bpy.data.actions):
  if not a.users:bpy.data.actions.remove(a)
 s.frame_set(1)
 return p

def slot(p):
 # Only this bracket expands. The first number remains aligned with its original stop.
 old=bpy.data.objects['B021 | first coordinate']
 off(old,16,1)
 pair=empty('B021 | Galleon pair',(1.30,-.668,.012),p)
 scl(pair,(16,0),(17,1))
 face=empty('B021 | Enamel',(0,0,.011),pair)
 plate(face,'Number | Enamel',(0,0,0),.56,.244,PALETTE['galleon'],.053)
 loc(face,(17,(0,0,.011)),(37,(.185,0,.011)))
 scl(face,(17,1),(37,(1.70,1,1)))
 for char,x in [('[',-.155),('8',0),(']',.155)]:
  c=typ(pair,char,(x,0,.025),.14,revision.IVORY,'mono')
  if char==']':loc(c,(17,(x,0,.025)),(37,(x+.378,0,.025)))
 comma=empty('B021 | Comma',(0,0,0),pair)
 typ(comma,',',(.085,.0,.026),.131,revision.IVORY,'mono')
 num=empty('B021 | New slot',(0,0,0),pair)
 typ(num,'−5',(.316,0,.026),.135,revision.IVORY,'mono')
 on(comma,26,5);on(num,32,11)
 loc(pair,(90,(1.30,-.668,.012)),(155,(.964,-.739,.132)))
 plane.follow_lens(pair,169)
 off(pair,177,16)

def lift(p):
 import keel
 shelf=placement.handoff(p)
 prints=[]
 start,end=keel.FIRST,keel.LAST
 for j,k in enumerate(revision.NAMES):
  root=bpy.data.objects['Rank | print '+k]
  prints.append(root)
  x,y,z=root.location
  # Allow for the .018 paper stock. The ink ends at the keel's centreline.
  loc(root,(86,(x,y,z)),(start,(x,.086,.162)))
  key(root,'rotation_euler',87,(0,0,0))
  key(root,'rotation_euler',start,(pi/2,0,0))
  # The canoe drawing has a taller rim. Bring it gently down to the
  # physical profile so there is only one gunwale during the dissolve.
  art=next(o for o in root.children if o.name.startswith('Sticker | '))
  height={'canoe':.1085,'yacht':.2823,'galleon':.5501}[k]
  target=(placement.WIDTH[k]/art['art_width'],height/art['art_height'],1)
  scl(root,(103,1),(start+8,target),(end,target),(end+1,0))
  boat=shelf[k]
  xx=placement.FIRST[k]
  loc(boat,(start,(xx,0,0)),(194,(xx,0,0)))
  scl(boat,(start-1,0),(start,1),(194,1),(195,0))
  physical=next(o for o in boat.children_recursive if o.name.startswith('Model | '))
  yaw=physical.rotation_euler.z
  key(physical,'rotation_euler',start+12,(0,0,0))
  key(physical,'rotation_euler',165+2*j,(0,0,yaw))
  scl(physical,(start+8,(1,.215,1)),(161+2*j,1))
  for o in boat.children_recursive:
   if o.name.startswith(('B022 | Stud','Porcelain pin')):
    home=o.scale.copy()
    scl(o,(start+3,0),(end,home))
  a=bpy.data.objects['Ordinal | '+k+' plaque']
  off(a,73+j*3,17)
 for name in ['B017 | Era ticket','B020 | Other words','B020 | Era bookmark','B020 | Keep size']:
  a=bpy.data.objects[name];off(a,72,20)

 if bpy.context.scene.get('unit')==3:
  keel.compose(bpy.context.scene,prints,shelf.values())

def continue_rule(p):
 # The groove travels to the horizontal center before the equally registered grid opens.
 a=bpy.data.objects['B016 | Walnut cover']
 b=bpy.data.objects['B019 | Order register']
 loc(a,(85,(0,-.22,0)),(113,(0,0,0)))
 loc(b,(85,(0,-.22,0)),(113,(0,0,0)))
 scl(b,(88,1),(103,(1,.05,.05)),(104,0))
 scl(a,(88,1),(112,(.904,.04,.18)),(113,0))
 grid=group('03.02   /   Size and history')
 plane.grid(grid,98)
 hx=bpy.data.objects['Size axis']
 hx.animation_data_clear()
 scl(hx,(98,0),(99,(.99,.05,1)),(113,1))
 loc(hx,(98,(0,-.070,.004)),(113,(0,0,.004)))
 for title in ('Grid • divisions','History axis'):
  x=bpy.data.objects[title]
  scl(x,((97 if title.startswith('Grid') else 107),0))

def build(s):
 move.plane(s)
 p=register(s)
 slot(p);lift(p);continue_rule(p)
 check_lift(s)
 features=placement.build(s)
 import os
 if not os.getenv('ONLY_INTRO'):
  import maproom
  maproom.build(s,features)

def check_lift(s):
 import keel
 for frame in range(keel.FIRST,keel.LAST+1):
  s.frame_set(frame)
  for k in revision.NAMES:
   ink=bpy.data.objects['Rank | print '+k].matrix_world @ Vector((0,0,.018))
   hull=bpy.data.objects['Model | '+k].matrix_world @ Vector((0,0,.006))
   assert (ink-hull).length<1.e-4,(frame,k,ink,hull)
