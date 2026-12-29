"""One live map, with explicit translation observations and shared unknowns."""
from lectern09 import *
SOURCE='07 • Parallel text'
TRAIN='08 • Training'
details=B.spec(str(S),'examples')

def page():
 # A low row of the original source signs leaves the map intact.
 h=sheet('Translation • leaf',SOURCE,640,625)
 g=SOURCE
 env=fade(34.43,35.14,39.65,40.35)
 stroke('Source rule',g,h,[(-481,40,0),(481,40,0)],(.08,.24,.28,1),1.15,env,(34.44,36.94))
 sources=details['sources']
 for i,(name,on) in enumerate(sources):
  x,y=(-429+227*i,0)
  win=fade(on-.24,on,39.43,40.06)
  word=caption('Source • '+name,g,h,name,(x+112,y,4),42,pale,win)
  end=sources[i+1][1] if i+1<len(sources) else 38.44
  gain(word,[(on-.2,.9),(on,1.16),(end-.22,1.1),(end,.78)])
  if i==0:
   for side in (-1,1):
    points=[(x,y-11,4),(x,y+11,4),(x+side*16,y+14,4),(x+side*16,y-8,4),(x,y-11,4)]
    stroke('Book leaf',g,h,points,paper,1.55,win)
  elif i==1:
   caption('Section mark',g,h,'§',(x,y,4),37,paper,win)
  elif i==2:
   plate('Browser rim',g,h,(x,y,4),36,26,4,teal,win,1.55)
   stroke('Browser bar',g,h,[(x-17,y+5,5),(x+17,y+5,5)],teal,1.15,win)
  else:
   for j in (-1,1):
    plate('Subtitle',g,h,(x,y+5*j,4),23+4*j,3.2,1,chalk,win)
   for side in (-1,1):
    stroke('Film gate',g,h,[(x+side*12,y+13,4),(x+side*18,y+13,4),
           (x+side*18,y-13,4),(x+side*12,y-13,4)],teal,1.55,win)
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
 # Follow the same trial rotation as the English mean during training.
 for k in E['active']:bpy.data.objects['Tip | '+k].parent=root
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

def quiet_bearings():
 # Distinct sentence arrows move over the means. Lower the means in
 # linear light only during the pulls, retaining the original envelopes.
 for base in ('English • mean','Spanish • mean','Bearing | French','Bearing | German'):
  for part in ('shaft','head'):
   ob=bpy.data.objects[base+' · '+part]
   for index in range(3):
    fc=ob.animation_data.action.fcurves.find('color',index=index)
    levels=[(32.67,1.),(33.76,.17),(37.33,.17),(40.54,.53),
            (46.27,.53),(48.56,.14),(55.34,.14),(56.69,1.)]
    times={frame(t) for t,v in levels}
    times.update(p.co.x for p in fc.keyframe_points if min(times)<p.co.x<max(times))
    keys0=[(f,fc.evaluate(f)*sample((f-1)/30,levels)) for f in sorted(times)]
    for f,v in keys0:fc.keyframe_points.insert(f,v)

def observations(pairs):
 quiet_bearings()
 for i,k in enumerate(('English','Spanish','French','German')):
  p=bpy.data.objects['Mean | '+k]
  xy=[(58,-114),(-73,-119),(-172,6),(169,4)][i]
  # Park the first two names beneath the range while the pins move.
  # The physical pins and the measured relation keep their original motion.
  target=anchor('Reading position | '+k,tips[k],TRAIN,map0) if i<2 else p
  label('Study | '+k,k,target,xy,46,fade(33.08,33.95,56.41,57.41),tint(tones[k]),TRAIN)
  if i<2:
   for layer in ('Text','Shade'):
    word=bpy.data.objects[layer+' | Study | '+k]
    rest=word.location.copy()
    low=rest+V((0,-12/46,0))
    keys(word,'location',[(39.86,rest),(41.50,low),(51.84,low),(53.79,rest)])
  # Let the outgoing sentence pass below the German wordmark.
  if i==3:
   for part in ('Text','Shade'):
    word=bpy.data.objects[part+' | Study | '+k]
    keys(word,'delta_location',[(55.46,zero),(56.91,V((0,94/46,0)))])
  if i>1:
   on=pairs[i-1]['start']
   for typ in ('Text','Shade'):
    txt=bpy.data.objects[typ+' | Study | '+k]
    # Replace the opening key itself. A later override flashed both names
    # at full strength before either language had been introduced here.
    strength=.84 if typ=='Shade' else 1.
    opacity(txt,[(t,v*strength) for t,v in ((33.95,.56),(on-.4,.56),(on+.33,.98))])
  mark('Bearing • '+k,TRAIN,p,zero,.25,tint(tones[k],.61),fade(33.27,34.05,56.99,57.86))
 for i,row in enumerate(pairs):
  for j,k in enumerate(row['languages']):
   pin=bpy.data.objects['Mean | '+k]
   time=row['start']+j*.92
   pulse=mark('Read %s.%s'%(i,j),TRAIN,pin,zero,.31,tones[k],fade(time-.22,time+.04,time+.52,time+.93,.67))
   size(pulse,[(time-.21,.18),(time+.24,.71),(time+.77,.28)])

def relationship(index,row,at,begin,end,reprise=False):
 # Means and their remaining joint freedom are the pre-existing model.
 # Give each sentence its own nearby direction. Only the matched examples
 # draw inward on the sphere. The different language identities stay put.
 a,b=row['languages']
 name=('Recall' if reprise else 'Evidence')+' | '+a+' / '+b
 def pins(f):
  t=(f-1)/30
  p,q=at(a,f),at(b,f)
  if reprise:
   amount=.083*ramp(t,begin+.4,begin+1.84)
  else:
   # Draw the clasp before loading it. Recover only the last few percent
   # of the pull and let the final observation finish the adjustment.
   release=[1.49,1.34,1.46][index]
   take=ramp(t,begin+.30,begin+release)
   recoil=ramp(t,begin+release,begin+1.84)
   amount=(.144,.126,.149)[index]*(take*1.065-recoil*.065)
   amount+=.009*ramp(t,53.55,54.73)
  return (norm(p.lerp(q,amount))*p.length,norm(q.lerp(p,amount))*q.length)
 def point(f,u):
  t=(f-1)/30
  pa,pb=pins(f)
  slack=1.-.86*ramp(t,begin+.55,begin+2.23) if reprise else 1.-ramp(t,begin-.15,begin+.56)
  if reprise:
   height=[7.1,-4.1,1.24][index]+slack*2.
  elif index==0:
   height=7.16+slack*3.4-14.58*ramp(t,46.61,48.97)
  elif index==1:height=-1.89-slack*2.52
  else:height=.91+slack*2.4
  # Flat tangent at midspan. The line is the actual underline.
  crown=1.-abs(2*u-1)**((7 if index==1 else 5) if reprise else (10,9,8)[index])
  v=pa.lerp(pb,u)
  v.y+=(height+(pa.y-pb.y)*(u-.5))*crown
  v.z+=row['bend'][2]*crown
  return v
 on=begin-.38 if not reprise else begin
 env=fade(on,on+.54,end-.76,end,(.73 if index==0 else .38) if reprise else .94)
 if not reprise and index<2:
  next_on=details['pairs'][index+1]['start']
  env[2:3]=[(next_on-.59,.94),(next_on+.04,.51),(end-.76,.51)]
 cells=40 if reprise else 64
 path=stroke(name,TRAIN,map0,[point(frame(on),j/cells) for j in range(cells+1)],
        tint(tones[b],.50),.104 if not reprise else .061,env,(on,begin+(.68 if reprise else .28)))
 path['source_pair']=index
 path['examples']=json.dumps(row['lines'],ensure_ascii=False)
 path.shape_key_add(name='Loose')
 # Co-sample both terminals and the spline through the speech remap.
 step=3 if reprise else 2
 for f in range(frame(on),frame(end)+step+1,step):
  sk=path.shape_key_add(name='Sample '+str(f))
  for j,v in enumerate(sk.data):v.co=point(f,j/cells)
  for dt,val in [(-step,0),(0,1),(step,0)]:
   sk.value=val;sk.keyframe_insert(data_path='value',frame=f+dt)
 for fc in path.data.shape_keys.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 for j,k in enumerate((a,b)):
  n=('Reprise' if reprise else 'Sentence')+' tip | '+str(index)+' | '+k
  short=arrow(n,TRAIN,map0,zero,tips[k],boost(tones[k],1.32),.101,1,.32)
  allparts(short,env)
  for f in range(frame(on),frame(end)+2,2):
   v=pins(f)[j]
   width=1. if reprise else 1.42
   morph(short,(f-1)/30,zero,v,.088*width,.96*width,.322*width)
  if reprise:continue
  # An unpulled tip remains briefly in view. Each swept segment follows
  # the exact 3D bearing of the corresponding sentence, in its own ink.
  left=frame(begin+.30)
  right=frame(begin+[1.49,1.34,1.46][index])
  previous=pins(left)[j]
  trace='Trace %d | %s'%(index,k)
  ghost=arrow(trace,TRAIN,map0,zero,previous,tint(tones[k],.37),.077,1.30,.465)
  allparts(ghost,fade(begin+.15,begin+.47,begin+1.67,begin+2.59,.38))
  sweep=[pins(f)[j] for f in range(left,right+1)]
  track=stroke(trace+' • sweep',TRAIN,map0,sweep,tint(tones[k],.34),.054,
       fade(begin+.28,begin+.68,begin+1.71,begin+2.42,.67))
  # The length fraction must follow the existing tip acceleration, even
  # where a spoken marker retimes adjacent keys unequally.
  lengths=[0.]
  for u,v in zip(sweep,sweep[1:]):lengths.append(lengths[-1]+(v-u).length)
  for n,d in enumerate(lengths):
   kf(track.data,'bevel_factor_end',left+n,max(.0001,d/lengths[-1]))
  clasp=mark(trace+' • clasp',TRAIN,map0,zero,.22,pale,
       fade(begin+.13,begin+.32,begin+1.58,begin+2.04,.95))
  for f in range(frame(begin),frame(begin+2.15)+1):
   kf(clasp,'location',f,pins(f)[j])
  size(clasp,[(begin+.13,.11),(begin+.33,.29),(begin+.74,.16),
              (begin+1.29,.15),(begin+1.52,.29),(begin+1.95,.12)])
 marks=[begin] if reprise else [54.03+index*.54]
 if index==0 and not reprise:marks+= [40.93,45.62]
 for j,start in enumerate(marks):
  dot0=mark(name+' • '+str(j),TRAIN,map0,zero,.24,pale,fade(start,start+.17,start+.88,start+1.19))
  for f in range(frame(start),frame(start+1.22)+1):
   u=ramp((f-1)/30,start,start+.92)
   kf(dot0,'location',f,point(f,u))
 return point

def inscription(index,row,point,reprise=False):
 # Follow the evaluated center of the physical curve, with fixed optical
 # weight and horizontal baselines through the orbit. The first sentence
 # continues into the calculator without reappearing on another card.
 name='Reprise' if reprise else 'Evidence'
 h=sheet(name+' • text '+str(index),TRAIN,640,360)
 if not reprise and not index:carrier=sheet('Parallel evidence',TRAIN,974,362)
 start=(77.12 if reprise else [33.58,48.75,51.23][index])
 finish=81.99 if reprise else (57.87 if index==0 else 56.10)
 for j,(line,k) in enumerate(zip(row['lines'],row['languages'])):
  root=anchor(name+' phrase %d.%d'%(index,j),zero,TRAIN,h)
  px=41 if reprise else (51 if not index else 44)
  sign=1-2*j;lead=start+j*.31
  first=(index==j==0 and not reprise)
  off=56.6 if not reprise and index==0 else finish
  if first:
   root.parent=carrier
   px=54
  win=fade(lead,lead+.50,off-.73,off)
  if first:win=fade(lead,lead+.5,details['calculation']['resolve']-.29,details['calculation']['resolve']+.04)
  if not reprise and index<2:
   next_on=details['pairs'][index+1]['start']
   win[2:2]=[(next_on-.59,1.),(next_on+.04,.60),(55.29,.60)]
   if first:win.insert(-2,(56.08,1.))
   else:win[-2]=(off-.73,.60)
  text=caption(name+' %s.%s'%(index,j),TRAIN,root,line,(0,0,4),px,tint(tones[k],.58 if first else .51),win)
  text['translation_pair']=index
  # Quiet the background shafts locally where they would show through
  # the inscription. Preserve the link between the two baselines.
  if first:
   plate('Travel • legibility',TRAIN,root,(0,0,1),337,48,22,(.0035,.018,.029,1),fade(33.58,34.08,57.13,57.68,.88))
  if not first:
   w=(row['width'][j]*2+18)*px/(54 if not index else 45)
   plate('Ink ground %s.%d.%d'%(name,index,j),TRAIN,root,(0,0,1),
         w,.92*px,.45*px,(.0035,.018,.029,1),[(t,min(.95,1.47*a)) for t,a in win])
  for f in range(frame(start)-1,frame(finish)+3,2):
   t=(f-1)/30
   x,y=pixel(t,point(f,.5))
   offset=sign*(29 if reprise else (35 if not index else 32))
   pos=V((x-640,360-y+offset,7))
   scale=1.
   if first:
    if t>=57.28:break
    u=ramp(t,55.88,57.20)
    pos=(pos+V((-334,2,0))).lerp(V((0,174,7)),u)
    scale=interp(.95,.84,u)
   kf(root,'location',f,pos)
   kf(root,'scale',f,(scale,)*3)
  if first:
   keys(root,'location',[(57.41,(0,174,7)),(60.24,(-334,181,7)),(61.36,(-334,181,7)),(62.79,(-334,165,7))])
   size(root,[(57.41,.84),(60.24,63/54)])
def create():
 pairs=details['pairs']
 assert all(set(row['languages']) & set(sum((v['languages'] for v in pairs[:i]),[]))
            for i,row in enumerate(pairs) if i)
 page()
 at=pivot()
 observations(pairs)
 h=sheet('Pair count',TRAIN,640,653)
 for txt,win in [('One pair',fade(40.27,41.09,47.6,48.1)),('Many pairs',fade(48.24,49.16,56.4,57.02))]:
  caption(txt,TRAIN,h,txt,(0,0,3),51,pale,win)
 for i,row in enumerate(pairs):
  point=relationship(i,row,at,row['start'],56.18 if i else 56.78)
  inscription(i,row,point)
  recall=relationship(i,row,at,76.98+i*1.11,82.81,True)
  if not i:inscription(i,row,recall,True)
