# Verbal cues direct attention. The guides remain attached to the two selected tips.
for i,c,dx,dy in [(0,'wood',-101,25),(2,'stone',-88,-32)]:
 name=['timber cabin','stone cottage'][i//2]
 p=V(start['homes'][i]['tip']);d=N*spec['height']*(-1 if i==0 else 1)
 def loc(t):
  x,y=screen(p+d*ease(t,23.69,25.26),t)
  return x+dx,y+dy
 label(name+' turn',name,loc,23,mix(palette[c],ink,.35),17.32,26.05)
# Named representatives make the color coding legible even before the lift.
for c,i,x,y,a in [('wood',1,-85,-6,18.55),('brick',9,87,25,18.99),('stone',11,87,0,19.5)]:
 p=V(start['homes'][i]['tip']);off=.13+(spec["materials"][c].index(i)-1)*.052
 def loc(t):
  q=p+N*spec['height']*{'stone':1,'wood':-1,'brick':0}[c]*ease(t,23.69+off,25.26+off)
  progress=ease(t,25.86,28.52)
  u,v=screen(q.lerp(gather(q,c),progress),t)
  dx,dy=dict(wood=(-104,13),brick=(85,25),stone=(112,-25))[c]
  return (u+interp(x,dx,progress),v+interp(y,dy,progress))
 label('material '+c,c,loc,28,mix(palette[c],milk,.22),a,30.26)
for j,(i,spot) in enumerate([(0,8.77),(2,9.79)]):
 n='Home %02d'%i
 mount=ob(n+' | building')
 # Shallow timber courses and individual masonry joints on the original facades.
 data=bpy.data.curves.new(n+' • surface','CURVE');data.dimensions='3D';data.bevel_depth=.81;data.bevel_resolution=1
 data.materials.append(ob('Mean • shaft').active_material)
 surf=add(bpy.data.objects.new(n+' | surface',data),'02 • Fleet')
 solid(surf,(*((.98,.53,.18)if i==0 else (.63,.79,.94)),1));surf.parent=mount
 def stroke(points):
  sp=data.splines.new('POLY');sp.points.add(len(points)-1)
  for v,(x,y) in zip(sp.points,points):v.co=(x,y,3,1)
 for y in [7,13,19,25]:
  for l,r in ([(-30,-24),(-12,-6),(7,12),(24,29)] if i==0 else [(-30,-24),(-13,-7),(6,12),(21,26)]):
   stroke([(l,y),(r,y)])
   if i==2:
    x=l+(3 if y%4==1 else 5);stroke([(x,y),(x,y+5)])
 fade(surf,[(spot-.34,0),(spot,.69),(15.8,.69),(16.87,0)])
 dot('Look | '+n,tips[i],ink,[(spot-.4,.0009),(spot,.0016),(spot+.38,.0011),(10.74,.0011),(11.13,.00145),(11.6,.001)],[(spot-.4,0),(spot,.83),(spot+.43,0),(10.8,0),(11.1,.72),(11.7,0)])
# Two quiet glints at the inherited end-on gold point.
dot('Local average',plane,gold,[(0,.0007),(1.72,.00143),(2.25,.00095),(3.18,.00133),(4,.00098),(15.2,.00098),(18,.00125),(29,.00125),(34,.005)],[(0,0),(1.5,1),(34,1),(37,0)])
for i in range(3):
 dot('Near glow '+str(i),plane,gold,[(0,.001),(1.68,.0019+.0007*i),(2.4,.001),(3.2,.0025+.0008*i),(4.6,.001)],[(0,0),(1.69,.16/(1+i)),(2.5,0),(3.21,.12/(1+i)),(4.65,0)])
for i,item in enumerate(start['homes']):
 p=V(item['tip'])
 at=2.84+.41*((i*7)%12)/11
 sweep=point('Local trace %02d'%i,house)
 motionpath=[(at,house),(at+1.31,p)]
 path(sweep,'location',motionpath)
 tint0=mix(homecolors[item['id']+' | rim'],ink,.31)
 dot('Spread %02d'%i,sweep,tint0,[(at,.00012),(at+.59,.00051),(at+1.08,.00061),(at+1.39,.00122),(at+1.78,.00094)],[(at,0),(at+.38,.73),(at+1.31,.83),(at+1.78,0)])

# Registration rings encircle the actual two tips throughout the spoken comparison.
for i,c,a in [(0,(.49,1,.8),8.27),(2,(1,.56,.69),9.3)]:
 j='Home %02d'%i
 outline('Compare | '+j,tips[i],c,.00196,a,16.01)
 aura('Pin halo | '+j,tips[i],c,.00242,a,16.12,.33)
# Project onto each coordinate on its spoken comparison. The two small offsets
# remain visible. Both marks retire before we hinge the map.
p0,p2=[V(start['homes'][i]['tip']) for i in (0,2)]
corner=p0+X*(p2-p0).dot(X)
for j,(p,q,axis,c,a) in enumerate([(p0,corner,Y,(.76,1,.96),11.36),(corner,p2,X,(1,.79,.68),11.97)]):
 l=filament('Compare component '+str(j),[p+N*.00031,q+N*.00031],c,.000055)
 fade(l,[(a,0),(a+.21,.86),(13.1,.51),(13.72,0)])
 values(l.data,'bevel_factor_end',0,[(a,.0),(a+.30,1.)])
