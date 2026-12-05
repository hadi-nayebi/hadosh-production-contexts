"""Continue the native Beat 45 scene. All review timings are local, one-based at 30 fps."""
import bpy, math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
D=Path(__file__).resolve().parent
s=bpy.context.scene
def empty(name,parent=None,pos=(0,0,0)):
 o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.parent=parent;o.location=pos;return o
def material(name,rgb,metal=0,rough=.27):
 m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
def finish(o,name,parent,pos,m,bevel=0):
 o.name=name;o.parent=parent;o.location=pos;o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Rounded glaze','BEVEL');b.width=bevel;b.segments=4
  o.modifiers.new('Surface normals','WEIGHTED_NORMAL')
 return o
def box(name,parent,pos,dimensions,m,bevel=.035):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object
 for v in o.data.vertices:
  for i,d in enumerate(dimensions):v.co[i]*=d
 return finish(o,name,parent,pos,m,bevel)
def mesh(name,parent,vertices,faces,m,bevel=.025):
 me=bpy.data.meshes.new(name);me.from_pydata(vertices,[],faces);me.update()
 o=bpy.data.objects.new(name,me);s.collection.objects.link(o);return finish(o,name,parent,(0,0,0),m,bevel)
def hull(name,p,length,width,rings,m):
 # A fuller stern and a narrowing bow, with independently beveled gunwales.
 n=48;verts=[]
 for z,factor in rings:
  for i in range(n):
   t=i*2*pi/n; xx=cos(t)
   verts.append((length*.5*xx*factor,width*.5*math.copysign(abs(sin(t))**.62,sin(t))*(1-.17*xx)*factor,z))
 faces=[tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))]
 faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(rings)-1) for i in range(n))
 return mesh(name,p,verts,faces,m,.014)
def disc(name,parent,pos,r,dep,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=dep);o=finish(bpy.context.object,name,parent,pos,m,.009);o.rotation_euler.x=pi/2;return o
def scale(o,keys):
 for f,k in keys:o.scale=(k,k,k);o.keyframe_insert(data_path='scale',frame=f)
def loc(o,keys):
 for f,pt in keys:o.location=pt;o.keyframe_insert(data_path='location',frame=f)
def light_keys(m,keys):
 p=m.node_tree.nodes['Principled BSDF'];p.inputs['Emission Color'].default_value=(1,.46,.095,1)
 for f,v in keys:p.inputs['Emission Strength'].default_value=v;p.inputs['Emission Strength'].keyframe_insert(data_path='default_value',frame=f)
def tag(word,parent,pos):
 stone=bpy.data.materials['Nameplate • glazed warm stone'];ink=bpy.data.materials['Deep marine ink']
 group=empty(word+' nameplate',parent,pos);box('Stone • '+word,group,(0,0,0),(1.38,.08,.37),stone,.06)
 c=bpy.data.objects['houseboat • letters'].data.copy();c.body=word
 o=bpy.data.objects.new(word+' letters',c);s.collection.objects.link(o);o.parent=group;o.location=(0,-.065,0);o.rotation_euler.x=pi/2
 return group
# Bake the settled transforms before discarding the introduction's animation.
s.frame_set(162)
for o in s.objects:
 if o.animation_data:
  sc=o.scale.copy();rot=o.rotation_euler.copy();p=o.location.copy()
  o.animation_data_clear();o.scale=sc;o.rotation_euler=rot;o.location=p
ink=bpy.data.materials['Deep marine ink'];stone=bpy.data.materials['Nameplate • glazed warm stone']
cream=material('Warm porcelain',(.86,.70,.45));teal=material('Deep turquoise roof',(.035,.295,.28),.25)
navy=material('Midnight blue hull',(.028,.12,.185),.23);gold=material('Honey brass',(.65,.38,.105),.52)
glass=material('Cabin porthole glass',(.035,.22,.33),.24);roof=material('Fired clay roof',(.35,.095,.052))
pane=material('Cottage window',(.14,.17,.13),.1);door=material('Cottage door',(.10,.22,.185))
shared=material('Porcelain hull rubbing strake',(.72,.56,.27),.35)
cutterstripe=material('Cutter waterline',(.11,.31,.38),.26)
def tint_keys(m,keys):
 p=m.node_tree.nodes['Principled BSDF'].inputs['Base Color']
 for f,col in keys:p.default_value=(*col,1);p.keyframe_insert(data_path='default_value',frame=f)
B=237;end=495
# Houseboat follows the proportions and four portholes of the workshop model.
hb=empty('Houseboat ceramic model',None,(3.28,-.1,-.72));hb.rotation_euler=(.13,0,-.17)
hull('Houseboat hull',hb,2.35,.83,[(-.16,.79),(-.10,.91),(.09,1),(.14,1.02)],navy)
hull('Houseboat gunwale',hb,2.35,.83,[(.11,1.025),(.15,1.025),(.18,.995)],shared)
box('Houseboat cabin',hb,(-.10,0,.42),(1.56,.62,.54),cream,.055)
box('Houseboat roof',hb,(-.10,0,.735),(1.73,.78,.12),teal,.055)
for i,x in enumerate([-.64,-.28,.08,.44]):
 disc('Porthole brass '+str(i),hb,(x,-.325,.46),.117,.025,gold)
 disc('Porthole glass '+str(i),hb,(x,-.347,.46),.089,.021,glass)
scale(hb,[(1,.00001),(20,.00001),(44,1)])
tint_keys(glass,[(1,(.035,.22,.33)),(47,(.035,.22,.33)),(66,(.90,.34,.038)),(B+64,(.90,.34,.038)),(B+86,(.14,.19,.15))])
light_keys(glass,[(1,0),(47,0),(66,.87),(B+64,.87),(B+86,.18)])
# Dial keeps its housing, then loses its possible readings. The word home alone cannot define ticks.
g=bpy.data.objects['SPEED DIAL • independent teaching prop']
for o in g.children:
 if o.name.startswith(('Graduation','Numeral')) or o.name in ['Unit','Needle bearing']:
  scale(o,[(1,1),(111,1),(140,.00001)])
c=bpy.data.objects['Unit'].data.copy();c.body='home';h=bpy.data.objects.new('Uncalibrated face • home',c);s.collection.objects.link(h);h.parent=g;h.location=(0,-.16,0);h.rotation_euler.x=pi/2
scale(h,[(1,.00001),(137,.00001),(154,1)])
scale(g,[(1,1),(B-2,1),(B+22,.00001)])
# Cottage and cutter are referents. Neither changes the stored chart coordinates.
co=empty('Cottage ceramic model',None,(-2.24,-.10,-.38));co.rotation_euler=(.20,0,-.31)
box('Cottage foundation',co,(0,0,-.03),(1.94,1.05,.18),stone,.07)
box('Limestone walls',co,(0,0,.40),(1.71,.85,.80),cream,.045)
verts=[(x,y,z) for x in [-.98,.98] for y,z in [(-.60,.74),(0,1.26),(.60,.74)]]
mesh('Gabled roof',co,verts,[(0,1,2),(3,5,4),(3,4,1,0),(4,5,2,1),(5,3,0,2)],roof,.045)
box('Chimney',co,(.56,.09,1.14),(.21,.24,.51),cream,.024)
box('Chimney cap',co,(.56,.09,1.41),(.28,.31,.08),roof,.023)
box('Cottage door',co,(.42,-.437,.265),(.32,.05,.54),door,.018)
box('Front step',co,(.42,-.53,.015),(.48,.25,.095),stone,.025)
disc('Door latch',co,(.50,-.475,.26),.021,.018,gold)
for x in [-.53,-.08]:
 box('Window frame',co,(x,-.442,.44),(.33,.04,.43),stone,.02)
 box('Window pane',co,(x,-.470,.44),(.27,.026,.35),pane,.012)
 box('Window mullion',co,(x,-.494,.44),(.023,.018,.35),cream,.004)
 box('Window crossbar',co,(x,-.495,.44),(.27,.018,.023),cream,.004)
scale(co,[(1,.00001),(B+18,.00001),(B+42,1)])
ctag=tag('cottage',None,(-2.24,-.74,-.93));scale(ctag,[(1,.00001),(B+28,.00001),(B+47,1)])
tint_keys(pane,[(1,(.14,.17,.13)),(B+27,(.14,.17,.13)),(B+43,(.90,.34,.038)),(B+64,(.90,.34,.038)),(B+86,(.16,.19,.15))])
light_keys(pane,[(1,0),(B+27,0),(B+43,.87),(B+64,.87),(B+86,.18)])
cu=empty('Coastal cutter ceramic model',None,(1.46,-.15,1.69));cu.rotation_euler=(.14,0,-.21)
hull('Cutter patrol hull',cu,1.75,.56,[(-.14,.69),(-.06,.89),(.105,1),(.14,1.01)],navy)
hull('Cutter waterline rim',cu,1.75,.56,[(.09,1.015),(.13,1.025)],shared)
box('Cutter wheelhouse',cu,(-.1,0,.28),(.65,.41,.32),stone,.035)
box('Wheelhouse top',cu,(-.10,0,.463),(.77,.47,.07),cutterstripe,.028)
for x in [-.31,-.12,.07]:box('Bridge window',cu,(x,-.215,.305),(.145,.023,.107),ink,.01)
box('Cutter mast',cu,(-.31,.04,.58),(.028,.03,.24),gold,.008)
box('Mast crossarm',cu,(-.31,.04,.65),(.16,.028,.024),gold,.007)
scale(cu,[(1,.00001),(B+67,.00001),(B+89,1)])
# Paired hull accents and a final brief highlight on the single houseboat arrow.
light_keys(shared,[(1,0),(B+70,0),(B+86,.54),(B+111,.54),(B+130,0)])
p=bpy.data.materials['Houseboat • green enamel'].node_tree.nodes['Principled BSDF']
p.inputs['Emission Color'].default_value=(.24,.72,.38,1)
for f,v in [(1,0),(B+145,0),(B+161,.68),(B+180,.68),(B+207,0)]:
 p.inputs['Emission Strength'].default_value=v;p.inputs['Emission Strength'].keyframe_insert(data_path='default_value',frame=f)
s.frame_start=1;s.frame_end=end;s.render.fps=30;s.cycles.samples=32;s.render.filepath='//frames/';s.frame_set(1)
s.timeline_markers.new('46 • purpose and unit',frame=1);s.timeline_markers.new('47 • two relationships',frame=B+1)
s.timeline_markers.new('Hold on houseboat arrow',frame=B+166)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'Purpose-and-cottage.blend'))
