"""Local material reading in movie seconds, after the fixed-coordinate wood lift.
The word tip controls, camera and origin survive the change of question. Each
colored center is also the bearing copied into the larger map in concepts07.
"""
table=B.spec(str(S),'material-examples')['words']
slot={'wood':(7,238,350,48.66,49.64),'stone':(0,990,131,50.45,51.07),'brick':(10,1018,504,52.07,52.78)}
assert set(table)=={r['word'] for i,r in enumerate(rows)if i not in (1,6,11)}
assert sum((V(item['delta'])for item in table.values()),V()).length<1.e-6
for k,d in ideas.items():
 group0=[V(item['delta']) for item in table.values() if item['example']==k]
 assert len(group0)==3 and (sum(group0,V())/3-d).length<1.e-6
def keys_now(o,path,idx,at):
 old=curve(o,path,idx)
 keys(o,path,idx,[(pt.co.x,pt.co.y)for pt in old.keyframe_points if pt.co.x<1319]+at)
for i,r in enumerate(rows):
 n=f'Home {i:02d}';word=r['word'];tip=tips[i];item=table.get(word)
 target=house+V(item['delta']) if item else house+(anchors[i]-house)*.08
 p=animated_xyz(tip,'location',1319)
 # Use the same continuous interpolation across every word to retain the center.
 # Unused senses dissolve before leaving the old map.
 if not item:
  other=[j for j in (1,6,11)]
  avg0=sum((anchors[j]-house for j in other),V())/3
  target-=avg0*.08
 for j in range(3):keys_now(tip,'location',j,[(1319,p[j]),(1351,p[j]),(1447,target[j]),(1620,target[j])])
 tip['material_example']=item['example'] if item else ''
 groupkey=item['example'] if item else ''
 primary=item and slot[groupkey][0]==i
 for part in ('head','shaft','approach'):
  o=ob(n+' | approach')if part=='approach' else ob(f'House {i:02d} • '+part)
  if not item:
   if part=='approach':
    values(o,'color',3,[(44.0,0),(60.0,0)])
   else:keys_now(o,'color',3,[(1319,curve(o,'color',3).evaluate(1319)),(1350,0),(1740,0)])
   continue
  c=palette[groupkey]
  if part=='approach':
   for j in range(3):o.color[j]=c[j]
   values(o,'color',3,[(54.16,.91 if primary else .54),(54.5,.9 if primary else .54),(56.39,.65 if primary else .36),(58.33,.46 if primary else .15),(60.0,0)])
  else:
   old=curve(o,'color',3).evaluate(1319)
   a=slot[groupkey][3]
   pulse=1 if primary else .72
   weight=.91 if primary else .54
   keys_now(o,'color',3,[(1319,old),(1349,.81),(1445,.82 if primary else .46),(F(a-.12),weight),(F(a+.45),pulse),(1616,weight),(1664,weight),(1710,.4),(1775,.0)])
   tint(o,[(44.55,palette['word '+word]),(47.69,c)])
# Create local labels on a true-time hold. The analytic camera stays in the same
# orientation throughout. Restore the design lookup for the curved return.
prior=samples; priorend=end
samples={f:initial(29.25) for f in range(1,3161)};end=3160
label('reading material question','MATERIAL',(285,70),30,ink,45.75,48.45,'Oswald',.49,.42)
for key,(ix,cx,cy,a,hit) in slot.items():
 w=rows[ix]['word'];col=palette[key];b=54.09
 name='Home %02d'%ix
 parts=[ob(name+' | '+p) for p in ('rim','line','gold','detail')]
 pts=[V(v) for part in parts for v in part.bound_box]
 center0=V([(max(p[j]for p in pts)+min(p[j]for p in pts))/2 for j in range(3)])
 span=max(max(v[i]for v in pts)-min(v[i]for v in pts)for i in (0,1))
 plate=empty('Associated word | '+key,g='02 • Fleet');plate.parent=cam
 pp=.0000124;k=141/span
 plate.location=((cx-640)*pp,(360-cy)*pp,-1280*35/36*pp)
 plate.rotation_mode='QUATERNION'
 path(plate,'rotation_quaternion',[(a-.39,rot('Y',-11)),(b,rot('Y',11))])
 size(plate,[(a-.41,.85*pp*k),(a+.04,pp*k),(b-.32,pp*k),(b,.96*pp*k)])
 for p0 in parts:
  p=dup(p0.name,'Associated | '+p0.name,(1,.74,.36) if p0.name.endswith('gold') else mix(col,ink,.18),'02 • Fleet')
  p.parent=plate;p.location=-center0;fade(p,[(a-.42,0),(a,.98),(b-.53,.97),(b,0)])
 label('association '+key,w,(cx,cy+(103 if ix==10 else 95)),25,mix(col,milk,.29),a,b,enter=.40,leave=.33)
 label('local '+key,key,{'wood':(444,497),'stone':(619,106),'brick':(710,642)}[key],28,mix(col,ink,.26),hit-.08,b,'Lora',.37,.27)
 flash('Material '+key,tips[ix],col,.00133,hit,.77)
samples=prior;end=priorend
