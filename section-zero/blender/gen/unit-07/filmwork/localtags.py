# Verbal cues direct attention. The guides remain attached to the two selected tips.
for i,c,dx,dy in [(0,'wood',-101,25),(2,'stone',-88,-32)]:
 name=['timber cabin','stone cottage'][i//2]
 p=V(start['homes'][i]['tip']);d=N*spec['height']*(-1 if i==0 else 1)
 def loc(t):
  x,y=screen(p+d*ease(t,23.69,25.26),t)
  return x+dx,y+dy
 label(name+' turn',name,loc,23,mix(palette[c],ink,.35),17.32,26.05)
# Named representatives make the color coding legible even before the lift.
for c,i,x,y,a in [('wood',1,-76,6,18.55),('brick',9,65,6,18.99),('stone',11,75,-8,19.5)]:
 p=V(start['homes'][i]['tip']);off=.13+(i%4)*.052
 def loc(t):
  q=p+N*spec['height']*{'stone':1,'wood':-1,'brick':0}[c]*ease(t,23.69+off,25.26+off)
  u,v=screen(q,t);return (u+x,v+y)
 label('material '+c,c,loc,25,mix(palette[c],milk,.22),a,30.26)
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
  for l,r in ([(-31,-26),(23,27)] if i==0 else [(-30,-24),(18,23)]):
   stroke([(l,y),(r,y)])
   if i==2:
    x=l+(3 if y%4==0 else 5);stroke([(x,y),(x,y+5)])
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
