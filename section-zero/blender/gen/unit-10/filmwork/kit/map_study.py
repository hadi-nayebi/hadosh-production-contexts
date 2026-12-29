"""Unit 10 study. Use one camera for the ride and the inside of the word sphere."""
from space10 import *
import word_sphere as ws
import bmesh
BASIS=Matrix(((0.,0.,-1.),(0.,1.,0.),(1.,0.,0.)))
amber=boost('#ffcf75',1.83); blue=boost('#95dbff',1.45)
ivory=boost('#fff0b8',1.78)
atlas='16 • A map of words'
tags='17 • Names on the map'
# Coordinates in the reference frame of the selected word. +X is boat.
# The starting pose is precisely the last sample of the straight ride.
rail_map=[
 (97.,1.13,640+.026*F/1.13,360+.089*F/1.13,pi/2,0.),
 (97.93,2.52,615.,406.,1.32,-.023),
 (99.28,15.32,607.,361.,.438,-.064),
 (100.1,21.35,610.,357.,.187,-.067),
 (101.72,23.94,592.,363.,-.041,-.056),
 (102.98,46.,394.,461.,-.185,-.045),
 (104.52,70.7,300.,445.,-.214,-.018),
 (106.85,76.,312.,407.,-.125,.043),
 (108.84,132.2,529.,371.,.018,.103),
 (110.76,137.5,577.,359.,.181,.036),
 (112.92,138.1,606.,357.,.301,-.047),
 (115.,138.85,622.,356.,.198,-.094),
 (116.,139.1,622.,356.,.164,-.089)]
rail_curve=[(t,math.log(d),x,y,yaw,pitch)for t,d,x,y,yaw,pitch in rail_map]
def pose(t):
 z,x,y,yaw,pitch=pchip(rail_curve,t)
 q=rot('Y',yaw)@rot('X',pitch)
 return Q@BASIS@q@V(((640-x)/F,(y-360)/F,1))*math.exp(z), Q@BASIS@q
def lamp(par,name,loc,r,env,use=amber):
 for i,(m,a) in enumerate(((1,1),(1.36,.33),(1.95,.14),(2.91,.048))):
  o=dot('Point | '+name+str(i),atlas,par,loc,use if i else ivory,r*m)
  size(o,[(t,r*m*min(1,d/83.)) for t,d,*_ in rail_map])
  exposed(o,[(t,k*a) for t,k in env])
def skin(par):
 b=bmesh.new()
 bmesh.ops.create_uvsphere(b,u_segments=112,v_segments=64,radius=L)
 m=bpy.data.meshes.new('One radius from the common origin')
 b.to_mesh(m);b.free()
 for f in m.polygons:f.use_smooth=True
 mat=bpy.data.materials.new('Word sphere | Rim');mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 new,ln=nt.nodes.new,nt.links.new
 lw=new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
 rr=new('ShaderNodeValToRGB');r=rr.color_ramp
 r.elements[0].color=(.002,.013,.022,1.)
 r.elements[1].color=(.14,.49,.64,1.)
 r.elements.new(.64).color=(.004,.033,.047,1.)
 r.elements.new(.924).color=(.019,.092,.135,1.)
 ln(lw.outputs['Facing'],rr.inputs[0])
 em=new('ShaderNodeEmission');ln(rr.outputs[0],em.inputs[0])
 mix=new('ShaderNodeMixShader')
 ln(new('ShaderNodeObjectInfo').outputs['Alpha'],mix.inputs[0])
 ln(new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
 ln(em.outputs[0],mix.inputs[2]);ln(mix.outputs[0],new('ShaderNodeOutputMaterial').inputs[0])
 m.materials.append(mat)
 body=obj('All the words at the surface',m,atlas,par)
 exposed(body,[(107.25,0),(108.93,.35),(111.37,.31),(113.,.21),(115.,.235)])
def create():
 parent=anchor('Outside • shared origin',zero,atlas,road)
 parent.rotation_quaternion=BASIS.to_quaternion()
 g=ws.solve(S/'words.json',L)
 ws.validate(g)
 (S/'sphere.json').write_text(json.dumps(g,ensure_ascii=False,indent=1)+'\n')
 n=g['nodes']
 main=ws.route(g,'boat')
 house=ws.route(g,'house')
 assert len(set(main)&set(house))==4
 assert abs(g['radius']-L)<1e-5
 tree=ws.build(g,parent=parent,name='Word Sphere')
 assert set(tree.route('boat'))==set(main)|{ws.BOAT_LOCAL}
 elements=list(tree.elements())
 print('MAP • elements',len(elements),'objects',len(sc.objects),flush=True)
 # The shared branches, boat and house are native parts of the same model.
 # They are lit in place. No replacement spline or second copy of the path.
 source={'origin':97.,main[1]:98.22,main[2]:101.93,main[3]:102.5,ws.BOAT_LOCAL:102.98,main[4]:103.46,house[-1]:104.46}
 for k,o in elements:
  if k=='origin':o.hide_render=True;continue
  lev=n[k]['level'];leaf=(lev==5);primary=k in main or k==ws.BOAT_LOCAL
  rgba=tuple(o.color);rgb=rgba[:3]
  if primary:
   t0=source[k]
   q=ivory[:3] if lev>1 else amber[:3]
   rampkeys=[(t0,0),(t0+.6,1),(106.05,1),(108.38,.61),(110.12,.51),(110.73+.26*lev,1.3),(112.15+.25*lev,1.24),(114.22,1.)]
  elif k==house[-1]:
   q=mint[:3];rampkeys=[(104.38,0),(105.25,1),(106.46,1),(108.11,.28),(110.24,.13),(114.6,.30)]
  else:
   q=rgb
   start={1:98.46,2:102.74,3:104.12,4:105.5,5:106.42}[lev]+(int(hashlib.sha256(k.encode()).hexdigest()[:3],16)%73)*.009
   depth=float(n[k]['xyz'][2])/L
   peak=(1. if lev==1 else .28 if lev<5 else .66)*(.80-.27*depth)
   rampkeys=[(start,0),(start+.83,peak),(108.32+.12*lev,peak),(109.94,peak*1.14),(111.44,peak*.25),(113.83,peak*.24),(115.,peak*.73)]
   if lev>1 and start+.83<106.65:rampkeys.insert(2,(106.79,peak*.65))
  # Use object colour, with opaque lines at the widest view. A larger
  # background radius remains visible when a selected branch is isolated.
  vis(o,[(rampkeys[0][0],116.5)])
  if primary or k==house[-1]:
   for t,v in rampkeys:key(o,'color',t,(*[c*min(1.5,v) for c in q],min(1.,v*3)))
  else:
   for t,v in rampkeys:
    alpha=min(1.,v*3.8)
    if lev<5:
     alpha=min(alpha,.34 if t<107.8 else .67)
     if lev==1:alpha=min(v*2.6,.94 if t<101.9 else .58)
    key(o,'color',t,(*[c*v*(1.4 if lev==5 else 1.08) for c in q],alpha))
  if o.type=='CURVE':
   r=o.data.bevel_depth
   if primary or k==house[-1]:
    target={1:.184,2:.176,3:.166,4:.16,5:.154}[lev]
    r0=max(1e-6,ws.width(g,k))
    scale0=target/r0
    for t,dist,*_ in rail_map:
     key(o.data,'bevel_depth',t,r*scale0*min(1.55,dist/65))
   elif lev in (2,3,4):
    o.data.bevel_depth*=.71
   elif lev==1:
    for t,x in [(98.,.034),(101.,.093),(105.,.32),(109.,.59)]:key(o.data,'bevel_depth',t,r*x)
  elif leaf and (primary or k==house[-1]):
   o.scale.x*=1.86;o.scale.y*=1.86
 for ident in n['origin']['children']:
  u=V(n[ident]['direction']);a=V(n[ident]['xyz']);h=.403
  o=item('Grammar pointer | '+ident,'Shared head',atlas,parent,a-u*h,ws.rgb(ws.ROLE[n[ident]['trunk']][2],1.68))
  quat(o,u);o.scale=(.144,.144,h)
  exposed(o,fade(99.27,99.84,101.86,102.53))
 lamp(parent,'center',zero,.96,[(97.1,0),(97.93,1)])
 for k in main[1:4]:
  lamp(parent,n[k]['label'],V(n[k]['xyz']),.49,[(source[k]+.25,0),(source[k]+1.,1),(107.,1),(109.,.64),(111.76,1)])
 lamp(parent,'boats',V(g['boat_landmark']),.34,[(103.4,0),(104.5,1),(107.,1),(108.7,.3),(112.6,.82)])
 def tag(k,label,shift,px,start,end,c=pale):
  name=label+'-'+str(start)
  title('Tree • '+name,label,parent,V(n[k]['xyz']),start,start+.45,end-.41,end,shift,tags,c,px)
  o=bpy.data.objects['Shade | Tree • '+name];o.data=o.data.copy();o.data.offset=.062
  # Pull optical labels clear of the most forward branch, preserving projection.
  tag_object=bpy.data.objects['Tag | Tree • '+name]
  for f in range(frame(start)-1,frame(end)+2,2):
   location,q=pose((f-1)/30)
   eye=BASIS.transposed()@Q.transposed()@location
   kf(tag_object,'location',f,eye*.64+V(n[k]['xyz'])*.36)
 tag(main[1],'nouns',(16,44),51,99.89,102.02,ivory)
 tag('grammar:verbs','verbs',(39,-31),48,100.16,102.15,blue)
 tag('grammar:adjectives','adjectives',(-3,51),48,100.27,102.19,mint)
 tag(main[1],'nouns',(-73,43),46,102.52,107.3)
 tag(main[2],'idea',(2,54),46,102.95,107.73)
 tag(main[3],'invention',(17,-69),46,103.41,107.03)
 tag(main[4],'boat',(75,8),52,104.,116.,ivory)
 tag(house[-1],'house',(79,-5),49,104.99,110.8,mint)
 # A restrained radial comparison uses the true center and the very same tip.
 for i in range(23):
  a=i/23.;b=(i+.57)/23.; t0=111.9+1.17*a
  o=stick('Radial | %02d'%i,atlas,parent,X*L*a,X*L*b,blue,.077)
  exposed(o,[(t0,0),(t0+.29,.99),(114.6,.96),(115.61,.53)])
 skin(parent)
 return tree
