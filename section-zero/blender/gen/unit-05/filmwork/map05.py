"""Reversible local bends and identification marks for the two views of print 02."""
from fleet import *

def make_bend(k,tip,rgba,mat,local):
 rise,land=spec['bend'];out,straight=spec['straighten']
 v=(tip-O).normalized();u=(tip-FAR).normalized()
 gap=.0041
 cu=bpy.data.curves.new('Bend | '+k,'CURVE');cu.dimensions='3D';cu.resolution_u=22;cu.bevel_depth=.00029;cu.bevel_resolution=2;cu.use_fill_caps=True
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(3)
 # At the two boundaries this spline is exactly the original straight shaft.
 # At the apex there is one round corner, tangent to the shared run and local ray.
 for j,(dst,tan,h0,h1) in enumerate([(FAR,d4,0.,.24),(O-gap*d4,d4,.24,.667*gap),(O+gap*v,v,.667*gap,.002),(tip-.0029*v,v,.002,0.)]):
  b=sp.bezier_points[j];b.handle_left_type=b.handle_right_type='FREE'
  src=(FAR,tip-u*(tip-O).length-u*gap,tip-u*(tip-O).length+u*gap,tip-.0029*u)[j]
  for key,w in [('co',0),('handle_left',-h0),('handle_right',h1)]:
   for frame,p,axis in [(rise,src,u),(land,dst,tan),(out,dst,tan),(straight,src,u)]:
    setattr(b,key,p-O+w*axis);b.keyframe_insert(data_path=key,frame=frame)
 for fc in cu.animation_data.action.fcurves:
  for p in fc.keyframe_points:
   p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
 obj=add(bpy.data.objects.new(cu.name,cu),'06 • Local bends');obj.parent=local;obj.data.materials.append(mat);obj.color=rgba
 visible(obj,[(rise+1,straight-1)])
def callouts(tips,cam):
 mat=G._axis_material();font=ob('Tag | houseboat • lettering').data.font
 for k,(x,y) in spec['callouts'].items():
  cu=bpy.data.curves.new('Identity | '+k,'FONT')
  cu.font=font;cu.align_x='CENTER';cu.align_y='CENTER';cu.body=k;cu.size=1
  tag=add(bpy.data.objects.new('Identity | '+k,cu),'04 • Lettering')
  tag.data.materials.append(mat);tag.parent=cam
  d=.152;px=d/1244.444
  tag.location=((x-640)*px,(360-y)*px,-d)
  tag.scale=(px*40,)*3
  tag.color=(1,.86,.58,1) if k in ('speedboat','houseboat','cutter','trireme') else (.79,.92,.95,1)
  bpy.context.view_layer.update()
  stop=empty('Label endpoint | '+k);stop.parent=cam
  stop.location=tag.location.copy()
  stop.location.x+=(-1 if x>640 else 1)*(.5*tag.dimensions.x+6*px)
  if k=='houseboat':
   stop.location.x=tag.location.x+.33*tag.dimensions.x;stop.location.y+=18*px
  leader=add(ob('Shaft | '+k).copy(),'04 • Lettering')
  solid(leader,tuple(tag.color));leader.name='Label leader | '+k
  leader.parent=tips[k];follow(leader,stop);length(leader,tips[k],stop)
  leader.scale.x=leader.scale.y=.000095
  offset=0 if k in ('speedboat','houseboat','cutter') else spec['fleet'].index(k)
  for o,a in ((tag,1),(leader,.77)):
   alpha(o,[(690+offset,0),(716+offset,a),(780,a),(810,0),(3135+offset,0),(3160+offset,a),(3214,a),(3235,0)])
   visible(o,[(691+offset,809),(3136+offset,3234)])
