"""Four small open arcs track the settled families as the camera orbits."""
def bracket(title,items,a,b):
 # Open arc in a plane through the hub. Its radius keeps it just outside
 # the visible tips at this lens. No line from a word to an object.
 times=sample(a,b,3)
 tracks=[[]for i in range(30)]
 for t in times:
  e,q,l,_=samples[idx(t)]
  angles=[]
  for k in items:
   x,y=screen(full(k,t),t)
   angles.append(math.atan2(360-y,x-640))
  angles=[angles[0]+math.remainder(x-angles[0],2*pi) for x in angles]
  radius=291*(e-base).length*36/(1280*l)
  for i,arr in enumerate(tracks):
   ang=interp(min(angles)-.089,max(angles)+.089,i/29)
   arr.append((F(t),(*(base+q@V((radius*cos(ang),radius*sin(ang),0))),1)))
 curve0=filament('Family bracket | '+title,[V(arr[0][1][:3])for arr in tracks],mix(ink,palette[items[0]],.48),.0059,'09 • Families')
 for j,tr in enumerate(tracks):
  vec(curve0.data,'splines[0].points[%d].co'%j,tr,'LINEAR')
  curve0.data.splines[0].points[j].radius=.2+.8*sin(pi*j/29)**.54
 fade(curve0,[(a,0),(a+.34,.84),(b-.38,.68),(b,0)])
 values(curve0.data,'bevel_factor_end',0,[(a,0),(a+.53,1)])
