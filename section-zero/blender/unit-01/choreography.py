"""Workshop performance. Seconds in this file are local to the opening."""
import bpy, os, math, json
import studio as h
from studio import *
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos
import decor,book,crt,setpiece
def font(family,stem):
 fn=stem+'.ttf'
 for path in (R/'fonts'/fn,Path('/usr/share/fonts/truetype/artifacts')/family/fn):
  if path.is_file():return str(path)
 raise FileNotFoundError(fn)
def scale_keys(o,keys,base=(1,1,1)):
 for t,f in keys:key(o,'scale',t,tuple(a*max(.0001,f) for a in base))
def value(p,ks):
 for t,v in ks:
  p.default_value=v;p.keyframe_insert('default_value',frame=frame(t))
def coord(o,t,x,y,z):key(o,'location',t,(x,y,z))
def width_text(name,body,loc,width,m,parent,rot,fn,depth=.02,bv=.006):
 o=text(name,body,loc,1,m,parent,rot,fn,depth,bv)
 localx=[v.co.x for v in o.data.splines[0].points] if len(o.data.splines) else []
 bpy.context.view_layer.update()
 xs=[p[0] for p in o.bound_box];ys=[p[1] for p in o.bound_box]
 u=width/(max(xs)-min(xs));o.scale=(u,u,u)
 return o,(min(ys)*u,max(ys)*u)
def block(label,word,width,face,back,fn,tilt=64):
 # Two extrusions give each letter a deep solid body and a lighter fired glaze.
 group=empty(label)
 child=empty(label+' | profile',parent=group)
 t,(y0,y1)=width_text(label+' | sides',word,(0,0,0),width,back,child,(0,0,0),fn,.072,.012)
 s=t.scale.x
 if word=='ENGLISH':t.data.bevel_depth=.016
 f=text(label+' | enamel',word,(0,0,(.075 if word=='ENGLISH' else .067)*s),1,face,child,(0,0,0),fn,.012,.006)
 f.scale=t.scale
 child.rotation_euler=(rad(tilt),0,0)
 child.location.z=-y0*sin(rad(tilt))+.085*s*cos(rad(tilt))+.003
 return group
def fly(o,start,finish,emit_t,land,spin,arc=.78):
 a=Vector(start);b=Vector(finish)
 for u in [0,.15,.35,.50,.72,.88,1]:
  t=emit_t+(land-emit_t)*u
  p=a.lerp(b,u);p.z+=4*u*(1-u)*arc
  if o.name=='B002 | English':p.x+=1.62*(1-u)**1.48*sin(pi*u);p.y-=.32*sin(pi*u)
  key(o,'location',t,p);key(o,'rotation_euler',t,(rad(-2+2*u),rad(.45*spin*(1-u)),rad(-.5*spin*(1-u))))
 # A fired letter comes to rest on contact. Keep its lane stable through the hold.
 key(o,'location',land+.10,b)
 scale_keys(o,[(emit_t-.04,0),(emit_t,0),(land-(land-emit_t)*.62,.63),(land-.06,1),(land,1)])
 o['arrival_frame']=frame(land)
def withdraw(o,a,b):
 # Scale into the foot of the title. No backwards tumble into the desk.
 scale_keys(o,[(a,1),(b,0)])
def pulse(o,t):
 scale_keys(o,[(t-.18,1),(t,1.10),(t+.26,1)])
def area_glow(name,loc,size,energy,keys,c,parent=None):
 # Local spill on the case. Keep the sun as the only sampled light so the
 # light pulse never changes the noise pattern of the tabletop or wall.
 anchor=empty(name,loc,parent)
 for m in bpy.data.materials:
  if m.name not in ('CRT | Ivory ABS','CRT | Putty','CRT | Bezel chamfer','CRT | Case seams','CRT | Deep teal'):continue
  n=m.node_tree.nodes;l=m.node_tree.links.new
  oy=-520 if energy<10 else -960
  tex=n.new('ShaderNodeTexCoord');tex.object=anchor;tex.location=(-950,oy)
  dist=n.new('ShaderNodeVectorMath');dist.operation='LENGTH';dist.location=(-720,oy)
  l(tex.outputs['Object'],dist.inputs[0])
  glow=n.new('ShaderNodeMapRange');glow.clamp=True;glow.location=(-500,oy);glow.label=name
  l(dist.outputs['Value'],glow.inputs[0])
  glow.inputs[1].default_value=.55
  glow.inputs[2].default_value=1.3 if energy<10 else 1.84
  glow.inputs[4].default_value=0
  value(glow.inputs[3],[(t,g*(.23 if energy<10 else .72)) for t,g in keys])
  lum=n.new('ShaderNodeEmission');lum.location=(-200,oy);lum.inputs[0].default_value=color(c)
  l(glow.outputs[0],lum.inputs[1])
  out=next(k for k in n if k.type=='OUTPUT_MATERIAL')
  last=out.inputs[0].links[0].from_socket
  add=n.new('ShaderNodeAddShader');add.location=(out.location.x,-90 if energy<10 else -160)
  out.location.x+=240
  l(last,add.inputs[0]);l(lum.outputs[0],add.inputs[1]);l(add.outputs[0],out.inputs[0])
 return anchor
def wipe(name,body,par,pos,w,font,show,hide,down=False):
 m,n,l,out=surf(name+' | phosphor')
 trans=n.new('ShaderNodeBsdfTransparent')
 em=n.new('ShaderNodeEmission');em.inputs[0].default_value=color('#c1f8ae');em.inputs[1].default_value=1.38
 coord=n.new('ShaderNodeTexCoord');sep=n.new('ShaderNodeSeparateXYZ');l(coord.outputs['Generated'],sep.inputs[0])
 reveal=n.new('ShaderNodeMath')
 reveal.operation='GREATER_THAN' if down else 'LESS_THAN';l(sep.outputs[int(down)],reveal.inputs[0])
 value(reveal.inputs[1],[(show[0],1.01 if down else -.01),(show[1],-.01 if down else 1.01)])
 mult=n.new('ShaderNodeMath');mult.operation='MULTIPLY';l(reveal.outputs[0],mult.inputs[0]);value(mult.inputs[1],[(hide[0],1),(hide[1],0)])
 mix=n.new('ShaderNodeMixShader');l(mult.outputs[0],mix.inputs[0]);l(trans.outputs[0],mix.inputs[1]);l(em.outputs[0],mix.inputs[2]);l(mix.outputs[0],out.inputs[0])
 for nd,x,y in [(coord,-1150,400),(sep,-900,390),(reveal,-660,390),(mult,-410,320),(trans,-220,80),(em,-220,-100),(mix,150,60)]:nd.location=(x,y)
 o,_=width_text(name,body,pos,w,m,par,(pi/2,0,0),font,.001,.0005);o.visible_shadow=False
 return o
def ink_point(u):return (-1.25+1.41*u,-.162+.295*(1-cos(pi*u))/2+.136*(sin(2*pi*u-.98)+.815))
def tube():
 coll('05  •  Terminal & keyboard')
 terminal,display=crt.build_crt(h)
 terminal.location=(3.87,1.65,.003);terminal.rotation_euler.z=rad(-12)
 screen=emit('CRT | Phosphor','#17433d')
 display.data.materials[0]=screen
 value(screen.node_tree.nodes['Glow'].inputs[1],[(0,.58),(1.01,.58),(1.31,2.6),(1.61,1.22),(13.11,1.22),(13.46,2.8),(13.75,1.22),(34.76,1.22),(35.20,.58)])
 area_glow('Language | glow on bezel',(-.2,-.96,1.25),.20,5,[(0,0),(1,0),(1.31,1),(1.68,0),(13.11,0),(13.45,1),(13.75,0)],'#95f4bc',terminal)
 wipe('B001 | LLM','LLM',display,(0,-.028,0),1.01,mono,(1.13,1.64),(22.77,23.05))
 wipe('B007 | Google','Google',display,(0,-.031,0),1.364,mono,(32.40,32.83),(34.76,35.12),True)
 fork=empty('B006 | Two possibilities',(0,-.037,0),display)
 line=emit('Fork | glass','#9de3a7',1.25)
 # Repeat the pencil line in screen coordinates, preserving the choice of branch.
 def screen_stroke(label,points,a,b):
  wire=curve(label,points,.020,line,fork)
  key(wire.data,'bevel_factor_end',a,0)
  key(wire.data,'bevel_factor_end',b,1)
 screen_stroke('Echo | opening',[(-.66+.59*k/36,0,ink_point(k/36)[1]*.43-.047) for k in range(37)],23.03,23.43)
 jz=ink_point(1)[1]*.43-.047
 for k in (-1,1):
  screen_stroke('Echo | fork',[(-.07+.66*i/20,0,jz+.203*k*sin(pi*.52*i/20)) for i in range(21)],23.44,23.84)
 junction=curve('Echo | junction',[(.061*cos(i*pi/20),-.016,.061*sin(i*pi/20)) for i in range(40)],.018,emit('Echo | ember','#ffab59',1.24),fork,closed=True)
 junction.location=(-.07,0,jz)
 scale_keys(junction,[(23.36,0),(23.52,1)])
 lightdot=ball('B006 | next step',(.59,-.021,jz+.203),.074,emit('Next | warm white','#ffdf8b',1.65),fork)
 scale_keys(lightdot,[(23.94,0),(24.16,1)])
 scale_keys(fork,[(22.99,0),(23.02,1),(32.00,1),(32.36,0)])
 coll('06  •  B007   /   The idea')
 lamp=empty('B007 | Lamp',(-.60,0,1.858),terminal)
 brass=mat('Bulb | antique brass','#ce8b37');dark=mat('Bulb | thread','#55372d');lit=emit('Bulb | opaline amber','#ffce61',1.6)
 for i,(r,z,d,m) in enumerate([(.252,.02,.085,dark),(.215,.077,.06,brass),(.14,.17,.176,dark),(.134,.29,.07,brass),(.113,.38,.135,lit)]):
  cyl('Lamp | fitting',(0,0,z),r,d,m,lamp,bevel=.013)
 for i in range(4):cyl('Lamp | spiral',(0,0,.122+.045*i),.15,.023,brass,lamp,bevel=.007)
 bulb=ball('Lamp | opal glass',(0,0,.67),.321,lit,lamp);bulb.scale.z=1.12
 hot=emit('Ember','#ffedb8',2.1)
 o=ball('Glint',(-.105,-.303,.73),.057,hot,lamp);o.scale=(.70,.55,1.48);o.rotation_euler.y=.37
 for angle in [0,36,72,108,144,180]:
  a=rad(angle);d=Vector((cos(a),0,sin(a)));c=Vector((0,0,.68))
  ray=curve('Ray',[c+d*.435,c+d*.54],.016,lit,lamp)
  key(ray.data,'bevel_factor_start',31.98,0.)
  key(ray.data,'bevel_factor_start',32.36,1.)
 # The bulb warms from its center and cools as the terminal takes over.
 n=lit.node_tree.nodes;l=lit.node_tree.links.new
 face=n.new('ShaderNodeLayerWeight');face.location=(-610,0)
 ramp=n.new('ShaderNodeValToRGB');ramp.location=(-360,0)
 ramp.color_ramp.elements[0].color=color('#ffe9ac');ramp.color_ramp.elements[1].color=color('#e18d27')
 l(face.outputs['Facing'],ramp.inputs[0]);l(ramp.outputs[0],n['Glow'].inputs[0])
 value(n['Glow'].inputs[1],[(28.86,.64),(29.25,1.43),(31.94,1.43),(32.40,.49)])
 value(hot.node_tree.nodes['Glow'].inputs[1],[(31.94,2.10),(32.4,.73)])
 scale_keys(lamp,[(28.84,0),(29.26,1),(33.56,1),(34.12,0)])
 area_glow('B007 | Amber spill',(-.62,-.34,2.6),.18,46,[(28.95,0),(29.4,1),(31.94,1),(32.38,0)],'#ffb641',terminal)
 sign=block('B007 | On the back bench','LANGUAGE MODELS',4.48,ivory,mahogany,displayfont,83)
 sign.location=(0,4.22,.552)
 scale_keys(sign,[(30.32,0),(30.81,1),(34.76,1),(35.19,0)])
 return terminal
def concept():
 coll('07  •  B001–03   /   The task')
 words=block('B001 | Words','WORDS',2.79,mint,teal,serif)
 fly(words,(-2.28,1.14,.38),(-2.65,-1.28,.002),1.68,2.26,-8,.73)
 pulse(words,27.44);withdraw(words,34.36,34.84)
 nums=block('B001 | Numbers','NUMBERS',2.54,ivory,mahogany,serif)
 fly(nums,(3.35,.768,1.24),(.925,.49,.002),2.41,2.94,11,.48)
 withdraw(nums,6.48,7.07)
 en=block('B002 | English','ENGLISH',3.05,ivory,mahogany,serif)
 fly(en,(-1.28,.63,.41),(1.18,-1.25,.002),7.25,7.90,-4,.52)
 withdraw(en,10.6,11.04)
 # An animated ceramic highlight follows the recorded word “numbers”.
 glaze=gold.copy();glaze.name='B007 | Numeral glint'
 nt=glaze.node_tree;n=nt.nodes;l=nt.links.new
 coord=n.new('ShaderNodeTexCoord');coord.location=(-1540,-250)
 sep=n.new('ShaderNodeSeparateXYZ');sep.location=(-1350,-250);l(coord.outputs['Generated'],sep.inputs[0])
 delta=n.new('ShaderNodeMath');delta.operation='SUBTRACT';delta.location=(-1140,-250);l(sep.outputs[0],delta.inputs[0])
 value(delta.inputs[1],[(27.96,-.22),(28.62,1.22)])
 diff=n.new('ShaderNodeMath');diff.operation='ABSOLUTE';diff.location=(-950,-250);l(delta.outputs[0],diff.inputs[0])
 curveval=n.new('ShaderNodeMapRange');curveval.location=(-730,-250);curveval.clamp=True
 l(diff.outputs[0],curveval.inputs[0]);curveval.inputs[2].default_value=.18
 curveval.inputs[3].default_value=2.6;curveval.inputs[4].default_value=.36
 l(curveval.outputs[0],n['Bounce'].inputs[1])
 count=block('B003 | First numbers','1, 2, 3…',2.54,glaze,mahogany,serif)
 fly(count,(3.32,.76,1.25),(.925,.49,.004),11.02,11.63,8,.42)
 withdraw(count,34.36,34.84)
 # a single hand-drawn swash in 3D
 arrow=empty('B003 | Curl')
 pts=[(-1.09,-1.12,.091),(-.60,-.94,.13),(-.11,-1.36,.10),(-.32,-1.62,.095),(-.64,-1.26,.156),(-.46,-.86,.152),(-.16,-.63,.152),(.13,-.39,.146)]
 body=curve('From words to numbers',pts,.059,mat('Arrow | malachite','#11836e'),arrow,True)
 key(body.data,'bevel_factor_end',10.94,0.0);key(body.data,'bevel_factor_end',11.68,1.)
 key(body.data,'bevel_factor_start',12.1,0.0);key(body.data,'bevel_factor_start',12.55,1.)
 tip=h.mesh('Direction | head',[(-.191,-.1,0),(.191,-.1,0),(0,.24,0),(-.191,-.1,.052),(.191,-.1,.052),(0,.24,.052)],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],pts[-1],body.data.materials[0],arrow,(0,0,rad(-47)))
 bevelobj(tip,.018)
 scale_keys(tip,[(11.55,0),(11.68,1),(12.46,1),(12.6,0)])
 return words
def writing():
 coll('08  •  B004–06   /   Where to begin')
 paperroot=empty('B004 | Prompt card')
 note=mat('Stock | linen','#fff1cb');graphite=mat('Ink | graphite','#243f46');ochre=mat('Junction | amber','#c55b25')
 box('Paper', (0,0,.016),(3.52,1.54,.031),note,.014,paperroot)
 box('Paper | margin',(-1.50,0,.035),(.014,1.53,.003),mat('Red rule','#cf8372'),parent=paperroot)
 for t,z,a in [(15.68,1.20,.041),(15.83,.94,.018),(16.06,.095,-.028),(16.12,.003,-.032)]:
  key(paperroot,'location',t,(1.42,-2.03,z));key(paperroot,'rotation_euler',t,(0,.032*min(1.,max(0.,z-.003)),a))
 scale_keys(paperroot,[(15.66,0),(15.95,1),(33.97,1),(34.42,0)])
 pencil=empty('B004 | Pencil • tip drives the stroke',parent=paperroot)
 axis=empty('Cedar pencil',(0,0,0),pencil);axis.rotation_euler.y=rad(90)
 def sharpened(name,r0,r1,z1,z2,material):
  n=12
  pts=[(r*cos(i*pi*2/n),r*sin(i*pi*2/n),z) for z,r in ((z1,r0),(z2,r1)) for i in range(n)]
  return h.mesh(name,pts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))],(0,0,0),material,axis)
 sharpened('Lead',.004,.022,0,.096,graphite)
 sharpened('Birch',.022,.064,.096,.27,mat('Raw pencil','#db9561'))
 cyl('Barrel',(0,0,1.022),.065,1.51,teal,axis,bevel=.006)
 cyl('Brass ferrule',(0,0,1.821),.069,.129,gold,axis,bevel=.012)
 cyl('Eraser',(0,0,1.938),.064,.129,mat('Eraser | rose','#e1735a'),axis,bevel=.012)
 xy=ink_point
 start,end=492,571  # begin / stop, both measured on the retained voice track
 path=[(*xy(i/(end-start)),.052) for i in range(end-start+1)]
 stroke=curve('B004 | A single idea',path,.024,graphite,paperroot)
 stroke.data.bevel_factor_mapping_end='RESOLUTION'
 key(stroke.data,'bevel_factor_end',(start-1)/FPS,0)
 key(stroke.data,'bevel_factor_end',(end-1)/FPS,1)
 for fc in stroke.data.animation_data.action.fcurves:
  for p in fc.keyframe_points:p.interpolation='LINEAR'
 for t,z,a in [(16.09,1.05,28),(16.30,.04,21)]:
  key(pencil,'location',t,(*xy(0),.057+z));key(pencil,'rotation_euler',t,(0,rad(-a),rad(20)))
 for i in range(end-start+1):
  u=i/(end-start);t=(start+i-1)/FPS
  key(pencil,'location',t,(*xy(u),.053));key(pencil,'rotation_euler',t,(0,rad(-21-9*sin(u*pi)),rad(20-25*u)))
 for t,loc,a in [(19.12,(.225,.125,.27),-13),(19.41,(1.12,-.22,.33),-5),(19.78,(1.596,-.59,.09),.62)]:
  key(pencil,'location',t,loc);key(pencil,'rotation_euler',t,(0,rad(a),rad(-5)))
 scale_keys(pencil,[(16.03,0),(16.20,1)])
 x0,y0=xy(1)
 for i in range(2):
  for j in range(6):
   segment=curve('B005 | Alternative %d.%d'%(i+1,j+1),[(x0+1.1*v,y0+(.39 if i==0 else -.47)*sin(v*pi*.52),.055) for v in ((j+.16)/6,(j+.85)/6)],.022,graphite,paperroot)
   st=20.35+.12*i+.06*j;key(segment.data,'bevel_factor_end',st,0);key(segment.data,'bevel_factor_end',st+.061,1)
 ring=curve('B005 | Junction',[(.129*cos(i*pi/24),.129*sin(i*pi/24),0) for i in range(48)],.032,ochre,paperroot,closed=True)
 ring.location=(x0,y0,.087);scale_keys(ring,[(19.47,0),(19.78,1),(20.34,1),(20.67,1.18),(20.98,1)])
 value(ochre.node_tree.nodes['Bounce'].inputs[1],[(20.32,.38),(20.67,1.60),(21.76,.93),(22.96,.38)])
def set_camera(sc):
 cam=sc.camera
 start=Vector((0,-11,8.30));look=Vector((0,0,1.2))
 end=Vector((.1,-.74,5.05));target=Vector((.1,-.66,.08))
 # Start at rest. The compensation and its first two derivatives vanish at the handoff.
 for f in range(1208,1266):
  x=max(0,(f-1208)/115)
  phase=min(1.,(f-1208)/56)
  u=(x*x*(3-2*x))*.46+x*.54 - .54*x*(1-phase)**3
  cam.location=start.lerp(end,u);cam.rotation_euler=(look.lerp(target,u)-cam.location).to_track_quat('-Z','Y').to_euler()
  cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
 for fc in cam.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
def build():
 global teal,ivory,mahogany,mint,gold,mono,displayfont,serif
 sc=reset()
 mono=font('dm-mono','DMMono_400Regular');serif=font('fraunces','Fraunces_700Bold');displayfont=font('oswald','Oswald_700Bold')
 teal=mat('Glaze | petrol','#10534d');ivory=mat('Glaze | chalk','#fff3d5');mahogany=mat('Inlay | walnut','#53291f');mint=mat('Glaze | seafoam','#8be4c2');gold=mat('Glaze | egg yolk','#ffb340')
 coll('01  •  Atelier');decor.build_decor(h)
 for material in bpy.data.materials:
  if material.name.startswith('Daybreak ·'):
   value(material.node_tree.nodes['Emission'].inputs[1],[(29.88,1.),(30.52,1.42),(31.18,1.)])
 setpiece.furniture()
 coll('04  •  B001–02   /   English dictionary')
 b=book.build_book(h);b.rotation_euler.z=.072
 # Keep the lower cover in world registration, including throughout the close.
 b.location=(-2.33,1.17,.007);b.lock_location=(True,True,True)
 tube();concept();writing()
 t=setpiece.tray()
 # Enter at full size from above the set. Use a short braking phase
 # as the underside meets the wood. The final key holds its weight.
 # Start above the entire set so the shadow also enters continuously.
 for f in range(1107,1166):
  u=(f-1107)/58
  approach=min(1.,(f-1107)/22)
  z=.001+13.6*(1-u*u*(3-2*u))+6.4*(1-approach*approach*(3-2*approach))
  coord(t,(f-1)/FPS,.10,-.58,z)
  key(t,'rotation_euler',(f-1)/FPS,(0,-.035*(1-u)**2,0))
 set_camera(sc)
 sc.world.cycles.sampling_method='NONE';sc.cycles.use_light_tree=False;sc.cycles.light_sampling_threshold=0
 for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
 sc.cycles.samples=3
 return sc
