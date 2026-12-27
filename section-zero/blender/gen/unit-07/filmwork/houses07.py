"""Map an illustrative sense of each word, then reveal one additional association."""
from bisect import bisect_right
def D5(at):
 pairs=revision["design_seconds"]
 i=max(0,min(len(pairs)-2,bisect_right([f for t,f in pairs],at)-1))
 (a,b),(c,d)=pairs[i:i+2]
 return (a+(c-a)*(at-b)/(d-b))
def ts(at):return D5(at+16.)
def Q5(seq):return [(ts(t),*values)for t,*values in seq]
def tag5(n,word,xy,c,a,b,face="Lora",h=26,enter=.39,leave=.36):
 a0,b0=ts(a),ts(b)
 return label(n,word,xy,h,c,a0,b0,face,a0-ts(a-enter),b0-ts(b-leave))
homes=B.spec(str(S),'homes')
rows=homes['rows']; mean,units=homes['mean'],homes['scale']
ideas={k:V(p) for k,p in spec['illustration'].items()}
def values3(row):
 return tuple((row[key]-mean[i])*units[i] for i,key in enumerate(homes['axes']))
xyz=[values3(r) for r in rows]
assert xyz[0][:2]==xyz[2][:2] and xyz[0][2]>xyz[2][2]
assert [r['word']for r in rows]==[i['word'] for i in start['homes']]==list(dwellings05.WORDS)
tail=point('House spread | tail',base)
path(tail,'location',[(0,base),(7.07,base),(7.54,house),(30.1,house),(36,base)])
exec((P/'bend07.py').read_text())
tips={};anchors={}; mounts={};positions={};inks={};lift=(22.87,25.26)
# The three highlighted words retain their own colors in both views.
for i,item in enumerate(start['homes']):
 n=item['id'];word=rows[i]['word'];g='word '+word;focus=i in (0,2)
 x,y,z=xyz[i]
 p=house+X*x+Y*y
 assert (p-V(item['tip'])).length<.000002
 p=V(item['tip']);delta=N*z
 anchors[i]=p
 tip=tips[i]=point('Tip | '+n,p)
 for field,v in rows[i].items():tip[field]=v
 path(tip,'location',[(0,p),(lift[0],p),(lift[1],p+delta)])
 parts=[ob(n+' | '+k) for k in ['rim','line','detail','gold']]
 c=homecolors[parts[0].name];c=tuple(c[:3])
 palette[g]=c;inks[i]=mix(c,ink,.25)
 ds=[(0,.000275,.00104,.003),(14,.000275,.00104,.003),(18,.00034,.00142,.0048),(25.55,.00034,.00142,.0048),(28,.00031,.00122,.0039),(32,.00045,.0018,.005),(33,.00046,.0021,.006),(36,.002,.005,.013)]
 # Revisit the earlier word map, then let the rays emerge from houseness.
 op=[(0,.8),(D5(.52),.80),(D5(1.62),0),(D5(30.41),0),(D5(30.86),.84)]
 first=.84
 active=1 if i in (0,2) else .22
 vis=op+Q5([(15.22,.83),(15.9,1 if i in (3,8) else .46),(17.22,1 if i in (3,8) else .46),
   (18.2,1 if i in (1,11) else .48),(22.92,1 if i in (1,11) else .48),(23.88,active),(32.9,active),
   (33.63,1 if i==0 else (.59 if i==2 else .23)),(35.18,.92 if focus else .42),(39.04,1 if focus else .63),
   (41.14,1 if focus else .69),(42.37,1 if focus or i==4 else .63),(43.54,.93 if focus or i==4 else .76)])+[(29.5,.91),(33,.69),(36.35,.28),(38.5,0)]
 ar=arrow(n,tail,tip,c,ds,vis,'House %02d'%i)
 bend(n,*ar,tip,g,ds)
 mount=mounts[i]=point(n+' | building',V());mount.parent=tip;mat=Matrix(item['drawing']);mount.location=mat.translation-p;mount.rotation_mode='QUATERNION';mount.rotation_quaternion=mat.to_quaternion()
 h=mat.to_scale()[0];positions[i]=tuple(round(v)for v in screen(mat.translation,0))
 keytime={7:14.33,6:14.32,8:15.87,1:20.36,11:21.75,3:15.92,0:23.91,2:24.74}.get(i,14.15+.08*i)
 sz=[(0,h),(D5(1.8),h)]+Q5([(keytime-.37,h),(keytime+.1,h*(1.12 if i!=1 else 1.23)),(keytime+.71,h*1.045),(keytime+1.06,h)])

 if i==0:sz.extend(Q5([(33.13,h),(33.78,h*1.16),(34.54,h*1.03)]))
 size(mount,sz)
 for part in parts:
  color=homecolors[part.name];solid(part,(*color,1));part.parent=mount
  a=1
  fade(part,[(0,1),(D5(.50),1),(D5(1.52),0),(D5(29.41+.048*i),0),(D5(30.06+.047*i),a)]+Q5([(15.26,.95),(16.03,1 if i in (3,8) else .45),(17.1,1 if i in (3,8) else .45),(18.46,1 if i in (1,11) else .44),(22.94,1 if i in (1,11) else .44),(23.88,1 if focus else .16),(32.88,1 if focus else .16),(33.68,1 if i==0 else (.51 if i==2 else .16)),(34.13,1 if i==0 else (.51 if i==2 else .16)),(34.77,0)]))
 fixed=point('Footprint | '+n,p)
 G._line('Defense displacement '+n,fixed,tip,sc,group('03 • Coordinate guide'),(5,5,1),G._axis_material(),c,[(F(22.90),0),(F(24.43),.77 if focus or i==4 else .38),(F(28.77),.53 if focus or i==4 else .23),(F(29.24),0)],pixels=1.68)
 if i==0:
  arrow('Before | '+n,plane,fixed,c,[(22,.00017,.00082,.0025)],[(22.8,0),(23.26,.35),(28.51,.38),(29.1,0)])
  dot('Two words | anchor',fixed,ink,[(22.8,.0008),(24,.00113),(28.5,.00113)],[(22.8,0),(24,.96),(28.4,.96),(29.1,0)])
exec((P/'reverse07.py').read_text())
exec((P/'localtags.py').read_text())
