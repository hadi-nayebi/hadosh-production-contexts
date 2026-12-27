"""Read a word where its own drawing emerges. Reveal two distinctions and a tie."""
# Each drawing is already anchored to a measured point. Reference the transformed base.
for i,r in enumerate(rows):
 w=r['word'];x,y=positions[i]
 if i==5:x,y=342,357
 pos=(x,y+27)
 a=14.22+(.067*i)
 b=(34.38 if i in (0,2) else (23.52 if i in (1,11) else 17.74))
 if i in (0,2):b=17.62
 tag5('word '+w,w,pos,inks[i],a,b,enter=.33)
 if i in (0,2):
  obj=tag5('word compare '+w,w,pos,inks[i],23.91 if i==0 else 24.68,34.43,enter=.42)
  # One pointer per word runs to exactly the same head.
  anchor=point('Above shared tip '+w,house+X*((x-640)/6875.38457)+Y*((360-y-48)/6875.38457))
  G._line('Term to tip '+w,anchor,tips[i],sc,group('03 • Coordinate guide'),(6,4,0),G._axis_material(),inks[i],[(F(ts(t)),v)for t,v in [(24.67+i*.13,0),(25.4+i*.13,.92),(33.9,.91),(34.24,0)]],pixels=1.9)
def ruler(id,a,b,c,t0,settle,t1,alpha=.87):
 a=point('Rule '+id+' start',a)
 end=point('Rule '+id+' end',a.location)
 path(end,'location',Q5([(t0,a.location.copy()),(settle,b)]))
 G._line('Read '+id,a,end,sc,group('03 • Coordinate guide'),(7,6,1),G._axis_material(),c,[(F(ts(t)),v)for t,v in [(t0,0),(t0+.32,alpha),(t1-.32,alpha),(t1,0)]],pixels=1.68)
 dot('Seat '+id,end,c,Q5([(t0,.0002),(settle,.00094),(settle+.27,.00053),(t1,.0001)]),Q5([(t0,0),(settle,.95),(t1-.31,.92),(t1,0)]))
mint=(.58,1,.87);ice=(.56,.86,1.)
# Two separate questions. Follow the size guide, then read each end of era.
for i,axis,t0,b,c in [(3,X,15.34,17.4,mint),(8,X,15.55,17.4,mint),(1,Y,19.97,23.21,ice),(11,Y,21.33,23.27,ice),(0,X,25.1,29.21,mint),(2,Y,25.98,29.21,ice)]:
 p=anchors[i];target=p-axis*((p-house).dot(axis))
 ruler('read '+str(i),p,target,c,t0,t0+.76,b)
 flash('Match '+str(i),tips[i],c,.00126,ts(t0+.10),ts(t0+1.2)-ts(t0))
tag5('cue larger','large',(718,89),mint,15.89,17.55)
tag5('cue smaller','small',(632,663),mint,16.04,17.52)
tag5('cue earlier','long ago',(152,512),ice,20.48,23.36)
tag5('cue later','today',(1110,512),ice,21.93,23.36)
tag5('cue same size','same size',(747,221),mint,25.78,29.22)
tag5('cue same era','same century',(427,412),ice,26.82,29.22)
outline('Two words one point',tips[0],ink,.00346,ts(27.34),ts(34.24),.28)
aura('Shared location',tips[0],gold,.00476,ts(27.63),ts(34.04),.91)
flash('Thicker walls',tips[0],inks[0],.00142,ts(33.62),.41)
# Axis labels travel with the plane and stay visible through the new reading.
for suffix,caption,fixed,goal,c,at in [('Era','ERA',(1193,338),(1080,249),ice,17.74),('Size','SIZE',(640,51),(180,52),mint,15.67)]:
 def xylabel(t):
  return tuple(interp(a,b,hinge(t))for a,b in zip(fixed,goal))
 tag5(suffix,caption,xylabel,c,at,43.94,'Oswald',27)
# Defense scale is centered on the mean. Only strength, never price or construction data.
def atlevel(score):return house+N*((score-mean[2])*units[2])
for sign,score in [(-1,0),(1,10)]:
 p=point('Defense axis '+str(sign),house)
 path(p,'location',Q5([(34.71,house+N*.00002*sign),(37.11,atlevel(score))]))
 G._line('Defense stem '+str(sign),plane,p,sc,group('03 • Coordinate guide'),(10,8,1),G._axis_material(),ink,[(F(ts(t)),v) for t,v in [(34.73,0),(37.14,.89),(43.71,.9),(43.91,0)]],pixels=1.77)
for j in range(11):
 w=7 if j%5 else 12
 pos=atlevel(j)
 pt=filament('Level '+str(j),[pos-rot('Z',0)@(samples[F(20)][1]@V((w*.00015,0,0))),pos+samples[F(20)][1]@V((w*.00015,0,0))],ink,.000131)
 fade(pt,Q5([(36.61+.064*j,0),(36.91+.064*j,.92),(43.66,.65),(43.93,0)]))
 if j%5==0:
  sx,sy=screen(pos,22.8)
  tag5('level '+str(j),str(j),(sx+32,sy) if j else (sx-39,sy+16),ink,37.42,43.91,enter=.33)
tag5('Third axis','DEFENSE',(640,52),ink,36.84,43.91,'Oswald',29)
for i,dx,dy,at in [(0,-91,-14,35.11),(2,-100,25,35.21),(4,-98,-10,42.33)]:
 w=rows[i]['word'];score=rows[i]['defense']
 def unroll(t):
  z=curve(tips[i],'location',0)
  p=animated_xyz(tips[i],'location',F(t))
  sx,sy=screen(p,t)
  return sx+dx,sy+dy
 # On the plane the two labels flank the same arrow. Separate the
 # labels as the camera turns. The numbers follow once the scale is live.
 if i!=4:
  def pre(t):
   u,v=unroll(t);u+=54*ease(t,ts(38.02),ts(39.0))
   return (u,v-31) if i==0 else (u+133-37*ease(t,ts(37.39),ts(38.38)),v-111)
  tag5('association preparing '+w,w,pre,inks[i],at,38.61)
 def settle(t):
  u,v=unroll(t)
  if i==0:return (u+36,v-38)
  if i==2:return (u-20,v-7)
  return (u-20,v+8)
 tag5('association score '+w,w+'  '+str(score),settle,inks[i],39.67 if i!=4 else at,43.91)
 flash('Read defense '+w,tips[i],inks[i],.00116,ts(40.72 if i!=4 else 42.61),ts(43.9)-ts(42.64))
