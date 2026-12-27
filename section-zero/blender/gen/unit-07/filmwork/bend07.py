"""A layout for reading twelve tips, followed by the single bend toward house.
The local grid basis and the measured Tip objects are inherited from Unit 6.
Bundle objects are movable marks in the diagram, all on their material planes.
"""
fan=B.spec(str(S),'fans')
slots={}
for g,order in fan['order'].items():
 assert set(order)==set(spec['materials'][g]) and len(order)==4
 for i in order:
  x,y=fan['local_xy'][i]
  slots[i]=house+X*x+Y*y+N*(spec['height']*fan['levels'][g])
assert len(slots)==12 and (sum(slots.values(),V())/12-house).length<.000002

def gather(i,p,t):
 # In-plane counter-motions route brick around the crossing from wood.
 # Balanced pairs preserve the mean and never change the material height.
 u=ease(t,fan['gather_start'],fan['gather_end'])
 side={3:-1,4:-1,7:1,9:1}.get(i,0)
 across=(X*.5+Y*math.sqrt(.75))*fan['turn_clearance']*side
 shown=p.lerp(slots[i],u)+across*(4*u*(1-u))
 # Once the camera leaves, show the measured bearings for the small steps.
 # Keep the original grouping's exact centroid and retain individual offsets.
 target=house+centers[member[i]]
 back=target.lerp(p,.14)
 return shown.lerp(back,ease(t,fan['return_start'],fan['return_end']))

def display_path(o,i,p,d,offset):
 a,b=23.69+offset,25.26+offset
 # Sample locally. Holding at the end of the split keeps the diagram still
 # long enough for the audience to read all three groups before pullback.
 times=range(F(23.58),F(fan['return_end'])+1)
 points=[(0,p)]
 for f in times:
  t=time(f)
  v=p+d*ease(t,a,b)
  points.append((t,gather(i,v,t) if t>=fan['gather_start'] else v))
 path(o,'location',points,'LINEAR')
def animated_xyz(o,k,f):
 return V([curve(o,k,j).evaluate(f) for j in range(3)])
def bend(n,head,straight,mount,g,ds):
 # During pullback, keep a straight approach to the neighborhood, then
 # use one cubic turn. Solve its last tangent at the arrowhead's neck.
 c=palette[g]
 data=bpy.data.curves.new('Bend | '+n,'CURVE');data.dimensions='3D'
 data.resolution_u=40;data.bevel_resolution=1;data.bevel_depth=.00034
 data.materials.append(ob('Mean • shaft').active_material)
 branches=data.splines.new('BEZIER');branches.bezier_points.add(1)
 for pt in branches.bezier_points:pt.handle_left_type='FREE';pt.handle_right_type='FREE'
 branch=add(bpy.data.objects.new(n+' | approach',data),'02 • Fleet')
 solid(branch,(*c,1))
 fade(branch,[(29.8,.94),(30,.94),(33,.69),(36.35,.28),(38.5,0)])
 # Keep the head and shaft as one articulated drawing.
 tangent=point(n+' | tangent',house)
 head.constraints[0].target=tangent
 for prop in ['hide_render','hide_viewport']:
  keys(straight,prop,0,[(0,1),(1,0),(F(29.8),1)],'CONSTANT')
 values(data,'bevel_depth',0,[(t,d)for t,d,r,l in ds])
 anchors=[];tracks=[[],[],[],[]]
 for f in range(F(29.8),F(38.5)+1):
  start=animated_xyz(tail,'location',f);apex=animated_xyz(mount,'location',f)
  dz=house-start;off=apex-house
  # Drive curvature from the measured retreat, with an asymptotic local tangent.
  local=dz/(1+dz.length/.083)
  v=(off+local).normalized()
  anchors.append((f,apex-v*.041))
  end0=apex-v*curve(head,'scale',2).evaluate(f)
  u=ease(dz.length,0,.13)
  a=start.lerp(end0,.33).lerp(start+dz*.62,u)
  b=end0-v*interp((end0-start).length*.33,min(.072,(end0-start).length*.43),u)
  for arr,xyz in zip(tracks,(start,a,b,end0)):arr.append((f,xyz))
 # The straight section uses the exact inherited hub. Only retarget the head
 # once the tail begins receding. Matching curves eliminate a hand-off jump.
 path(tangent,'location',[(0,base)]+[(time(f),animated_xyz(tail,"location",f))for f in range(F(7.0),F(7.7)+1)]+[(29.70,house),(29.7667,house)]+[(time(f),p)for f,p in anchors], "LINEAR")
 for src,track in zip(['[0].co','[0].handle_right','[1].handle_left','[1].co'],tracks):
  vec(data,'splines[0].bezier_points'+src,track,'LINEAR')
