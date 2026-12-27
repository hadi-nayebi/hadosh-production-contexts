for j,(i,spot) in enumerate([(0,14.60),(2,14.84)]):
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
 fade(surf,[(spot-.34,0),(spot,.69),(15.08,.73),(15.64,0)])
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

# Pin the same X and Y with two perpendicular guides in the actual plane.
p=anchors[0]
outline('Compare | one location',tips[0],ink,.0021,7.98,15.31)
aura('Compare | shared pin',tips[0],gold,.00286,7.98,15.28,.46)
# Join each isolated drawing to the very same coordinate, staying outside its silhouette.
for i,dx,dy in [(0,-32,25),(2,19,-54)]:
 lead=filament('Matching pair | '+str(i),[p+X*.000145*dx-Y*.000145*dy+N*.00042,p+N*.00042],ink,.000093)
 values(lead.data,'bevel_factor_end',0,[(7.88,.001),(8.60,1)])
 fade(lead,[(7.88,0),(8.56,.82),(14.87,.72),(15.19,0)])
for i,(axis,x,y,body,at) in enumerate([(Y,724,181,str(rows[0]['years'])+' years',9.16),(X,283,398,str(rows[0]['m2'])+' m²',10.97)]):
 end1=house+axis*(p-house).dot(axis)
 line=filament('Readout | '+body,[p+N*.00024,end1+N*.00024],(.93,.86,.62),.000095)
 values(line.data,'bevel_factor_end',0,[(at-.66,.001),(at+.07,1)])
 fade(line,[(at-.66,0),(at-.34,.79),(14.92,.76),(15.22,0)])
 pt=point('Readout | value '+body,end1)
 flash('Tap '+body,pt,ink,.00080,at+.06,.87)
 if i==0:
  step=filament('Reading the age scale',[end1+N*.00028,end1+Y*.0055+N*.00028,end1+Y*.0077+X*.0022+N*.00028],ink,.000088)
  fade(step,[(9.12,0),(9.49,.69),(14.87,.68),(15.19,0)])
 label('reading '+str(i),body,(x,y),27,ink,at+.22,15.17)
dot('Matched point',tips[0],milk,[(12,.0008),(12.95,.00167),(13.45,.00066),(14.1,.00101)],[(12,.0),(12.84,.91),(13.68,.60),(14.12,0)])
# Name the materials only after the audience has had time to answer.
for i,caption,pos,at in [(0,'timber cabin',(146,205),14.57),(2,'stone cottage',(308,78),14.82)]:
 label('Material in '+str(i),caption,pos,27,mix(palette[member[i]],milk,.32),at,15.53,enter=.09,leave=.24)
# Three color samples in the lower margin, followed by direct readouts on the map.
for g,x,at in [('wood',460,16.02),('brick',640,16.26),('stone',820,16.5)]:
 label('key '+g,g,(x,650),30,mix(palette[g],milk,.19),at,29.5)
for i in (0,2):
 g=member[i]
 def amount(t):
  u,v=screen(anchors[i]+N*xyz[i][2]*ease(t,*lift),t)
  return u-92,v+(-1 if i==2 else -9)
 label('estimate '+g,'$'+str(rows[i]['materials_usd_per_m2']),amount,30,mix(palette[g],milk,.23),24.65,29.25)
# A small mark at every priced endpoint. The paired tips receive the first pulse.
for i,tip in tips.items():
 m=member[i];a=25.1 if i in (0,2) else {'wood':26,'stone':26.4,'brick':26.2}[m]
 flash('Price | %02d'%i,tip,mix(palette[m],milk,.25),.00114,a,1.31)

# Follow the measured difference, once, on the word height.
climb=point('Height | from timber to stone',p)
path(climb,'location',[(27.16,p+N*xyz[0][2]),(28.32,p+N*xyz[2][2])])
flash('Height | value',climb,ink,.00108,27.44,1.23)
