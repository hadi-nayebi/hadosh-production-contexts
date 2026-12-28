"""One live map, with explicit translation observations and shared unknowns."""
from lectern09 import *
SOURCE='07 • Parallel text'
TRAIN='08 • Training'
details=B.spec(str(S),'examples')

def page():
 # Preserve the text and its contrast. Only the peripheral marks change.
 h=sheet('Translation • leaf',SOURCE,974,362)
 g=SOURCE
 env=fade(33.08,34.01,38.99,40.16)
 keys(h,'location',[(33.08,V((377,-4,0))),(34.61,V((334,-2,0))),(39.67,V((334,-2,0)))])
 plate('Page • field',g,h,(0,0,0),495,336,13,ocean,env)
 plate('Page • rim',g,h,(0,0,1),495,336,13,(.25,.51,.54,1),env,1.55,(33.15,34.24))
 for i,(name,on) in enumerate(details['sources']):
  end=details['sources'][i+1][1] if i<3 else 39.43
  win=fade(on-.14,on+.05,end-.29,end-.14)
  caption('Source • '+name,g,h,name,(0,113,4),46,pale,win)
  for sign in [-1,1]:
   # Header ornaments remain outside the two lines the eye is reading.
   x=sign*170
   if i==0:
    for side in (-1,1):
     points=[(x,101,4),(x,129,4),(x+side*22,134,4),(x+side*22,106,4),(x,101,4)]
     stroke('Book leaf',g,h,points,paper,1.55,win)
   elif i==1:
    caption('Section mark',g,h,'§',(x,114,4),49,paper,win)
   elif i==2:
    plate('Browser rim',g,h,(x,115,4),62,37,5,teal,win,1.4)
    for j in range(3):mark('Navigation',g,h,(x-20+8*j,125,6),2.55,[tones['Spanish'],gold,teal][j],win)
   else:
    for j in (-1,1):
     plate('Subtitle',g,h,(x,114+6*j,3),44+6*j,4,1,chalk,win)
    for s in (-1,1):
     stroke('Film gate',g,h,[(x+s*26,134,4),(x+s*34,134,4),(x+s*34,95,4),(x+s*26,95,4)],teal,1.6,win)
 return h

def pivot():
 # One pair: a common rotation about (Spanish-English) preserves the
 # actual separation vector. More observations restrict that freedom.
 axis=norm(sp-en)
 root=anchor('Freedom • 1',zero,TRAIN)
 root['axis']=tuple(axis)
 root['evidence']='English / Spanish'
 for name in ('Mean | English','Mean | Spanish','Arithmetic mean of 13',
              'Spanish • mean · shaft','Spanish • mean · head'):
  bpy.data.objects[name].parent=root
 # Sample once in the design clock. Quaternion and follower keys must
 # share sampling times even under nonuniform voice retiming.
 trials=details['trials']
 quatkeys(root,[(f/30,Quaternion(axis,radians(pchip(trials,f/30)[0])))
                for f in range(30*40,30*83+1)])
 curves=root.animation_data.action.fcurves
 fs=[curves.find('rotation_quaternion',index=i) for i in range(4)]
 def movement(f):
  q=Quaternion([fc.evaluate(f) for fc in fs]).normalized()
  return q@en-en
 # Once the next example is observed, both ends share the same residual.
 # Unmentioned endpoints remain still. No angle is picked by a random seed.
 joins={row['languages'][1]:(frame(row['lock'])-1)/30 for row in details['pairs'][1:]}
 def at(k,f):
  weight=ramp((f-1)/30,joins[k]-1.,joins[k]) if k in joins else 1.
  return tips[k]+movement(f)*weight
 for k,join in joins.items():
  p=bpy.data.objects['Mean | '+k]
  ray=tuple(bpy.data.objects['Bearing | '+k+' · '+z] for z in ('shaft','head'))
  for first,last in [(join-1.1,56.6),(75.8,82.3)]:
   for f in range(frame(first),frame(last)+1):
    tip=at(k,f)
    kf(p,'location',f,tip)
    morph(ray,(f-1)/30,zero,tip,.094,.094*10.3,.094*2.8)
 # Ordered samples show the range of equally valid positions of one pair.
 # The reader can compare the moving pins directly with the two faint limits.
 for k in ('English','Spanish'):
  for j in range(-6,7):
   if not j:continue
   v=Quaternion(axis,radians(j*1.05))@tips[k]
   release=53.44-.88*abs(j)
   mark('Possible | %s | %+d'%(k,j),TRAIN,map0,v,.158,tint(tones[k],.5),
        fade(41.44+.09*abs(j),41.98+.09*abs(j),release,release+.61,.49))
 return at

def observations(pairs):
 for i,k in enumerate(('English','Spanish','French','German')):
  p=bpy.data.objects['Mean | '+k]
  xy=[(9,-52),(-7,-52),(-33,54),(32,54)][i]
  label('Study | '+k,k,p,xy,46,fade(33.08,33.95,57.09,58.02),tint(tones[k]),TRAIN)
  if i>1:
   on=pairs[i-1]['start']
   for typ in ('Text','Shade'):
    txt=bpy.data.objects[typ+' | Study | '+k]
    opacity(txt,[(34.1,.56),(on-.4,.56),(on+.33,.98)])
  mark('Bearing • '+k,TRAIN,p,zero,.25,tint(tones[k],.61),fade(33.27,34.05,56.99,57.86))
 for i,row in enumerate(pairs):
  for j,k in enumerate(row['languages']):
   pin=bpy.data.objects['Mean | '+k]
   time=row['start']+j*.92
   pulse=mark('Read %s.%s'%(i,j),TRAIN,pin,zero,.31,tones[k],fade(time-.22,time+.04,time+.52,time+.93,.67))
   size(pulse,[(time-.21,.18),(time+.24,.71),(time+.77,.28)])

def relationship(index,row,at,begin,end,reprise=False):
 # Reuse each recorded link on the way out, with no invented connections.
 a,b=row['languages']
 bend=V(row['bend'])
 def coord(f,u):
  slack=1.-.78*ramp((f-1)/30,begin+.86,end-.53)
  return at(a,f).lerp(at(b,f),u)+bend*(4*u*(1-u)*slack)
 name=('Recall' if reprise else 'Evidence')+' | '+a+' / '+b
 env=fade(begin,begin+.42,end-.78,end,.77 if reprise else .96)
 path=stroke(name,TRAIN,map0,[coord(frame(begin),j/32) for j in range(33)],
             tint(tones[b],.56),.065,env,(begin,begin+.92))
 path['source_pair']=index
 path.shape_key_add(name='Loose')
 # Relative keys are interpolated between samples on this same physical rig.
 for f in range(frame(begin),frame(end)+4,3):
  sk=path.shape_key_add(name='Sample '+str(f))
  for j,v in enumerate(sk.data):v.co=coord(f,j/32)
  for dt,val in [(-3,0),(0,1),(3,0)]:
   sk.value=val
   sk.keyframe_insert(data_path='value',frame=f+dt)
 for fc in path.data.shape_keys.animation_data.action.fcurves:
  for keypoint in fc.keyframe_points:keypoint.interpolation='LINEAR'
 marks=[begin] if reprise else [begin,54.03+index*.54]
 if index==0 and not reprise:marks+= [40.93,45.62]
 for j,start in enumerate(marks):
  dot0=mark(name+' • '+str(j),TRAIN,map0,zero,.31,pale,fade(start,start+.17,start+.88,start+1.19))
  for f in range(frame(start),frame(start+1.22)+1):
   u=ramp((f-1)/30,start,start+.92)
   kf(dot0,'location',f,coord(f,u))

def equation(pairs,leaf):
 h=sheet('Parallel evidence',TRAIN,974,362)
 # The first sentence never disappears between the page and the calculator.
 for i,row in enumerate(pairs):
  start=row['start']
  for j,(line,k) in enumerate(zip(row['lines'],row['languages'])):
   group0=anchor('Phrase %d.%d'%(i,j),zero,TRAIN,h)
   sign=1-2*j
   if not i:
    top=142+sign*32
    locations=[(33.54,(0,sign*56-26,7)),(48.04,(0,sign*56-26,7)),
               (49.01,(0,top,7)),(57.41,(0,top,7))]
    scales=[(33.54,.91),(40.54,.91),(41.3,1.),(48.04,1.),(49.01,.84),(57.41,.84)]
    if j==0:
     locations.extend([(60.24,(-334,181,7)),(61.36,(-334,181,7)),(62.79,(-334,165,7))])
     scales+=[(60.24,63/54)]
    keys(group0,'location',locations)
    size(group0,scales)
   else:
    group0.location=(0,(-26 if i==1 else -182)+sign*31,7)
   on=(33.72 if not i else start-.35)+j*.36
   env=fade(on,on+.55,56.73,57.39)
   display=env if i or j else fade(on,on+.55,details['calculation']['resolve']-.29,details['calculation']['resolve']+.04)
   px=54 if not i else 45
   caption('Evidence %s.%s'%(i,j),TRAIN,group0,line,(0,0,4),px,tint(tones[k],.58),display)
   length=row['width'][j]
   t=start+j*.92
   rule=stroke('Match %d.%d'%(i,j),TRAIN,group0,[(-length,-px*.53,3),(length,-px*.53,3)],
               tones[k],1.7,env,(t-.26,t+.23))
   gain(rule,[(t-.24,1),(t+.08,2.09),(t+.68,1),(53.71+i*.5,1),(54.12+i*.5,1.9),(54.91+i*.5,1)])
 for sign in (-1,1):
  stroke('Paired equivalence',TRAIN,h,[(-18,-26+sign*5,4),(18,-26+sign*5,4)],
         pale,2.1,fade(41.06,41.8,47.6,48.02),(41.06,41.66))
 for txt,win in [('One pair',fade(40.27,41.09,47.6,48.1)),('Many pairs',fade(48.24,49.16,56.61,57.22))]:
  caption(txt,TRAIN,h,txt,(0,256,3),51,pale,win)

def create():
 pairs=details['pairs']
 assert all(set(row['languages']) & set(sum((v['languages'] for v in pairs[:i]),[]))
            for i,row in enumerate(pairs) if i)
 leaf=page()
 at=pivot()
 observations(pairs)
 equation(pairs,leaf)
 for i,row in enumerate(pairs):
  relationship(i,row,at,row['start'],57.65)
  relationship(i,row,at,76.98+i*1.11,82.81,True)
