"""The elements teach by changing scale around invariant world-space anchors."""
from view08 import *
def rings(name,g,anchor,direction,color0):
 o=obj(name,None,g,anchor);quat(o,direction)
 for i in range(3):
  d=.0046+.0017*i
  for j in range(10):
   a=j*pi/5+i*.22
   q=dot(name+' · %02d.%d'%(i,j),g,o,(d*cos(a),d*sin(a),.004+i*.006),color0,.00062)
 return o
def shorten(o,t,a,b):
 w=o.scale.x
 keys(o,'scale',[(t,(w,w,0)),(b,(w,w,a))])
def bead(g,par,name,p,c,r,start,stop):
 o=dot(name,g,par,p,c,r);size(o,[(start,.000001),(start+.22,r),(stop-.33,r),(stop,.000001)])
 vis(o,[(start,stop)])
 return o
def flower(s):
 w=s['word'];other=s['other'];fam=s['family'];cg=fam=='gender'
 t=s['lift'];hit=s['hit'];land=s['land'];leave=s['end'];out=61.97 if cg else 68.91
 g='06 • '+fam+' | '+w
 u,v=s['u'],s['v'];p=sphere(u,v);normal=p;right=norm(V((cos(u),0,-sin(u))))
 here=obj('Local origin | '+w,None,g,patch,p);here['word']=w;here['group']=fam;here['u']=u;here['v']=v
 tim=max(t+.26,min(hit-.16,t+.78))
 size(here,[(t-.05,.00002),(tim,1.),(out-.71,1.),(out,.00002)])
 # Native 3-D type travels from the same print. Curve and label both meet
 # the same moving tip. The old map stays fixed under them.
 high=.061 if cg else .055
 offset=V(spec[fam]['step']);left=normal*high-offset*.50;rightend=left+offset
 k=normal*.029
 c=boost(spec[fam]['color'],1.7)
 rootdot=bead(g,here,'Map origin | '+w,k,boost('#fff4cb',3.),.0024,t-.08,out)
 base=bead(g,here,'Location | '+w,normal*.0012,boost('#fff4cb',2.3),.0019,t-.10,out)
 pulse=rings('Column | '+w,g,here,normal,boost('#fff0be',1.42))
 size(pulse,[(t,0),(t+.32,1),(min(t+1.1,leave),.77),(min(t+1.65,leave+.35),.20),(out-.68,.20),(out,0)])
 for a in list(pulse.children):vis(a,[(t,out)])
 # One bend, tangent to the rising trunk, then a straight approach to the tip.
 for j,off in enumerate([left,normal*.069+right*.006+Y*.024,normal*.045-right*.044+Y*.019,normal*(.040 if cg else .054)+right*.043+Y*.023]):
  hue=boost(('#fff2c9','#84cddb','#84e4b6','#e7b585')[j],(1.44,.53,.67,.67)[j])
  d=norm(off-k);a=off-d*.006;ps=[normal*.0007,k-normal*.010]
  for q in range(1,19):
   h=q/18;ps.append((k-normal*.010)*(1-h)**2+2*k*(1-h)*h+(k+d*.011)*h*h)
  ps.append(a)
  line=arc(w+' | branch %d'%j,g,here,ps,hue,.00073 if j==0 else .00043,t-.03,tim)
  head=item(w+' | direction %d'%j,'Shared head',g,here,a,hue);quat(head,d);head.scale=(.00165,.00165,.006)
  keys(head,'scale',[(tim-.10,(.000001,)*3),(tim,(.0016,.0016,.006))]);vis(head,[(tim-.10,out)])
  vis(line,[(t-.03,out)])
  for o in [line,head]:
   opacity(o,[(t,1),(land-.12,1),(leave,.38 if j else .78),(out-.90,.49),(out,0)])
 pair=arrow('Step | '+w,g,here,left,rightend,c,.00148,.010,.004)
 draw(pair,hit-.08,land); 
 for o in pair:
  vis(o,[(hit-.08,out)])
  opacity(o,[(hit-.08,1),(leave-.08,1),(leave+.12,.82),(58.04 if cg else 66.02,1),(out-.61,1),(out,0)])
  o['step_family']=fam;o['world_displacement']=list((W@offset)*R)
  for q,channel in enumerate(c[:3]):
   for time,bright in [((57.34 if cg else 65.6),1),((58.21 if cg else 66.53),1.65),((58.99 if cg else 67.22),1)]:
    o.color[q]=channel*bright;o.keyframe_insert(data_path='color',index=q,frame=frame(time))
 bead(g,here,'From | '+w,left,c,.0018,tim-.15,out)
 zoom=.0106 if w not in ('brother','king') else .010
 # Open the tag from the printed word's location on the lift.
 ends=[(leave-.085 if w=='brother' else leave+.18,0.)]
 if cg:ends+=[(57.49,0.),(58.13,.019),(59.18,.0193),(59.75,0.)]
 else:
  # Release the first pair during the pan. Re-open it in the comparison.
  ends=[(64.39,0.),(65.89,0.)] if w=='boat' else []
  ends+=[(66.25,.017),(67.56,.017),(68.11,0.)]
 def profile(begin,finish):
  hold=max(land+.125,leave-.36) if w in ('boat','brother') else max(land+.24,leave-.19)
  middle=[(begin,0.),(finish,zoom),(hold,zoom)]
  return sorted(middle+[(a,z) for a,z in ends if a>middle[-1][0]])
 origin=tag(w,w,here,left,profile(t+.04,tim),(-.60,1.24) if cg else (-1.87,.10),g)
 # Subtle lift past the first stem to the left word. This is a world-space arc.
 keys(origin,'location',[(t+.03,normal*.0008),((tim+t)/2,normal*.023),(tim,left)])
 endtag=tag(other,other,here,rightend,profile(hit+.12,land+.06),(2.03,.0) if cg else (.10,.94),g)
 if w=='man':
  for name,off in [('age',normal*.044-right*.044+Y*.019),('rank',normal*.069+right*.006+Y*.024)]:
   tag('Local '+name,name,here,off,[(49.90,0),(50.38,.0085),(50.99,.0085),(51.50,0)],(0,-1.02 if name=='age' else 1.1),g)
 return here
def comparisons():
 for fam,t,hit,stop,u,h in [('gender',59.01,60.84,61.94,0,.157),('plurality',65.89,66.99,68.66,.456,.137)]:
  par=obj('Summary | '+fam,None,'06 • Shared steps',patch,sphere(u,-.038)*(1+h))
  # Identical basis, only its length is magnified. Distinct mint inclination.
  v=norm(V(spec[fam]['step']))*(.109 if fam=='plurality' else .139)
  if fam=='plurality':par.location.z-=.011
  col=boost(spec[fam]['color'],1.45)
  pair=arrow('Common step | '+fam,'06 • Shared steps',par,-v*.5,v*.5,col,.0034,.025,.010)
  draw(pair,t,t+.99)
  for o in pair:vis(o,[(t,stop)])
  size(par,[(stop-.47,1.),(stop,0.)])
  tag('Summary '+fam,fam,par,V((0,0,0)),[(hit-.31,0),(hit,.022),(stop-.36,.022),(stop,0)],(-3.25,1.35) if fam=='plurality' else (0,1.20),'06 • Shared steps')
def lesson():
 for s in spec['sites']:flower(s)
 comparisons()
 import reveal08;reveal08.make()

