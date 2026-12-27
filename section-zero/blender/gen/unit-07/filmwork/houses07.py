"""Map an illustrative sense of each word, then reveal one additional association."""
from bisect import bisect_right
def D6(at):
 pairs=revision["design_seconds"]
 i=max(0,min(len(pairs)-2,bisect_right([f for t,f in pairs],at)-1))
 (a,b),(c,d)=pairs[i:i+2]
 return (a+(c-a)*(at-b)/(d-b))
def ts(at):return D6(at)
def Q6(seq):return [(ts(t),*values)for t,*values in seq]
def tag6(n,word,xy,c,a,b,face="Lora",h=26,enter=.39,leave=.36):
 a0,b0=ts(a),ts(b)
 return label(n,word,xy,h,c,a0,b0,face,a0-ts(a-enter),b0-ts(b-leave))
homes=B.spec(str(S),'homes')
rows=homes['rows']; mean,units=homes['mean'],homes['scale']
ideas={k:V(p) for k,p in spec['illustration'].items()}
def values3(row):
 return tuple((row[key]-mean[i])*units[i] for i,key in enumerate(homes['axes']))
xyz=[values3(r) for r in rows]
assert xyz[0][:2]==xyz[2][:2] and xyz[0][2]!=xyz[2][2]
assert [r['word']for r in rows]==[i['word'] for i in start['homes']]==list(dwellings05.WORDS)
tail=point('House spread | tail',base)
path(tail,'location',[(0,base),(ts(.55),base),(ts(2.45),house),(30.1,house),(36,base)])
exec((P/'bend07.py').read_text())
tips={};anchors={}; mounts={};positions={};inks={};lift=(22.87,25.26)
# The three highlighted words retain their own colors in both views.
for i,item in enumerate(start['homes']):
 n=item['id'];word=rows[i]['word'];g='word '+word;focus=i in (7,11)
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
 # The inherited shafts resolve in situ. The camera and endpoints never reset.
 def emphasis(mid,soft=.36):
  return 1. if i in mid else soft
 e0=emphasis((6,7,8),.57);e1=emphasis((1,),.43)
 e2=emphasis((3,8),.43);e3=emphasis((1,11),.42);e4=emphasis((7,),.30)
 vis=Q6([(0,.8),(.65,.80),(2.95,e0),(5.56,e0),(6.40,e1),(9.64,e1),(11.45,.77),(12.34,.8),
    (13.24,e2),(18.45,e2),(19.69,.69),(21.19,e3),(25.19,e3),(26.8,.76),(28.43,e4),(32.45,e4),
    (34.5,1 if focus else .6),(38.4,1 if focus else .71),(40.75,1 if focus else .51),(43.25,1 if focus else .65),(43.85,.90)])+[(29.5,.91),(33,.69),(36.35,.28),(38.5,0)]
 ar=arrow(n,tail,tip,c,ds,vis,'House %02d'%i)
 bend(n,*ar,tip,g,ds)
 mount=mounts[i]=point(n+' | building',V());mount.parent=tip;mat=Matrix(item['drawing']);mount.location=mat.translation-p;mount.rotation_mode='QUATERNION';mount.rotation_quaternion=mat.to_quaternion()
 h=mat.to_scale()[0];positions[i]=tuple(round(v)for v in screen(mat.translation,0))
 hits={7:[3.18,28.53],6:[3.91],8:[4.71,14.03],1:[6.42,11.62,22.76],11:[24.25],3:[13.21]}
 sz=[(0,h),(.2,h)]
 for at in hits.get(i,[]):
  sz.extend(Q6([(at-.48,h),(at+.09,h*(1.115 if i!=1 else 1.15)),(at+.65,h*1.038),(at+1.22,h)]))
 size(mount,sz)
 for part in parts:
  color=homecolors[part.name];solid(part,(*color,1));part.parent=mount
  fade(part,Q6([(0,1),(1.44,1),(3.07,e0),(5.53,e0),(6.41,e1),(9.59,e1),(11.27,.91),(12.31,.98),
     (13.19,e2),(18.47,e2),(19.78,.71),(21.22,e3),(25.39,e3),(26.73,.89),(28.39,e4),(32.50,e4),(33.79,0)]))
 fixed=point('Footprint | '+n,p)
 G._line('Wood displacement '+n,fixed,tip,sc,group('03 • Coordinate guide'),(5,5,1),G._axis_material(),c,[(F(22.90),0),(F(24.43),.77 if focus else .38),(F(28.77),.53 if focus else .23),(F(29.24),0)],pixels=1.68)
 if i in (7,11):
  arrow('Before | '+n,plane,fixed,c,[(22,.00017,.00082,.0025)],[(22.8,0),(23.26,.35),(28.51,.38),(29.1,0)])
  dot('Wood base | '+word,fixed,ink,[(22.8,.0008),(24,.00113),(28.5,.00113)],[(22.8,0),(24,.96),(28.4,.96),(29.1,0)])
exec((P/'localtags.py').read_text())
