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
  settled=ramp(t,begin+.4,begin+1.84)
  if not reprise:settled=.64*settled+.36*ramp(t,51.52,54.73)
  amount=(.083 if reprise else .134)*settled
  return (norm(p.lerp(q,amount))*p.length,norm(q.lerp(p,amount))*q.length)
 def point(f,u):
  t=(f-1)/30
  pa,pb=pins(f)
  slack=1.-.86*ramp(t,begin+.55,begin+2.23)
  if reprise:
   height=[7.1,-4.1,1.24][index]+slack*2.
  elif index==0:
   height=6.75+slack*3.14-14.58*ramp(t,46.61,48.97)
  elif index==1:height=-1.89-slack*2.52
  else:height=.66+slack*1.56
  # Flat tangent at midspan. The line is the actual underline.
  crown=1.-abs(2*u-1)**(7 if index==1 else 5)
  v=pa.lerp(pb,u)
  v.y+=(height+(pa.y-pb.y)*(u-.5))*crown
  v.z+=row['bend'][2]*crown
  return v
 on=begin-.38 if not reprise else begin
 env=fade(on,on+.54,end-.76,end,(.73 if index==0 else .38) if reprise else .94)
 path=stroke(name,TRAIN,map0,[point(frame(on),j/40) for j in range(41)],
        tint(tones[b],.50),.072 if not reprise else .061,env,(on,begin+.68))
 path['source_pair']=index
 path['examples']=json.dumps(row['lines'],ensure_ascii=False)
 path.shape_key_add(name='Loose')
 for f in range(frame(on),frame(end)+4,3):
  sk=path.shape_key_add(name='Sample '+str(f))
  for j,v in enumerate(sk.data):v.co=point(f,j/40)
  for dt,val in [(-3,0),(0,1),(3,0)]:
   sk.value=val;sk.keyframe_insert(data_path='value',frame=f+dt)
 for fc in path.data.shape_keys.animation_data.action.fcurves:
  for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 for j,k in enumerate((a,b)):
  n=('Reprise' if reprise else 'Sentence')+' tip | '+str(index)+' | '+k
  short=arrow(n,TRAIN,map0,zero,tips[k],boost(tones[k],1.32),.101,1,.32)
  allparts(short,env)
  for f in range(frame(on),frame(end)+2,2):
   v=pins(f)[j];morph(short,(f-1)/30,zero,v,.088,.96,.322)
 marks=[begin] if reprise else [begin,54.03+index*.54]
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
  text=caption(name+' %s.%s'%(index,j),TRAIN,root,line,(0,0,4),px,tint(tones[k],.58 if first else .51),win)
  text['translation_pair']=index
  # Quiet the background shafts locally where they would show through
  # the inscription. Preserve the link between the two baselines.
  if first:
   plate('Travel • legibility',TRAIN,root,(0,0,1),337,48,22,(.0035,.018,.029,1),fade(55.57,55.96,57.13,57.68,.88))
  if (not first and j) or reprise:
   w=(row['width'][j]*2+18)*px/(54 if not index else 45)
   plate('Ink ground %s.%d.%d'%(name,index,j),TRAIN,root,(0,0,1),
         w,.92*px,.45*px,(.0035,.018,.029,1),[(t,.83*a) for t,a in win])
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
