"""Illustrative 3D correspondences and the uncertainty of a single pair."""
from lectern09 import *
SOURCE='07 • Parallel text'
TRAIN='08 • Training'
details=B.spec(str(S),'examples')
positions=list(tips.values())
def page():
 g=SOURCE
 h=sheet('Translation • leaf',g,980,353)
 # A paper leaf flattens, its margin turning into the window and subtitle rails.
 env=fade(33.36,34.11,38.57,39.02)
 orient(h,[(33.34,-.53,.05,-.09),(34.26,.021,-.06,.019),(35.95,.037,-.022,-.011),(37.21,.038,0,0),(40.86,.023,0,0)])
 keys(h,'location',[(33.31,V((490,-11,0))),(34.53,V((344,0,0))),(38.72,V((337,3,0)))])
 for j in [2,1]:
  plate('Page edge %s'%j,g,h,(8*j,-7*j,-2*j),478,297,12,(.18/j,.37/j,.38/j,1),fade(33.41,34.09,37,37.45))
 plate('Printed leaf',g,h,(0,0,0),478,297,12,paper,fade(33.41,34.08,37.11,37.45))
 plate('Book • margin',g,h,(-209,0,1),1.8,284,.5,(.49,.33,.16,1),fade(33.67,34.33,35.6,36.02))
 for i in [-1,1]:
  for j in [0,1,2]:
   plate('Page • rule %d.%d'%(i,j),g,h,(0,i*(103+11*j),1.2),[244,338,370][j],2,1,(.57,.48,.335,1),fade(33.7+j*.05,34.5+j*.03,35.54,35.98))
 clause=fade(35.55,35.93,37.07,37.39)
 caption('Law • clause',g,h,'§ 12',(0,105,3),38,navy,clause)
 plate('Law • foot',g,h,(0,-100,3),315,1.5,.5,navy,clause)
 browser=fade(37.12,37.44,38.56,38.97)
 plate('Browser • surface',g,h,(0,0,2),478,297,12,ocean,browser)
 plate('Browser • edge',g,h,(0,0,3),478,297,12,(.34,.69,.73,1),browser,1.7)
 plate('Browser • navigation',g,h,(21,117,4),343,24,10,(.029,.127,.157,1),browser)
 for i in range(3):mark('Browser • tab '+str(i),g,h,(-212+i*19,117,5),4.8,[tones['Spanish'],gold,teal][i],browser)
 sub=fade(38.65,38.98,40.43,40.89)
 for sign in (-1,1):
  plate('Subtitle strip '+str(sign),g,h,(0,sign*50,5),360,76,9,(.001,.006,.014,1),sub)
  for side in (-1,1):
   stroke('Film corner',g,h,[(side*171,sign*121,5),(side*222,sign*121,5),(side*222,sign*84,5)],(.12,.29,.36,1),1.5,sub)
 for i,(k,a,b,line,tr) in enumerate(details['pairs']):
  env=fade(a+.01,a+(.54 if i==0 else .16),b-.17,b+.01)
  for j,txt in enumerate((line,tr)):
   y=[51,-46][j];px=[49,38,49,50][i]
   c=([(.031,.064,.078,1),(.42,.094,.017,1)] if i<2 else [tint(gold,.51),tint(tones['Spanish'],.36)])[j]
   caption(k+' • '+str(j),g,h,txt,(0,y,8),px,c,env)
   length=[(145,175),(190,167),(130,162),(120,156)][i][j]
   colour=[(.80,.436,.008,1),(.80,.141,.016,1)][j] if i<2 else [gold,tones['Spanish']][j]
   start=a+(.58+.25*j if i==0 else .26+.13*j)
   stroke(k+' • paired line',g,h,[(-length,y-26,8),(length,y-26,8)],colour,1.75,env,(start,start+(.51 if i==0 else .28)))
def thread(k,a,b,cv,w,t,env,col,travel=1.2):
 # A physical curve with independently keyable slack. Solid endpoints stay fixed.
 ps=[a.lerp(b,u/32)+cv*(4*(u/32)*(1-u/32)) for u in range(33)]
 q=stroke(k,TRAIN,map0,ps,col,w,env,(t,t+travel))
 return q
def constraints():
 g=TRAIN
 # Side pair and a single matching physical thread. The gold and orange
 # underlines remain tied to the unchanged colours of the bearings.
 h=sheet('Equation • matched pair',g,974,340)
 env=fade(40.94,41.84,56.89,57.9)
 for j,(txt,y,c) in enumerate([('The boat sails.',65,tint(gold,.62)),('El barco navega.',-56,tint(tones['Spanish'],.49))]):
  caption('Pair '+str(j),g,h,txt,(0,y,4),55,c,env)
  a=41.27+j*.31
  stroke('Witness '+str(j),g,h,[(-193,y-31,5),(193,y-31,5)],[gold,tones['Spanish']][j],1.5,env,(a,a+.87))
 # The parallel marks extend across the matched lines when a pair tightens.
 for j in (-1,1):
  a=42.37+j*.09
  m=stroke('Equality '+str(j),g,h,[(-17,j*5+4,4),(17,j*5+4,4)],chalk,2.0,env,(a,a+.52))
  gain(m,[(43,1),(45.7,.59),(48.6,.59),(49.32,1.38),(51,.86),(54,.86),(54.79,1.4),(56.7,1)])
 for i,(s,t) in enumerate(details['connections']):
  a,b=positions[s],positions[t]
  cv=V((.33*((i%3)-1),2.2+(i%3)*1.52,.83))
  if i==0:cv=V((0,6.45,2.4))
  start=34.4 if i==0 else 37.79+(i-1)*.225
  env0=[(start,0),(start+.54,.78),(40.38,.78),(41.62,1 if i==0 else 0)]
  if i:env0+=[(48.56+i*.12,0),(49.36+i*.12,.65 if i<6 else .38)]
  env0+=[(56.74,.8 if i<6 else .46),(58.9,0),(74,0),(76.83,.55 if i<6 else .26),(82.92,.59 if i<6 else .32),(84.51,0)]
  o=thread('Pair %02d'%i,a,b,cv,.074 if i==0 else .045,start,env0,[(.49,.92,1.05,1),(.23,.65,.69,1),(.56,.53,.68,1)][min(i//3,2)],1.55 if i==0 else .86)
  # Control sag with shape keys, retaining the actual tips as endpoints.
  o.shape_key_add(name='Slack')
  key0=o.shape_key_add(name='Taut')
  for j,p in enumerate(key0.data):
   u=j/32;p.co=a.lerp(b,u)+cv*.16*(4*u*(1-u))
  if i==0:
   keys(key0,'value',[(41.87,0),(44.29,.62),(48.67,.62),(50.47,.83),(54.35,.83),(55.59,1),(76,.61),(79.11,.61),(82.56,1)])
   gain(o,[(34,.62),(36,.74),(41.28,1),(42.2,2.24),(45,1),(48.77,.88),(49.55,1.5),(51,.64),(54.19,.64),(54.71,2.6),(56.27,1.52),(57.33,1),(75,.76),(79.9,1.16),(82.5,1.29)])
  else:
   keys(key0,'value',[(48.64+i*.08,0),(50.77+i*.1,.79),(54.58,.79),(56.6,1),(75,.5),(79.42+i*.07,.5),(81.63+i*.1,.98)])
  times=([34.42,36.16,37.55,39,41.6,45.06,48.72,54.23,79.96] if i==0 else ([start,49.03+i*.16,54.22+i*.1,78.82+i*.18] if i<7 else [start,50.22+i*.10,79.81+i*.12]))
  for j,tm in enumerate(times):
   dur=1.51 if i==0 else 1.08
   p=mark('Reading %d.%d'%(i,j),g,map0,a,.195 if i==0 else .158,pale,fade(tm,tm+.15,tm+dur-.1,tm+dur))
   for z in range(20):
    u=z/19.;v=tm+u*dur
    progress=ease(u)
    if j%2:progress=1-progress
    q=o.data.shape_keys.animation_data.action.fcurves[0].evaluate(frame(v))
    key(p,'location',v,a.lerp(b,progress)+cv*(1-.84*q)*4*progress*(1-progress))
 # Sparse uncertain solutions. All rotations, including the candidate
 # alternatives, start at the true hub. No printed confidence numbers.
 for i,(name,p) in enumerate(tips.items()):
  c=tones[name];t=42.24+.19*i
  for j,delta in enumerate([-1.,1.]):
   off=V((-p.y,p.x,.16*p.z)).normalized()*delta
   parts=arrow('Candidate %d.%d'%(i,j),g,map0,zero,p,c,.058,.58,.192)
   env=fade(t,t+.75,50.18+i*.27 if i!=4 and i!=5 else 55.46,51.58+i*.28 if i!=4 and i!=5 else 56.65,.38)
   allparts(parts,env)
   for o in parts:gain(o,[(42,.59),(44,.59),(45.68,.53),(46.75,1.15 if i<2 else .51),(47.86,.67),(49.64,.61),(55.82,.43)])
   # Show the span still possible after one pair. The two outside
   # dots close on the same tip as the candidate shafts converge.
   pin=mark('Option %d.%d'%(i,j),g,map0,p,.155,tint(c,.36),env)
   if j==0:
    # Tie the alternatives together. Without this band they are easily
    # read as additional languages rather than possible bearings.
    bracket=anchor('Range | '+name,p,g)
    unit=p.normalized()
    pts=[off*u+unit*(.13+.16*(1-u*u)) for u in [j/10 for j in range(-10,11)]]
    e=fade(t+.26,t+.88,50+i*.21 if i<4 else 54.94,51.08+i*.19 if i<4 else 55.97,.83)
    stroke('Alternatives | '+name,g,bracket,pts,tint(c,.23),.048,e)
   for a,width in [(t,1.1),(t+.87,2.75),(44.3,2.75),(45.44,1.93 if i<2 else 2.6),(48.61,1.93 if i<2 else 2.6),(51.55+i*.12,.08 if i<4 else 1.39),(54.46,.08 if i<4 else 1.39),(56.21,.006)]:
    if j==0:key(bracket,'scale',a,(width,)*3)
    key(pin,'location',a,p+off*width)
    morph(parts,a,zero,p+off*width,.062,.59,.216)
  at=(49.68+i*.35 if i<4 else 54.84+(i-4)*.58)
  pin=mark('Constraint | '+name,g,map0,p,.28,tint(c,.77),[(at-.25,0),(at+.18,1),(57.06,1),(58.64,0),(75.5,0),(77.62,1),(83.44,1),(84.84,0)])
  size(pin,[(at-.2,.055),(at+.25,.46),(at+.74,.24),(54.36+i*.19,.24),(54.95+i*.19,.39),(56.61,.24),(77,.21),(80.85+i*.16,.25),(81.78+i*.16,.39),(82.69+i*.12,.217)])
  # A soft brief bloom at each point as the remaining choices close.
  for h in range(2):
   ring=mark('Pin light %d.%d'%(i,h),g,map0,p,.37+h*.22,c,fade(at-.18,at+.26,at+.36,at+1.21,.24-h*.09))
   size(ring,[(at-.2,.23),(at+.46,.64+h*.24),(at+1.21,.88+h*.36)])
 # One final second kind of relationship. A local displacement repeated
 # at multiple physical tips, without a new word or suffix lesson.
 for i in (2,3,4):
  p=positions[i];v=V((1.7,.69,.29));c=tint(tones[list(tips)[i]],.70);t=78.66+i*.37
  env=fade(t,t+.67,82.32+i*.1,83.57)
  beam('Relation '+str(i),g,map0,p,p+v,c,.07,t,t+.97,env,6.3)
  mark('Related tip '+str(i),g,map0,p+v,.15,c,env)
def create():
 page();constraints()
