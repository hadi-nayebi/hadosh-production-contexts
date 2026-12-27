# R6 starts with coincident projected origins. Bring the near end of the approach
# into view while retaining a continuous gold line from the real common origin.
tail=point('House spread | tail',base)
path(tail,'location',[(0,base),(7.07,base),(7.54,house),(30.1,house),(36,base)])
# Orthogonal x/y offsets never change. The third coordinate has a zero mean.
tips={};centers={};member={i:k for k,v in spec['materials'].items() for i in v}
for j,k in enumerate(['wood','brick','stone']):
 ids=spec['materials'][k]
 centers[k]=sum((V(start['homes'][i]['tip'])-house for i in ids),V())/len(ids)+N*((j-1)*spec['height'])
assert sum(centers.values(),V()).length<.000002
exec((P/'bend07.py').read_text())
for i,item in enumerate(start['homes']):
 n=item['id'];g=member[i];focus=i in (0,2);at={0:8.56,2:9.59}.get(i,8.63)
 tip=tips[i]=point('Tip | '+n,V(item['tip']));p=V(item['tip']);delta=N*spec['height']*{'wood':-1,'brick':0,'stone':1}[g]
 off=.0 if focus else .13+.052*(spec["materials"][g].index(i)-1)
 path(tip,'location',[(0,p),(23.69+off,p),(25.26+off,p+delta)])
 parts=[ob(n+' | '+k) for k in ['rim','line','detail','gold']]
 c=homecolors[parts[0].name];tc={'wood':18.5,'brick':18.96,'stone':19.47}[g]
 ds=[(0,.000275,.00104,.003),(14,.000275,.00104,.003),(18,.00034,.00142,.0048),(25.55,.00034,.00142,.0048),(28,.00031,.00122,.0039),(32,.00045,.0018,.005),(36,.002,.005,.013)]
 display=point('Bundle | '+n,p)
 path(display,'location',[(0,p),(23.69+off,p),(25.26+off,p+delta),(25.86,p+delta),(28.52,gather(p+delta,g))])
 ar=arrow(n,tail,display,c,ds,[(0,.8),(8,.8),(at,.98 if focus else .022),(15.94,.98 if focus else .022),(17.9,.6),(tc-.22,.6),(tc+.17,.94),(30,.94),(33,.69),(36.35,.28),(38.5,0)],'House %02d'%i)
 for o in ar:tint(o,[(0,c),(tc-.24,c),(tc+.16,palette[g])])
 bend(n,*ar,display,g,ds)
 mount=point(n+' | building',V());mount.parent=tip;mat=Matrix(item['drawing']);mount.location=mat.translation-p;mount.rotation_mode='QUATERNION';mount.rotation_quaternion=mat.to_quaternion()
 h=mat.to_scale()[0]
 size(mount,[(0,h),(at-.42,h),(at+.1,h*1.12 if focus else h),(at+.6,h*1.05 if focus else h),(15.96,h*1.05 if focus else h),(17.2,h*.5)])
 for part in parts:
  color=homecolors[part.name];solid(part,(*color,1));part.parent=mount
  fade(part,[(0,1),(8,1),(at,1 if focus else .018),(15.82,1 if focus else .012),(16.68,0)])
 if focus:
  ghost=point('Previous | '+n,p)
  G._line('Material displacement '+n,ghost,tip,sc,group('03 • Coordinate guide'),(6,6,1),G._axis_material(),palette[g],[(F(23.86),0),(F(24.48),.61),(F(25.39),.45),(F(25.89),0)],pixels=1.55)
  arrow('Before | '+n,plane,ghost,c,[(22,.00019,.00102,.0032)],[(22.8,0),(23.22,.31),(25.1,.25),(25.7,0)])
# Two opposite projections of the same pair. Their drawings and names are distinct.
# The guides follow the moving facade, never the screen boundary.
def named(i,title,name,dy,c,a):
 p=Matrix(start['homes'][i]['drawing']).translation
 def near(t):
  x,y=screen(p,t);return (x,max(64,y+dy))
 label(title,name,near,32,c,a,15.82,enter=.4)
named(0,'Cabin','timber cabin',74,(.60,1,.87),8.96)
named(2,'Cottage','stone cottage',-174,(1,.75,.82),10.08)
for suffix,caption,pos,axis,at,dist in [('Area','FLOOR AREA',(1186,326),X,5.81,.080),('Age','AGE',(704,59),Y,6.98,.046)]:
 label(suffix,caption,pos,24,(.74,.98,.94),at,7.61,'Oswald')
 d=point('Read | '+suffix,house)
 path(d,'location',[(at-.59,house+N*.0005),(at+.25,house+axis*dist+N*.0005)])
 flash('Measure | '+suffix,d,(.67,1,.97),.00091,at-.36,.85)
# Dashed axis appears only on the spoken third number.
for sign in (-1,1):
 z=point('Material axis '+str(sign),house)
 path(z,'location',[(16.48,house+N*.00002*sign),(17.9,house+N*sign*.042)])
 G._line('Material ruler '+str(sign),plane,z,sc,group('03 • Coordinate guide'),(15,10,1),G._axis_material(),(.88,.89,.72),[(F(16.4),0),(F(17.42),.85),(F(29.4),.72),(F(30.85),0)],pixels=1.65)
label('Third number',"WHAT IT’S BUILT FROM",(640,61),23,ink,17.87,22.72,'Oswald')
exec((P/'localtags.py').read_text())
