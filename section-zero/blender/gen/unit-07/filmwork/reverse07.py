"""Boat words to an average, then an estimated direction to four neighboring words.
The two views share a bearing and origin. Use the actual handoff tips, not a
screen fan. At the end of the camera turn, every tip meets its local projection.
"""
def timeline(seq):return [(D5(at),*args) for at,*args in seq]
def wecho(name,text,location,colour,t0,t1,title=False):
 return label(('keyidea ' if title else 'echo ')+name,text,location,29,colour,D5(t0),D5(t1),'Lora',D5(t0)-D5(t0-.37),D5(t1)-D5(t1-.42))
def play(o,ts,fn):
 path(o,'location',[(D5(t),fn(t)) for t in ts],'LINEAR')
def ticks(a,b):return [i/15 for i in range(math.floor(15*a),math.ceil(15*b)+1)]
def marker(obj,colour,t):
 dot(obj.name+' | pulse',obj,colour,timeline([(t-.2,.00010),(t,.00083),(t+.7,.00028)]),timeline([(t-.2,0),(t,.75),(t+.7,0)]))
def repeat_arrow(n,a,b,c,events,th=1.):
 # The scale of this rigid view is shared by the entire miniature.
 out=arrow(n,a,b,c,timeline([(0,.00034*th,.00106*th,.0033*th),(15.02,.00034*th,.00106*th,.0033*th),(17.7,.000086*th,.00032*th,.00093*th),(27.85,.000086*th,.00032*th,.00093*th),(30.67,.000041*th,.000158*th,.000455*th)]),timeline(events))
 return out
def mark(n,src,c,t,a,b):
 dot(n,src,c,timeline([(a,.00004),(t,.00035),(t+.4,.00017),(b,.000048)]),timeline([(a,0),(t,.99),(t+.56,.7),(b,0)]))
# Dim only the original linked grid, preserving its camera and origin.
gkeys=curve(grid,'["grid_alpha"]',0)
alpha_present=gkeys.evaluate(1)
keys(grid,'["grid_alpha"]',0,[(1,alpha_present),(F(D5(.38)),alpha_present),(F(D5(1.65)),.14),(F(D5(27.9)),.14),(F(D5(30.66)),alpha_present)]+[(v.co[0],v.co[1]) for v in gkeys.keyframe_points if v.co[0]>F(8)])
H7=house-base;B7=V(hub['active']['boat']['tip'])-base
def rigid(t):
 return rot('Y',10*(1-t))@rot('X',-17*(1-t))@Q.inverted()
view0=rot('X',-19)@Matrix(((H7-B7).normalized(),(H7+B7).normalized(),(H7-B7).normalized().cross((H7+B7).normalized()))).to_quaternion()
position0=V(((-15)*2.26/1244.444,(-248)*2.26/1244.444,-2.26))
focal0=35*1280/36
reach=.126
def physical(w):return cam0+Q@(w*reach)
def incoming(v):return physical(position0+view0@v)
def housing(delta,t):
 u=ease(t,27.78,30.35)
 # A pinhole projection widens the local map as we approach. Rotating onto
 # its axis makes the distant gold line appear as a point, as in Unit 5.
 z=interp(.280,(cam0-house).length,u)
 return V((.012*(1-u),.027*(1-u),-z))+rigid(u)@delta
def join(t):
 u=ease(t,14.95,17.53)
 target=housing(V(),t);a=position0+view0@H7
 z=interp(a.z,target.z,u)
 def mixpix(k):return interp(a[k]/a.z,target[k]/target.z,u)*z
 head=V((mixpix(0),mixpix(1),z))
 direction=(view0@H7).slerp(rigid(ease(t,27.78,30.35))@H7,u).normalized()*H7.length
 return physical(head-direction),physical(head)
def coordinates(t):
 return shot_frame(t*30+1)/30-1/30
locus=point('Recall | shared origin',incoming(V()))
play(locus,ticks(14.8,31),lambda t:join(t)[0])
dot('Recall | ember',locus,ink,timeline([(.71,.00013),(1.58,.00199),(14,.00184),(17.46,.00114),(28.6,.0011),(30.87,.001)]),timeline([(.58,0),(1.4,1),(29.37,1),(30.8,0)]))
# Thirteen inherited example directions, uniformly opened about boatness.
fleet5={name:V(p)-base-B7 for name,p in hub['boat_examples'].items()}
assert len(fleet5)==13 and (sum(fleet5.values(),V())/13).length<.000003
step5=fleet5['houseboat'];assert step5.normalized().dot(H7.normalized())>.999999
mult=5.5
def arrive(n,d,t0,t1):
 k=point(n,incoming(V()))
 play(k,ticks(t0,t1),lambda t:incoming(d*interp(.04,1.,ease(t,t0,t1))))
 return k
for k,(word,z)in enumerate(fleet5.items()):
 a={'canoe':1.50,'kayak':2.24}.get(word,2.62+.094*k)
 col=next(spec['group_colors'][j]for j,group0 in enumerate(spec['groups'].values())if word in group0)[:3]
 if word in ('canoe','kayak'):col=(.43,.91,1) if word=='canoe' else (.82,.56,1)
 v=B7+mult*z
 tip=arrive('Recall | '+word,v,a,a+1.01)
 bright=.98 if word in ('canoe','kayak') else .69
 repeat_arrow('Recall '+word,locus,tip,col,[(a,0),(a+.39,bright),(4.78,bright),(6.02,.39),(7.35,.36),(8.48,.92 if word=='houseboat' else .08),(10.4,.85 if word=='houseboat' else 0),(13.68,0)],.60)
 if word in ('canoe','kayak'):
  x0,y0=screen(incoming(v),0)
  dest=(x0+(27 if word=='canoe'else -52),y0-(78 if word=='canoe'else -69))
  name_t=2.57 if word=='canoe' else 3.39
  wecho(word,word,dest,col,name_t,5.23)
  marker(tip,col,name_t+.19)
  # A short leader differentiates the two close words.
  x,y=dest
  zt=-2.36
  leaf=point('Recall | '+word+' guide',physical(V(((x-640)*(-zt)/focal0,(360-y+( -24 if word=='canoe' else 24))*(-zt)/focal0,zt))))
  G._line('Recall | '+word+' association',tip,leaf,sc,group('07 • Projection'),(4,5,0),G._axis_material(),col,[(F(D5(s)),v)for s,v in[(name_t,0),(name_t+.31,.95),(4.84,.84),(5.22,0)]],pixels=1.45)
mu=arrive('Recall | true boat mean',B7,4.64,6.08)
repeat_arrow('Recall mean',locus,mu,milk,[(4.55,0),(5.08,1),(13.87,.91),(15.38,0)],1.16)
wecho('mean','boatness',(190,351),milk,6.24,14.52,True)
marker(mu,ink,6.12)
endstep=point('Recall | houseboat tip',incoming(B7+step5*mult))
repeat_arrow('Recall local step',mu,endstep,gold,[(7.56,0),(8.53,1),(13.50,1),(15.23,0)],.83)
wecho('compound','houseboat',(531,97),(.54,1,.80),9.02,14.50)
marker(endstep,gold,9.12)
# Copy the local difference to the common origin. Its orientation is unchanged.
holder=point('Recall | copied tail',incoming(B7))
hhead=point('Recall | houseness',incoming(B7+step5*mult))
def travel(t):
 u=ease(t,9.84,12.74);o=B7*(1-u)
 return incoming(o),incoming(o+(step5*mult).lerp(H7,u))
play(holder,ticks(9.84,12.84),lambda t:travel(t)[0])
play(hhead,ticks(9.84,12.84),lambda t:travel(t)[1])
for obj,ix in [(holder,0),(hhead,1)]:
 path(obj,'location',[(D5(t),travel(t)[ix])for t in ticks(9.77,12.88)]+[(D5(t),join(t)[ix])for t in ticks(14.88,31)],'LINEAR')
repeat_arrow('Recall houseness',holder,hhead,gold,[(9.82,0),(10.31,1),(28.76,1),(30.78,0)],1.1)
marker(hhead,gold,13.45)
def namet(t):
 s=coordinates(t);u=ease(s,14.9,17.55);v=ease(s,27.77,30.34)
 return (interp(1002,689,u)-46*v,interp(145,98,u)-34*v)
wecho('neighborhood','houseness',namet,gold,13.55,29.68,True)
# Four actual near directions. No synthetic fan. Cave is farther from the mean.
for i,at,loc in [(7,18.68,(880,362)),(6,19.63,(799,301)),(8,20.43,(929,173)),(1,22.55,(322,276))]:
 w=rows[i]['word'];delta=anchors[i]-house
 neighbor=point('Neighbor | '+w,join(18)[0])
 def point_on_ray(t):
  origin=join(t)[0];return origin.lerp(physical(housing(delta,t)),.015+.985*ease(t,at-.89,at+.15))
 play(neighbor,ticks(at-1,30.82),point_on_ray)
 c=inks[i]
 repeat_arrow('Word ray | '+w,locus,neighbor,c,[(at-.89,0),(at-.62,.97),(26.85,1 if i==1 else .82),(30.43,.8),(30.85,0)],.92)
 wecho('neighbor '+w,w,loc,c,at+.09,27.88)
 mark('Word | '+w,neighbor,c,at+.12,at-.21,27.93)
 if i==1:
  # The same ink drawing returns at the same word on the local map.
  plate=empty('Recall | rock shelter',g='02 • Fleet');plate.parent=cam
  plate.location=(-321*.000012,120*.000012,-focal0*.000012)
  size(plate,timeline([(22.34,.000009),(23.75,.000026),(25.74,.000026),(27.79,.000022)]))
  for stroke in ('rim','line','gold','detail'):
   part=dup('Home 01 | '+stroke,'Recall cave | '+stroke,gold if stroke=='gold'else c,'02 • Fleet')
   part.parent=plate;fade(part,timeline([(22.62,0),(23.65,.92),(27.38,1),(27.97,0)]))
  fire=empty('Recall cave | fire',g='02 • Fleet');fire.parent=plate;fire.location=(0,10,16)
  for j in range(3):
   dot('Recall warmth '+str(j),fire,gold,timeline([(25.4,2),(26.66,9+6*j),(27.97,4)]),timeline([(25.44,0),(26.78,.24/(1+j)),(27.99,0)]))
# Companion drawings share the same line system and appear on the spoken examples.
def recall_drawing(name,center,width,col,start,end):
 parent=empty('Recall drawing | '+name,g='05 • Wire fleet');parent.parent=cam
 px=.000012
 parent.location=((center[0]-640)*px,(360-center[1])*px,-focal0*px)
 parent.rotation_mode='QUATERNION'
 path(parent,'rotation_quaternion',timeline([(start,rot('Y',-12)),(end,rot('Y',11))]))
 def inkstroke(p):fade(p,timeline([(start,0),(start+.47,.87),(end-.52,.9),(end,0)]))
 if name=='canoe':
  # Open hull, two thwarts and a single-bladed paddle. Width in model units is 240.
  n=0
  def pen(points,colour=col,r=1.22):
   nonlocal n
   n+=1
   p=filament('Canoe | stroke '+str(n),points,colour,r,'05 • Wire fleet')
   p.parent=parent;inkstroke(p)
  def hull(u,sign=1):return (120*u,12+33*u**4+sign*12*(1-u*u),sign*18*(1-u*u))
  for sign in (-1,1):pen([hull(j/24,sign) for j in range(-24,25)])
  pen([(-120,45,0),(-114,18,0),(-100,-6,0),(-83,-18,0),(-55,-24,0),(0,-26,0),(55,-24,0),(83,-18,0),(100,-6,0),(114,18,0),(120,45,0)])
  for x in (-.5,.45):pen([hull(x,-1),hull(x,1)],ink,1.5)
  pen([(-98,-9,4),(-54,-18,4),(0,-20,5),(54,-18,4),(98,-9,4)],col,.84)
  pen([(-56,43,27),(36,-9,27)],gold,1.45)
  pen([(35,-8,27),(43,-8,27),(72,-22,27),(66,-32,27),(40,-17,27),(35,-8,27)],gold)
  pen([(-60,38,27),(-53,48,27)],gold,1.6)
  scale=width/240
 else:
  source=ob(name+' | rim')
  sc.view_layers[0].update()
  bb=[V(v)for v in source.bound_box];scale=width/(max(v.x for v in bb)-min(v.x for v in bb))
  for k in ['rim','line','detail','gold']:
   p=dup(name+' | '+k,'Echo | '+name+' '+k,gold if k=='gold' else col,'05 • Wire fleet')
   p.parent=parent;p.location=-sum(bb,V())/8;inkstroke(p)
 size(parent,timeline([(start,.88*scale*px),(start+.51,scale*px),(end-.54,scale*px),(end,.98*scale*px)]))
recall_drawing('canoe',(982,220),298,(.43,.91,1),2.32,6.28)
recall_drawing('kayak',(982,414),298,(.82,.56,1),3.09,6.55)
recall_drawing('houseboat',(982,260),317,(.54,1,.80),7.75,10.67)
