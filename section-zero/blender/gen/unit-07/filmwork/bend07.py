"""The tip stays attached to the measured endpoint throughout the retreat."""
def animated_xyz(o,k,f):
 return V([curve(o,k,j).evaluate(f) for j in range(3)])
turns=[]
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
 # Save the early tangent key times before the shot clock is applied.
 early=[(1,base)]+[(f,animated_xyz(tail,'location',f))for f in range(F(.19),F(1.38)+1)]+[(F(29.70),house),(F(29.7667),house)]
 turns.append((head,mount,tangent,data,early))
def solve_turn(head,mount,tangent,data,early):
 # After editing the voice timing, solve the Bézier against the retimed
 # tail and actual cone dimensions on each output frame.
 anchors=[];tracks=[[],[],[],[]]
 for f in range(math.ceil(shot_frame(F(29.8))),math.ceil(shot_frame(F(38.5)))+1):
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
 vec(tangent,'location',[(shot_frame(f),p)for f,p in early]+anchors,'LINEAR')
 for src,track in zip(['[0].co','[0].handle_right','[1].handle_left','[1].co'],tracks):
  vec(data,'splines[0].bezier_points'+src,track,'LINEAR')
