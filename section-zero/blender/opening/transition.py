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
 shelf=placement.handoff(p)
 for j,k in enumerate(revision.NAMES):
  t=129+4*j
  root=bpy.data.objects['Rank | print '+k]
  x,y,z=root.location
  # Hinge the bottom edge of the print up to the upright profile.
  # Rotate through 90 degrees relative to the tray. Rolling farther
  # makes the old print disappear edge-on to the moving lens.
  loc(root,(86,(x,y,z)),(t,(x,.068,.162)))
  key(root,'rotation_euler',87,(0,0,0))
  key(root,'rotation_euler',t,(pi/2,0,0))
  scl(root,(t,1),(t+1,0))
  boat=shelf[k]
  # The keel stays put. Reveal beam, never crush the hull height.
  xx=placement.FIRST[k]
  loc(boat,(t+1,(xx,0,0)),(194,(xx,0,0)))
  scl(boat,(t,0),(t+1,1),(194,1),(195,0))
  physical=next(o for o in boat.children_recursive if o.name.startswith('Model | '))
  yaw=physical.rotation_euler.z
  key(physical,'rotation_euler',t+1,(0,0,0))
  key(physical,'rotation_euler',t+31,(0,0,yaw))
  scl(physical,(t+1,(1,.084,1)),(t+28,1))
  for o in boat.children_recursive:
   if o.name.startswith(('B022 | Stud','Porcelain pin')):
    home=o.scale.copy()
    scl(o,(t,0),(t+13,home))
  a=bpy.data.objects['Ordinal | '+k+' plaque']
  off(a,73+j*3,17)
 for name in ['B017 | Era ticket','B020 | Other words','B020 | Era bookmark','B020 | Keep size']:
  a=bpy.data.objects[name];off(a,72,20)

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
 # A model is placed in tray space, while the print starts in local label space.
 # Check the world-space center on both sides of each change of representation.
 for j,k in enumerate(revision.NAMES):
  t=129+4*j
  s.frame_set(t)
  at=bpy.data.objects['Rank | print '+k].matrix_world.translation.x
  for frame in (t+1,t+15,194):
   s.frame_set(frame)
   x=bpy.data.objects['B021 | Shelf '+k].matrix_world.translation.x
   assert abs(at-x)<1.e-4,(frame,k,at,x)
