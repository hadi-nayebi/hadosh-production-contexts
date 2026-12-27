"""Same two coordinates throughout. The third value is a material cost estimate."""
homes=B.spec(str(S),'homes')
rows=homes['rows']
mean,units=homes['mean'],homes['scale']
member={i:k for k,v in spec['materials'].items() for i in v}
ideas={k:V(p) for k,p in spec['illustration'].items()}
def values3(row):
 return tuple((row[key]-mean[i])*units[i] for i,key in enumerate(('m2','years','materials_usd_per_m2')))
xyz=[values3(r) for r in rows]
assert xyz[0][:2]==xyz[2][:2] and xyz[0][2]<xyz[2][2]
tail=point('House spread | tail',base)
path(tail,'location',[(0,base),(7.07,base),(7.54,house),(30.1,house),(36,base)])
exec((P/'bend07.py').read_text())
# The labels and the actual cones share these one-to-one anchors.
tips={};anchors={};lift=(22.87,25.26)
for i,item in enumerate(start['homes']):
 n=item['id'];g=member[i];focus=i in (0,2)
 assert g==rows[i]['material']
 x,y,z=xyz[i]
 p=house+X*x+Y*y
 assert (p-V(item['tip'])).length<.000002
 p=V(item['tip']);delta=N*z
 anchors[i]=p
 tip=tips[i]=point('Tip | '+n,p)
 for field,v in rows[i].items():tip[field]=v
 path(tip,'location',[(0,p),(lift[0],p),(lift[1],p+delta)])
 parts=[ob(n+' | '+k) for k in ['rim','line','detail','gold']]
 c=homecolors[parts[0].name]
 tc=14.59 if i==0 else (14.83 if i==2 else 15.37+.025*i)
 ds=[(0,.000275,.00104,.003),(14,.000275,.00104,.003),(18,.00034,.00142,.0048),(25.55,.00034,.00142,.0048),(28,.00031,.00122,.0039),(32,.00045,.0018,.005),(36,.002,.005,.013)]
 # The twins share the same tip and one footprint on the first two axes.
 vstart=.8
 vis=[(0,vstart),(7.67,vstart),(8.45,.97 if focus else .32),(14.91,.97 if focus else .33),(16.3,.98 if focus else .7),(23.36,.98 if focus else .7),(25.69,.99 if focus else .78),(26.78,.97),(28.95,.97),(33,.69),(36.35,.28),(38.5,0)]
 ar=arrow(n,tail,tip,c,ds,vis,'House %02d'%i)
 for o in ar:tint(o,[(0,c),(tc-.18,c),(tc+.08,palette[g])])
 bend(n,*ar,tip,g,ds)
 mount=point(n+' | building',V());mount.parent=tip;mat=Matrix(item['drawing']);mount.location=mat.translation-p;mount.rotation_mode='QUATERNION';mount.rotation_quaternion=mat.to_quaternion()
 h=mat.to_scale()[0]
 size(mount,[(0,h),(7.73,h),(8.47,h*1.09 if focus else h),(14.85,h*1.09 if focus else h),(15.8,h*.72)])
 for part in parts:
  color=homecolors[part.name];solid(part,(*color,1));part.parent=mount
  tint(part,[(0,color),(tc-.18,color),(tc+.07,mix(color,palette[g],.83))])
  fade(part,[(0,1),(7.74,1),(8.47,1 if focus else .30),(14.96,1 if focus else .32),(15.67,0)])
 if not focus:
  fixed=point('Footprint | '+n,p)
  G._line('Cost displacement '+n,fixed,tip,sc,group('03 • Coordinate guide'),(4,6,1),G._axis_material(),palette[g],[(F(23.08),0),(F(24.49),.47),(F(26.68),.30),(F(27.68),0)],pixels=1.52)
 if focus:
  ghost=point('Footprint | '+n,p)
  G._line('Cost displacement '+n,ghost,tip,sc,group('03 • Coordinate guide'),(6,6,1),G._axis_material(),palette[g],[(F(23.01),0),(F(23.68),.84),(F(28.86),.71),(F(29.27),0)],pixels=2.05)
  if i==0:
   arrow('Before | '+n,plane,ghost,c,[(22,.00019,.00089,.0025)],[(22.8,0),(23.22,.43),(28.34,.38),(29.1,0)])
   dot('Two homes | anchor',ghost,ink,[(22.8,.0008),(24,.00123),(28.5,.00123)],[(22.8,0),(24,.96),(28.4,.96),(29.1,0)])
# Floor area and age retain the same bearings as the map turns.
for suffix,caption,fixed,axis,at,dist in [('Area','FLOOR AREA',(1170,328),X,5.84,.078),('Age','AGE',(686,60),Y,7.02,.046)]:
 def xylabel(t):
  u,v=screen(house+axis*(.073 if suffix=='Area' else .052),t)
  w=hinge(t)
  return (interp(fixed[0],u+(40 if suffix=='Area' else 19),w),interp(fixed[1],v+(-14 if suffix=='Area' else -23),w))
 label(suffix,caption,xylabel,24,(.74,.98,.94),at,29.51,'Oswald')
 light=point('Read | '+suffix,house)
 path(light,'location',[(at-.59,house+N*.0005),(at+.25,house+axis*dist+N*.0005)])
 flash('Measure | '+suffix,light,(.67,1,.97),.00091,at-.36,.85)
# A numbered cost axis, its center aligned to the mean of all twelve values.
for sign in (-1,1):
 z=point('Price axis '+str(sign),house)
 path(z,'location',[(16.21,house+N*.00002*sign),(18.74,house+N*sign*.045)])
 G._line('Price ruler '+str(sign),plane,z,sc,group('03 • Coordinate guide'),(13,8,1),G._axis_material(),(.94,.86,.56),[(F(16.34),0),(F(18.71),.93),(F(29.33),.83),(F(30.55),0)],pixels=1.72)
label('Third number','ESTIMATED MATERIAL COST  ($/m²)',(640,54),26,ink,17.73,29.44,'Oswald')
exec((P/'localtags.py').read_text())
