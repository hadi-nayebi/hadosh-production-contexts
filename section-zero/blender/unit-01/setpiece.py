import bpy, os, random
import studio as h
from studio import box,ball,cyl,curve,key,rad,pi,sin,cos,empty,color,emit,mat,Vector
def wood():
 m=mat('Bench | planed cherry','#bb7546')
 n=m.node_tree.nodes;l=m.node_tree.links.new
 coord=n.new('ShaderNodeTexCoord');coord.location=(-1300,100)
 scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.location=(-1120,80);scale.inputs[1].default_value=(.73,6.8,8)
 l(coord.outputs['Object'],scale.inputs[0])
 tex=n.new('ShaderNodeTexNoise');tex.location=(-915,140);tex.inputs['Scale'].default_value=1.5;tex.inputs['Detail'].default_value=2.45;tex.inputs['Roughness'].default_value=.52;tex.inputs['Distortion'].default_value=.52;l(scale.outputs[0],tex.inputs[0])
 r=n.new('ShaderNodeValToRGB');r.location=(-640,140)
 r.color_ramp.elements[0].position=.19;r.color_ramp.elements[0].color=color('#91512f');r.color_ramp.elements[1].position=.79;r.color_ramp.elements[1].color=color('#c68b5c')
 r.color_ramp.elements.new(.39).color=color('#a56542');r.color_ramp.elements.new(.52).color=color('#b7764c')
 l(tex.outputs[0],r.inputs[0])
 for k in ['Body','Bounce']:l(r.outputs[0],n[k].inputs[0])
 return m
def furniture():
 h.coll('02  •  Cherry workbench')
 w=wood()
 ed=mat('Edge | fruit wood','#774028')
 line=mat('Inlay | honey','#E3B072')
 seam=mat('Bench seams','#763e26')
 box('Cherry | hardwood bench surface',(0,0,-.135),(11.78,7.18,.27),w,.10)
 box('Cherry | apron',(0,0,-.36),(11.35,6.96,.25),ed,.05)
 box('Cherry | brass inlay',(0,0,-.272),(11.38,6.98,.036),line,.01)
 for i in range(-2,3):
  box('Fitted planks',(0,i*1.38+.12,.001),(11.59,.009,.002),seam)
 for x in (-5.57,5.57):
  for y in (-3.25,3.25):
   cyl('Mortise | endcap',(x,y,.002),.055,.005,ed)
   cyl('Mortise | plug',(x,y,.004),.035,.006,w)
 h.coll('03  •  Brush jar')
 jar=empty('Brush pot',(-4.79,1.72,0))
 ink=mat('Pot | blue glaze','#285560');stone=mat('Pot | stoneware','#D8AC76');gold=mat('Brass','#D4984B');ferr=mat('Bronze','#855636');dark=mat('Unlit','#432D27')
 o=ball('Glazed belly',(0,0,.38),.445,ink,jar);o.scale=(1,1,.94)
 cyl('Glazed foot',(0,0,.055),.29,.11,stone,jar,bevel=.03)
 cyl('Rim',(0,0,.768),.292,.192,ink,jar,bevel=.024)
 cyl('Rim | slip',(0,0,.85),.306,.046,stone,jar,bevel=.012)
 cyl('Interior',(0,0,.875),.26,.003,dark,jar)
 rng=random.Random(115)
 for i in range(9):
  a=i*2.4;t=rng.uniform(.06,.44);b=empty('Brush '+str(i),(0,0,.53),jar);b.rotation_euler=(t*cos(a),t*sin(a),0)
  d=rng.uniform(.83,1.42)
  cyl('Handle',(0,0,d*.5),.029,d,[ed,line,ferr][i%3],b)
  cyl('Ferrule',(0,0,d),.041,.2,gold,b,bevel=.008)
  o=ball('Sable',(0,0,d+.178),.064,dark,b);o.scale=(1,1,2.15)
 cyl('Ink dish',(-4.41,.88,.071),.302,.142,stone,bevel=.041)
 cyl('Ink dish | inside',(-4.41,.88,.145),.253,.006,ink)
def tray():
 h.coll('10  •  B008   /   Ceramic tray')
 t=empty('B008 | Tray • drop',(.10,-.66,0))
 glaze=mat('Porcelain','#f0e3c7');side=mat('Jade','#226A6A');pin=mat('Satin gold','#db9949');warm=mat('Slip','#d1b690')
 def corners(w,d,r,z):
  return [(sx*(w/2-r)+r*cos(u),sy*(d/2-r)+r*sin(u),z) for sx,sy,start in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)] for u in [(start+j/9)*pi/2 for j in range(10)]]
 vs=[];fs=[];ids=[]
 profile=[(0,.08,0),(.015,.024,0),(.08,0,0),(.16,.0,0),(.195,.018,0),(.199,.045,1),(.194,.085,1),(.19,.105,2),(.178,.14,0),(.145,.19,0),(.11,.24,0),(.086,.33,3),(.084,.35,0),(.082,.39,0)]
 for i,(z,b,k) in enumerate(profile):
  pts=corners(4.34-b,3.02-b,max(.09,.26-b/3),z)
  N=len(pts)
  if i:
   for j in range(N):
    a=(i-1)*N+j;c=(i-1)*N+(j+1)%N;fs.append((a,c,c+N,a+N));ids.append(k)
  vs.extend(pts)
 fs.append(tuple(range(len(vs)-N,len(vs))));ids.append(0)
 fs.append(tuple(reversed(range(N))));ids.append(1)
 o=h.mesh('B008 | Tray • fluted stoneware',vs,fs,(0,0,0),glaze,t)
 for m in (side,pin,warm):o.data.materials.append(m)
 for p,k in zip(o.data.polygons,ids):p.material_index=k;p.use_smooth=(len(p.vertices)==4)
 return t
