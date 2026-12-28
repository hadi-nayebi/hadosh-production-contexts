"""Shared raised map for Unit 8.

All geometry lives in the local map's own frame. Heights and bearings may
change between maps while the example-to-example displacement remains exact.
"""
from space10 import *
import grid_asset as ga

def bearing(name, group_name, parent, end, hue, radius, begin, finish, normal=Z, bend=.19, trail=None):
 """Outgoing bearing. The shared cone sits tangent to the last bit of curve.

 The incoming axis only affects the elbow at the hub. Its influence fades
 along the spoke, leaving the terminal point at the original word address.
 """
 end=V(end)
 length=end.length
 h=radius*10.95
 w=radius*3.78
 assert length>h and finish>begin,(name,length,h,begin,finish)
 control=norm(normal)*(length*bend)
 direction=norm(end-control)
 neck=end-direction*h
 # Unit 5's shaft/cone overlap closes the seam in an oblique view.
 contact=neck+direction*min(.25*h,2*radius)
 # Equidistant points make the bevel factor an arc-length fraction.
 # This also permits exact readback at any rendered sample.
 samples=80
 ps=[control*(2*t*(1-t))+contact*(t*t)
     for t in (i/(samples*3) for i in range(samples*3+1))]
 distances=[0.]
 for a,b in zip(ps,ps[1:]):
  distances.append(distances[-1]+(b-a).length)
 length=distances[-1]
 def distance_sample(d):
  i=max(0,min(len(ps)-2,bisect_right(distances,d)-1))
  u=(d-distances[i])/(distances[i+1]-distances[i])
  return interp(ps[i],ps[i+1],u)
 path=[distance_sample(i*length/samples) for i in range(samples+1)]
 path[-2]=contact-direction*(length/samples)
 shaft=arc(name+' · shaft',group_name,parent,path,hue,radius)
 head=item(name+' · head','Shared head',group_name,parent,neck,hue)
 quat(head,direction)
 shaft['target']=list(end)
 shaft['incoming']=list(norm(normal))
 shaft['bend']=float(bend)
 shaft['opening']=[frame(begin),frame(finish)]
 # Trim the native curve from the hub, then carry a cone along that
 # same path. The head grows over its first few pixels, as in Unit 5.
 # No moving camera constraints or Python callbacks are required at render.
 d=shaft.data
 d.bevel_factor_mapping_end='SEGMENTS'
 tangent=[norm(path[1]-path[0])]+[norm(b-a) for a,b in zip(path,path[2:])]+[direction]
 start,stop=shaft['opening']
 assert stop>start
 tail=(end-contact).length
 previous=None
 for f in range(start,stop+1):
  u=(f-start)/(stop-start)
  distance=ease(u)*(length+tail)
  scale=max(.0001,ease(distance/max(2*tail,.32*length)))
  phase=max(.0001,min(1.,(distance-tail*scale)/length))
  index=min(samples-1,int(phase*samples))
  k=phase*samples-index
  p=interp(path[index],path[index+1],k)
  v=norm(interp(tangent[index],tangent[index+1],k))
  d.bevel_factor_end=phase
  d.bevel_depth=radius*scale
  for prop in ('bevel_factor_end','bevel_depth'):
   d.keyframe_insert(data_path=prop,frame=f)
  head.location=p-v*((h-tail)*scale)
  head.scale=(w*scale,w*scale,h*scale)
  q=v.to_track_quat('Z','Y')
  if previous is not None and previous.dot(q)<0:q.negate()
  previous=q
  head.rotation_quaternion=q
  for prop in ('location','scale','rotation_quaternion'):
   head.keyframe_insert(data_path=prop,frame=f)
  if trail is not None:trail.append((f,p+v*(tail*scale)))
 return shaft,head

def lattice(name, group_name, parent, right, forward, extent, begin, finish, alpha=.46):
 """Local occurrence of the linked grid. Keep its native reveal, tapered
 ellipse, canonical material and camera-space width. Our parent supplies
 the orientation and motion of the local map on the globe.
 """
 assert extent>0 and finish>begin,(name,extent,begin,finish)
 linked=ga.link_asset()
 o=obj(name,bpy.data.meshes.new(name+' base'),group_name,parent)
 x=norm(right)
 z=norm(x.cross(V(forward)))
 assert z.length>.99
 o.rotation_quaternion=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
 o.scale=(extent/ga.og.EX,)*3
 o['grid_asset']=True
 o['env']='computer'
 o['grid_level']=float(alpha)
 o['grid_alpha']=0.
 o['grid_base_line']=ga.og.BASE_ALPHA['computer']['line']
 o['grid_base_principal']=ga.og.BASE_ALPHA['computer']['principal']
 md=o.modifiers.new(ga.MOD_WIDTH,'NODES')
 nt=linked[ga.GN_WIDTH]
 md.node_group=nt
 coll=linked[ga.COLL_GRID]
 for k,v in {'Grid':coll,'Camera':cam,'Lens':float(cam.data.lens),
             'Sensor':float(cam.data.sensor_width),'Res X':float(sc.render.resolution_x),
             'Floor px':ga.FLOOR_PX,'Material':coll.all_objects[0].active_material}.items():
  md[ga._ident(nt,k)]=v
 ga._driver(o,'modifiers["%s"]["%s"]'%(ga.MOD_WIDTH,ga._ident(nt,'Lens')),None,
            'lens',[('lens','SINGLE_PROP',('CAMERA',cam.data,'lens'))])
 ga._alpha_driver(o)
 o['grid_reveal']=0.
 ga._key_fc(o,'["grid_reveal"]',0,[(frame(begin),0.),(frame(finish),1.)],'LINEAR')
 return [o]

def grid_fade(o,pts):
 """Key the grid at source so the shared shader and color match."""
 props(o,'grid_alpha',[(t,o['grid_level']*level) for t,level in pts])
