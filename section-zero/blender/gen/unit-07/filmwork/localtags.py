"""Keep the first map under the viewer. Words turn on beside the drawings already there."""
mint=(.58,1,.87);ice=(.56,.86,1.)
for i,r in enumerate(rows):
 w=r['word'];x,y=positions[i]
 if i==5:x,y=342,357
 pos=(x,y+27)
 # The named examples take precedence. The remaining names arrive during the
 # return from cave, before the scale words take their places.
 a={7:3.08,6:3.84,8:4.65,1:6.33,3:11.92}.get(i,10.51+.139*i)
 b=25.67 if i in (1,11) else 18.73
 tag6('word '+w,w,pos,inks[i],a,b,enter=.43)
 if i==7:
  tag6('cabin question',w,pos,inks[i],28.43,33.25,enter=.47)
for i,a in [(7,3.17),(6,3.9),(8,4.7),(1,6.47),(3,13.11),(8,14.15),(7,28.54)]:
 flash('Word light '+str(i)+' '+str(a),tips[i],inks[i],.0012,ts(a),ts(a+.83)-ts(a))
# A cue to the relative distance of cave from the common point. It stays
# anchored to its original position and never turns into another camera.
outline('Farther neighbor',tips[1],inks[1],.0034,ts(8.59),ts(11.44),.39)
aura('Hearth in cave',tips[1],gold,.00445,ts(10.55),ts(12.20),.91)
outline('Word to material',tips[7],inks[7],.0039,ts(29.54),ts(32.67),.5)
aura('Timber at cabin',tips[7],palette['wood'],.0057,ts(31.63),ts(33.46),1.0)
def ruler(id,a,b,c,t0,settle,t1,alpha=.87):
 a=point('Rule '+id+' start',a)
 end=point('Rule '+id+' end',a.location)
 path(end,'location',Q6([(t0,a.location.copy()),(settle,b)]))
 G._line('Read '+id,a,end,sc,group('03 • Coordinate guide'),(7,6,1),G._axis_material(),c,[(F(ts(t)),v)for t,v in [(t0,0),(t0+.32,alpha),(t1-.32,alpha),(t1,0)]],pixels=1.68)
 dot('Seat '+id,end,c,Q6([(t0,.0002),(settle,.00094),(settle+.27,.00053),(t1,.0001)]),Q6([(t0,0),(settle,.95),(t1-.31,.92),(t1,0)]))
mint=(.58,1,.87);ice=(.56,.86,1.)
# Both scale guides refer to the original twelve tip locations.
for i,axis,t0,b,c in [(3,X,15.42,18.62,mint),(8,X,15.73,18.62,mint),(1,Y,21.66,25.57,ice),(11,Y,23.21,25.57,ice)]:
 p=anchors[i];target=p-axis*((p-house).dot(axis))
 ruler('read '+str(i),p,target,c,t0,t0+.83,b)
 flash('Match '+str(i),tips[i],c,.00126,ts(t0+.26),ts(t0+1.52)-ts(t0))
tag6('cue larger','large',(718,89),mint,15.94,18.6)
tag6('cue smaller','small',(632,663),mint,15.85,18.6)
tag6('cue earlier','long ago',(152,512),ice,22.91,25.57)
tag6('cue later','today',(1110,512),ice,24.39,25.57)
# Axis labels travel with the plane and stay visible through the new reading.
for suffix,caption,fixed,goal,c,at in [('Era','ERA',(1193,338),(1125,139),ice,19.41),('Size','SIZE',(640,51),(180,52),mint,15.30)]:
 def xylabel(t):
  return tuple(interp(a,b,hinge(t))for a,b in zip(fixed,goal))
 tag6(suffix,caption,xylabel,c,at,43.94,'Oswald',27)
# Wood scale is centered on the mean. Only strength, never price or construction data.
def atlevel(score):return house+N*((score-mean[2])*units[2])
for sign,score in [(-1,0),(1,10)]:
 p=point('Wood axis '+str(sign),house)
 path(p,'location',Q6([(34.71,house+N*.00002*sign),(37.11,atlevel(score))]))
 G._line('Wood stem '+str(sign),plane,p,sc,group('03 • Coordinate guide'),(10,8,1),G._axis_material(),ink,[(F(ts(t)),v) for t,v in [(34.73,0),(37.14,.89),(43.71,.9),(43.91,0)]],pixels=1.77)
for j in range(11):
 w=7 if j%5 else 12
 pos=atlevel(j)
 pt=filament('Level '+str(j),[pos-rot('Z',0)@(samples[F(20)][1]@V((w*.00015,0,0))),pos+samples[F(20)][1]@V((w*.00015,0,0))],ink,.000131)
 fade(pt,Q6([(36.61+.064*j,0),(36.91+.064*j,.92),(43.66,.65),(43.93,0)]))
 if j%5==0:
  sx,sy=screen(pos,22.8)
  tag6('level '+str(j),str(j),(sx-32,sy) if j==5 else (sx+32,sy) if j else (sx-39,sy+16),ink,37.42,43.91,enter=.33)
tag6('Third axis','WOOD',(640,52),ink,36.84,43.91,'Oswald',29)
for i,at in [(7,40.07),(11,41.86)]:
 w=rows[i]['word'];score=rows[i]['wood']
 def unroll(t):
  p=animated_xyz(tips[i],'location',F(t))
  sx,sy=screen(p,t)
  return (sx-2,sy-50) if i==7 else (sx+143,sy+10)
 def ready(t):
  u,v=unroll(t)
  return (u,v+105) if i==7 else (u,v)
 tag6('association preparing '+w,w,ready,inks[i],34.45 if i==7 else 37.07,38.24 if i==7 else at-.46)
 tag6('association score '+w,w+'  '+str(score),unroll,inks[i],at,43.91)
 flash('Read wood '+w,tips[i],inks[i],.00123,ts(at+.34),ts(at+1.52)-ts(at))
