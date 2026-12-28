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
 env=fade(33.23,34.03,38.54,39.01)
 orient(h,[(33.34,-.53,.05,-.09),(34.26,.021,-.06,.019),(35.95,.037,-.022,-.011),(37.21,.038,0,0),(40.86,.023,0,0)])
 keys(h,'location',[(33.31,V((585,-11,0))),(35.14,V((351,0,0))),(38.72,V((337,3,0)))])
 for j in [2,1]:
  plate('Page edge %s'%j,g,h,(8*j,-7*j,-2*j),478,297,12,(.18/j,.37/j,.38/j,1),fade(33.54,34.50,36.17,36.6))
 plate('Printed leaf',g,h,(0,0,0),478,297,12,paper,fade(33.54,34.50,36.21,36.57))
 plate('Book • margin',g,h,(-209,0,1),1.8,284,.5,(.49,.33,.16,1),fade(33.67,34.33,35.6,36.02))
 for i in [-1,1]:
  for j in [0,1,2]:
   plate('Page • rule %d.%d'%(i,j),g,h,(0,i*(103+11*j),1.2),[244,338,370][j],2,1,(.57,.48,.335,1),fade(33.7+j*.05,34.5+j*.03,35.54,35.98))
 clause=fade(35.53,35.91,36.19,36.55)
 caption('Law • clause',g,h,'§ 12',(0,105,3),38,navy,clause)
 plate('Law • foot',g,h,(0,-100,3),315,1.5,.5,navy,clause)
 browser=fade(36.18,36.55,37.11,37.56)
 plate('Browser • surface',g,h,(0,0,2),478,297,12,ocean,browser)
 plate('Browser • edge',g,h,(0,0,3),478,297,12,(.34,.69,.73,1),browser,1.7)
 plate('Browser • navigation',g,h,(21,117,4),343,24,10,(.029,.127,.157,1),browser)
 for i in range(3):mark('Browser • tab '+str(i),g,h,(-212+i*19,117,5),4.8,[tones['Spanish'],gold,teal][i],browser)
 sub=fade(37.10,37.54,38.59,39.17)
 for sign in (-1,1):
  plate('Subtitle strip '+str(sign),g,h,(0,sign*50,5),360,76,9,(.001,.006,.014,1),sub)
  for side in (-1,1):
   stroke('Film corner',g,h,[(side*171,sign*121,5),(side*222,sign*121,5),(side*222,sign*84,5)],(.12,.29,.36,1),1.5,sub)
 # Keep a single pair of live words as the medium changes.
 return h
def pivot(i,entry):
 # One known pair fixes the separation but still admits a family of poses.
 # Rotating round the inter-tip vector preserves the actual difference.
 a,b=entry['languages']
 axis=norm(tips[b]-tips[a])
 root=anchor('Freedom • '+str(i+1),zero,TRAIN)
 root['axis']=tuple(axis)
 root['evidence']=a+' / '+b
 for name in (a,b):
  objs=[bpy.data.objects['Mean | '+name]]
  if name=='English':objs.append(bpy.data.objects['Arithmetic mean of 13'])
  else:
   prefix='Spanish • mean' if name=='Spanish' else 'Bearing | '+name
   objs.extend(bpy.data.objects[prefix+' · '+z] for z in ('shaft','head'))
  for ob in objs:ob.parent=root
 quatkeys(root,[(t,Quaternion(axis,radians(deg))) for t,deg in entry['angles']])
 return root
def underlay(pairs):
 # Six names remain attached during changes to the directions themselves.
 for i,(name,mean) in enumerate(list(tips.items())[:6]):
  ob=bpy.data.objects['Mean | '+name]
  xy=[(0,-47),(0,-47),(-45,55),(49,55),(-75,-46),(75,-44)][i]
  env=fade(33.11,33.95,57.29,58.27)
  label('Study | '+name,name,ob,xy,42,env,tint(tones[name]),TRAIN)
  if i>=2:
   txt=bpy.data.objects['Text | Study | '+name]
   opacity(txt,[(40.31,1.),(42.17,.56),(48.19,.56),(49.7+i*.17,1.)])
  pin=mark('Bearing • '+name,TRAIN,ob,zero,.29,tint(tones[name],.63),env)
  o=34.65 if i<2 else 48.89+i*.43
  size(pin,[(o-.1,.17),(o+.41,.38),(o+1.11,.23),(54.10+i*.18,.23),(54.62+i*.18,.46),(55.73+i*.18,.25)])
def bridge(i,root,entry):
 # Maintain a deformable link between the two physical moving endpoints.
 ka,kb=entry['languages'];a,b=tips[ka],tips[kb]
 bend=V(entry['bend'])
 start=[34.05,49.15,50.24][i]
 peak=[1,.73,.73][i]
 env=[(start,0),(start+.86,peak)]
 env+=[(56.96,.93),(58.24,0),(76.56+i*.54,0),(78.01+i*.54,.77),(81.56,.85),(82.91,0)]
 def at(u,slack):
  return a.lerp(b,u)+bend*(4*u*(1-u)*slack)
 o=stroke('Evidence link • '+str(i),TRAIN,root,[at(j/48,1.) for j in range(49)],(.41,.88,.91,1),.058 if not i else .052,env,(start,start+1.13))
 o.shape_key_add(name='Loose')
 tension=o.shape_key_add(name='Tight')
 for j,pt in enumerate(tension.data):pt.co=at(j/48,.32)
 keys(tension,'value',[(34.,0),(40.27,0),(42.17,0),(44.11,.63 if not i else 0),(48.45,.63 if not i else 0),(51.96+i*.27,.77),(54.13,.77),(56.31,.98),(76,.27),(79.27,.27),(82.21,1)])
 # The only moving marks travel from one observed end to its partner.
 times=[[34.38,37.99,41.44,46.05,48.74,54.19,79.38],[49.45,54.37,79.68],[50.44,54.59,80.04]][i]
 for j,tm in enumerate(times):
  dur=1.65 if not i else 1.39
  p=mark('Paired tip %s.%s'%(i,j),TRAIN,root,a,.267,pale,fade(tm,tm+.19,tm+dur-.09,tm+dur+.13))
  for z in range(26):
   v=tm+dur*z/25;u=ease(z/25)
   if j%2:u=1-u
   k=o.data.shape_keys.animation_data.action.fcurves[0].evaluate(frame(v))
   key(p,'location',v,at(u,1.-.68*k))
def equation(pairs,leaf):
 # The same evidence accumulates instead of being erased for each example.
 g=TRAIN
 h=sheet('Parallel evidence',g,976,360)
 a=anchor('First translation',zero,g,leaf)
 keys(a,'location',[(38.56,V((0,1,6))),(41.14,V((0,-26,6))),(48.13,V((0,-26,6))),(49.74,V((0,133,6)))])
 size(a,[(38.61,.89),(41.22,1),(48.13,1),(49.74,.79)])
 for i,pair in enumerate(pairs):
  first=not i
  group0=a if first else anchor('Translation '+str(i+1),V((0,[0,-32,-189][i],0)),g,h)
  t=[34.10,48.87,50.26][i]
  env=fade(t,t+.72,57.01,58.13)
  for j,(word,k) in enumerate(zip(pair['lines'],pair['languages'])):
   y=(58 if first else 29)*(1 if not j else -1)
   px=54 if first else (42 if i==1 else 47)
   label0=caption('Evidence %s.%s'%(i,j),g,group0,word,(0,y,4),px,tint(tones[k],.51),env)
   if first:
    dark=[(.025,.052,.066,1),(.37,.068,.016,1)][j]
    light=tint(tones[k],.51)
    keys(label0,'color',[(34.10,dark[:3]+(0.,)),(34.82,dark),(36.31,dark),(36.48,light),(57.01,light),(58.13,light[:3]+(0.,))])
    keys(label0,'location',[(48.13,V((0,y,4))),(49.68,V((0,y*.66,4)))])
   L=pair['width'][j]
   tm=t+.33+j*.39
   edge=stroke('Match %d.%d'%(i,j),g,group0,[(-L,y-px*.54,3),(L,y-px*.54,3)],tones[k],1.35,env,(tm,tm+.71))
   if first:
    keys(edge,'location',[(48.13,V((0,0,0))),(49.68,V((0,-y*.34,0)))])
   gain(edge,[(t,1),(53.87+i*.21,1),(54.46+i*.21,2.3),(55.48+i*.21,.94)])
 # A single relationship remains visible during the interval of freedom.
 for d in (-1,1):
  stroke('Paired equivalence',g,a,[(-18,4+d*5,3),(18,4+d*5,3)],pale,2,fade(41.37,42.42,48.02,48.74),(41.47+d*.11,42.41+d*.11))
 for title,txt,env in [('One','One pair',fade(40.33,41.43,47.98,48.65)),('Many','Many pairs',fade(48.48,49.31,56.93,57.97))]:
  caption(title+' • evidence',g,h,txt,(0,256,3),51,pale,env)
def create():
 pairs=details['pairs'];leaf=page()
 for i,e in enumerate(pairs):bridge(i,pivot(i,e),e)
 underlay(pairs);equation(pairs,leaf)
 for a,b,side,dt in [('French','Spanish',-1,0),('German','English',1,.34)]:
  family_link(a,b,side,51.71+dt,57.39)
  family_link(a,b,side,78.64+dt,82.87)

def family_link(a,b,unit,start,stop):
 # The additional cross-pair closes the constraint across two pairs.
 # Compute local positions from the live hinge poses (including easing).
 def point(name,f):
  rig=bpy.data.objects['Mean | '+name].parent
  q=Quaternion([rig.animation_data.action.fcurves.find('rotation_quaternion',index=n).evaluate(f) for n in range(4)])
  return q.normalized()@tips[name]
 axis=V((unit*3.7,0,1.8))
 def coord(t,u):
  f=frame(t)
  return point(a,f).lerp(point(b,f),u)+axis*(4*u*(1.-u))*(1-.84*ramp(t,start+1.64,stop-.51))
 env=fade(start,start+.5,stop-.69,stop,.87)
 line=stroke(a+' to '+b,TRAIN,map0,[coord(start,j/28) for j in range(29)],tint(tones[a],.53),.059,env,(start,start+.91))
 # Shape keys retain the actual endpoints as each language settles.
 line.shape_key_add(name='Link')
 for f in range(frame(start),frame(stop)+2,4):
  t=(f-1)/30
  sk=line.shape_key_add(name='pin '+str(f))
  for j,s in enumerate(sk.data):s.co=coord(t,j/28)
  for i,val in [(-4,0),(0,1),(4,0)]:
   sk.value=val;sk.keyframe_insert(data_path='value',frame=f+i)
 for fc in line.data.shape_keys.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 for j,at in enumerate((start+.24,stop-2.21)):
  marker=mark('Shared relation • '+a+str(j),TRAIN,map0,zero,.242,pale,fade(at,at+.2,at+1,at+1.28))
  for f in range(frame(at),frame(at+1.32),2):
   t=(f-1)/30
   d=ramp(t,at,at+1.19)
   key(marker,'location',t,coord(t,d if j==0 else 1-d))
