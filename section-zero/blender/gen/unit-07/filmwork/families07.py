"""Bring each sector into focus separately, then disperse to the Unit 8 opening."""
family=[
 ('from nature',['wood','stone'],68.58,70.32,(1056,585)),
 ('things people make',['boat','house','brick'],70.36,72.92,(212,81)),
 ('how we describe them',['size','age','speed'],72.98,75.82,(1049,89)),
 ('things people do',['patrol','sport','transport'],75.92,79.93,(217,608))]
accents={
 'wood':(68.8,65,9),'stone':(69.64,78,9),'boat':(70.59,-87,-52),'house':(70.98,-75,6),'brick':(71.58,-75,13),
 'size':(73.18,-7,-34),'age':(73.6,36,-7),'speed':(74.15,72,-3),'patrol':(76.24,-66,10),'sport':(76.75,38,29),'transport':(77.48,57,60)}
for text,items,a,b,xy in family:
 label('family '+text,text,xy,34,ink,b-.67,80.37,'Caveat',.51,.48)
 for k in items:
  cue,dx,dy=accents[k]
  # Only label the emerging neighborhood as it settles.
  tag(k,dx,dy,max(cue+.08,cuts[k][1]-.65) if k in cuts else cue,b+.04,'boats'if k=='boat'else k,23)
  focuslight(main[k],k,cue+.21,.76)
for k,ar in arrows.items():
 c=palette[k]
 def power(t):
  obj=next((g for _,g,a,b,_ in family if a<=t<=b),None)
  if obj is None or k in obj:return 1
  return .31
 blendseq=[(66.86,1)]
 for _,group0,a,b,xy in family:
  v=1 if k in group0 else .25
  blendseq.extend([(a+.18,v),(b-.1,v)])
 blendseq.extend([(80.32,1),(87.33,1)])
 for z in ar:tint(z,[(t,tuple(v*x for x in c)) for t,v in blendseq])
# Give the outer rays a subtle depth cue. The sphere itself belongs to the next scene.
rng=Random(7724);seeds=[]
for i in range(28):
 v=V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1))).normalized()
 col=palette[list(main)[i%13]]
 startat=83.08+(i%9)*.119
 p=point('Seed end %02d'%i,base+v*R)
 d=dup('Mean • shaft','Seed %02d'%i,mix(col,ink,.43),'08 • Further directions')
 shaft(d,far,p,[(1,.00231)])
 strength=.10+.165*rng.random()
 fade(d,[(startat,0),(startat+1.05,strength),(87.4,strength)])
 seeds.append((d,p))
# The final frame and camera hold for Unit 8. Extra names enter only after narration.
finalLabel={'house':(-74,14),'boat':(-74,-6),'wood':(69,7),'brick':(-69,10),'stone':(30,-43),'size':(-46,-17),'age':(53,0),'patrol':(13,29),'sport':(71,0),'speed':(66,-11),'transport':(101,6)}
for i,(k,(x,y))in enumerate(finalLabel.items()):
 a=81.62 if k in ['size','boat','house','wood','transport','patrol']else 85.96+.055*i
 def shown(t):
  u,v=loc2(k,t,x,y)
  return u,max(42,min(674,v))
 label('end '+k,'boats' if k=='boat'else k,shown,(22 if k in ('stone','wood','house','boats','boat')else 25),mix(palette[k],ink,.46),a,89.0,enter=.37)
