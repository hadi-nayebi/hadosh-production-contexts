"""Animate the twelve inherited words in place, on the original R8 grid.
All times below are measured on the final narration clock. No recap objects.
"""
model=B.spec(str(S),'material-examples')
table=model['words']
assert set(table)=={r['word'] for r in rows}
assert sum((V(item['delta'])for item in table.values()),V()).length<1.e-6
for k,d in ideas.items():
 members=[V(item['delta']) for item in table.values() if item['example']==k]
 assert len(members)==4 and (avg(members)-d).length<1.e-6
def carry(o,prop,j,first,pts,interp_type='BEZIER'):
 old=curve(o,prop,j)
 prev=[(pt.co.x,pt.co.y)for pt in old.keyframe_points if pt.co.x<first] if old else []
 keys(o,prop,j,prev+pts,interp_type)
def reveal(o,f,g):
 for attr in ['hide_render','hide_viewport']:
  carry(o,attr,0,f,[(f,0),(g+1,1)],'CONSTANT')
def lift(o,pairs,f=974):
 carry(o,'color',3,f,[(f,curve(o,'color',3).evaluate(f))]+pairs)
def vectors(o,field,pts,n=3):
 for j in range(n):carry(o,field,j,974,[(f,v[j])for f,v in pts],'LINEAR')
def pose_live(f):
 q=Quaternion([curve(cam,'rotation_quaternion',j).evaluate(f)for j in range(4)]).normalized()
 e=animated_xyz(cam,'location',f);lens=curve(cam.data,'lens',0).evaluate(f)
 return e,q,lens,curve(cam.data,'shift_y',0).evaluate(f)
# The artwork stays on each original tip control. As the map leans, clear
# the interior by spreading its existing perimeter drawings into two margins.
perimeter=[[0,4,5,1,3,6],[2,8,11,10,9,7]]
slots={i:(116+1048*side,79+109*j) for side,col in enumerate(perimeter)for j,i in enumerate(col)}
poses={f:pose_live(f) for f in list(range(974,1683,2))+[1683]}
# Axis title exits are on the movie clock, preserving their full reading time.
for axis,stop in [('Era',1368),('Size',1354),('Third axis',1393)]:
 o=ob('Type | '+axis)
 carry(o,'color',3,1151,[(1151,1),(stop-12,1),(stop,0)])
 reveal(o,1151,stop)
prior=samples;priorend=end
samples={f:initial(29.25)for f in range(1,3161)};end=3160
for i,r in enumerate(rows):
 n=f'Home {i:02d}';word=r['word'];tip=tips[i];item=table[word];key=item['example']
 c=palette[key];initial_color=palette['word '+word]
 p=animated_xyz(tip,'location',1319)
 target=house+V(item['delta'])
 # One shared interpolation parameter leaves the centroid at the hub on
 # every frame. The displacement is entirely parallel to the grid.
 assert abs((target-p).dot(N))<.000001
 for j in range(3):
  carry(tip,'location',j,1319,[(1319,p[j]),(1337,p[j]),(1449,target[j]),(1620,target[j])])
 tip['material_example']=key
 tip['score_order']=', '.join(model['axes']);tip['association_scores']=item['scores']
 pair=i in (7,3)
 emphasis=[(1319,.84),(1445,.91),(1454,.91),(1479,1 if pair else .45),(1562,1 if pair else .45),(1601,1 if key=='wood' else .34),(1628,.89 if key=='wood' else .25),(1662,.48 if key=='wood' else .19),(1710,.21),(1755,.13),(1795,0)]
 for part in ('head','shaft','approach'):
  o=ob(n+' | approach')if part=='approach' else ob(f'House {i:02d} • '+part)
  if part=='approach':
   for j in range(3):o.color[j]=c[j]
  else:tint(o,[(44.54,initial_color),(48.11,c)])
  carry(o,'color',3,1319,emphasis)
 parts=[ob(n+' | '+s)for s in ('rim','line','gold','detail')]
 pts=[V(v) for part in parts for v in part.bound_box]
 center0=V([(max(p[j]for p in pts)+min(p[j]for p in pts))/2 for j in range(3)])
 span=[max(v[j]for v in pts)-min(v[j]for v in pts)for j in range(2)]
 for o in parts:
  if not o.name.endswith('gold'):tint(o,[(44.54,homecolors[o.name]),(48.09,mix(c,ink,.16))])
  lift(o,[(1053,.96),(1185,.98 if i in (7,11) else .75),(1282,1 if i in (7,11) else .69),(1334,.91),(1454,.93),(1478,1 if pair else .57),(1560,1 if pair else .57),(1605,.92 if key=='wood' else .42),(1620,.85 if key=='wood' else .33),(1651,0)])
  reveal(o,974,1676)
 mount=mounts[i];mat=Matrix(start['homes'][i]['drawing']);h=mat.to_scale()[0];x,y=slots[i]
 tx=[];qt=[];sz=[];home=mat.translation
 for f,(e,q,l,sy)in poses.items():
  u=ease(f,974,1124)
  a=animated_xyz(tip,'location',f)
  # Ease from the precise inherited screen position, never teleport the ink.
  d=interp(-(Q.inverted()@(home-cam0)).z,.176,u)
  pp=36*d/(1280*l)
  x0,y0=positions[i]
  scale_px=interp(h*1280*35/(36*(cam0-house).length),min(86/span[0],51/span[1]),u)
  v=V((interp(x0,x,u),interp(y0,y,u)))
  bypass={5:(45,974,1025,1033,1102),6:(55,974,1046,1057,1124),2:(-56,974,1050,1066,1124),8:(-51,974,1047,1051,1124)}
  if i in bypass:
   amount,a0,b0,c0,d0=bypass[i]
   v.y+=amount*(ease(f,a0,b0)-ease(f,c0,d0))
  scl=pp*scale_px
  loc=e+q@V(((v.x-640)*pp,(360-v.y+1280*sy)*pp,-d))-a-q@center0*(scl*u)
  if f==974:loc=home-a;scl=h
  tx.append((f,loc));qt.append((f,q));sz.append((f,(scl,)*3))
 vectors(mount,'location',tx);vectors(mount,'rotation_quaternion',qt,4);vectors(mount,'scale',sz)
 # The same word objects from the opening return beside the drawings.
 text=ob('Type | word '+word);root=text.parent
 pp=.000012;px=x;py=y+49
 vectors(root,'location',[(1050,((px-640)*pp,(360-py)*pp,-1280*35/36*pp))])
 vectors(root,'scale',[(1050,(pp*(.94 if i!=5 else 1.074),)*3)])
 reveal(text,1050,1662)
 lift(text,[(1119,0),(1146,.94),(1326,.97),(1451,.97),(1478,.99 if pair else .70),(1558,.99 if pair else .70),(1605,.96 if key=='wood' else .64),(1620,.91 if key=='wood' else .60),(1645,0)])
 tint(text,[(44.44,inks[i]),(48.15,mix(c,ink,.35))])
 at=40.83 if i==7 else 42.52 if i==11 else 40.91
 lx=x-85 if x>640 else x+85
 face=ink if i in (7,11) else mix(inks[i],ink,.46)
 score=label('score '+word,str(r['wood']),(lx,y),28,face,at,44.33,enter=.44)
 if i not in (7,11):fade(score,[(39.3,0),(40.78,.82),(43.76,.67),(44.33,0)])
 if i in (7,11):
  pos=(839,122) if i==7 else (931,283)
  label('reading '+word,word+'  '+str(r['wood']),pos,26,inks[i],at,44.15,enter=.38)
# Two examples demonstrate proximity, while the entire field stays visible.
for i,at in [(7,48.72),(3,49.23)]:
 col=palette['wood']; word=rows[i]['word']
 label('pair '+word,word,(286,124) if i==7 else (307,243),25,mix(col,ink,.44),at,53.62,'Lora',.38,.4)
 flash('Find '+word,tips[i],col,.00072,at,1.21)
 ring=outline('Compare '+word,tips[i],mix(col,ink,.27),.0039,at-.16,53.35,.54)
 ring.rotation_quaternion=initial(29.25)[1]
for key,xy,a in [('wood',(467,63),46.96),('stone',(837,581),46.36),('brick',(932,221),47.33)]:
 c=palette[key]
 label('local '+key,key,xy,28,mix(c,ink,.24),a,54.40 if key=='wood' else 53.66,'Lora',.48,.44)
 center=point('Mean of words | '+key,house+ideas[key])
 # Only the four wood examples feed the first answer. At the later
 # distance the other local steps are enlarged along the *same* bearings.
 # Keep their rings on the actual magnified tips, without a second flash.
 if key=='wood':
  ring=outline('Mean mark | '+key,center,mix(c,ink,.42),.0036,53.71,55.38,.48)
  ring.rotation_quaternion=initial(29.25)[1]
  flash('Mean light | '+key,center,c,.00115,54.18,.86)
 else:
  on=59.94 if key=='stone' else 60.88
  step_tip=ob('Tip | small '+key)
  ring=outline('Mean mark | '+key,center,mix(c,ink,.40),.031,on,on+.95,.35)
  # The center control remains at the actual arithmetic mean. Only the
  # displayed ring follows its magnification at the new scale.
  pts=range(F(on),F(on+.95)+1)
  vec(ring,'location',[(f,animated_xyz(step_tip,'location',f)-center.location) for f in pts],'LINEAR')
  vec(ring,'rotation_quaternion',[(f,pose_live(f)[1]) for f in pts],'LINEAR')
samples=prior;end=priorend
