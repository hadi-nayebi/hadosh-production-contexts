"""Bring each sector into focus separately, then disperse to the Unit 8 opening."""
exec((P/'accents07.py').read_text())
family=[
 ('from nature',['wood','stone'],68.34,70.46,(1091,463)),
 ('things people make',['boat','house','brick'],70.48,72.98,(198,191)),
 ('how we describe them',['size','age','speed'],73.02,75.56,(1045,112)),
 ('things people do',['patrol','sport','transport'],75.95,78.88,(254,590))]
accents={
 'wood':(68.8,65,9),'stone':(69.55,87,0),'boat':(70.59,-87,-52),'house':(70.98,-75,6),'brick':(71.58,-75,13),
 'size':(73.18,-7,-34),'age':(73.6,24,-46),'speed':(74.15,72,-3),'patrol':(76.24,-66,10),'sport':(76.75,38,29),'transport':(77.55,113,21)}
for text,items,a,b,xy in family:
 bracket(text,items,b-.07,80.13)
 label('family '+text,text,xy,(29 if text.startswith('how') else 36),ink,b-.32,80.28,'Caveat',.48,.48)
 for k in items:
  cue,dx,dy=accents[k]
  # Only label the emerging neighborhood as it settles.
  # A word waits by its destination, readable throughout the last part
  # of the movement. It must not skate across the other incoming words.
  at=max(cue-.06,cuts[k][1]-.72) if k in cuts else cue
  landing=cuts[k][1] if k in cuts else cue
  label(k+' family', 'boats' if k=='boat' else k,lambda t:loc2(k,max(t,landing),dx,dy),25,mix(palette[k],ink,.28),at,b,enter=.26,leave=.27)
  focuslight(main[k],k,cue+.21,.76)
for k,ar in arrows.items():
 c=palette[k]
 def power(t):
  obj=next((g for _,g,a,b,_ in family if a<=t<=b),None)
  if obj is None or k in obj:return 1
  return .31
 blendseq=json.loads(ar[0].get("attention","[]"))+[(66.86,1)]
 for _,group0,a,b,xy in family:
  v=1 if k in group0 else (.18 if k not in ['water','glass'] else .075)
  blendseq.extend([(a+.18,v),(b-.1,v)])
 blendseq.extend([(79.26,.93 if k not in ['water','glass'] else .15),(80.32,1),(87.33,1)])
 for z in ar:tint(z,[(t,tuple(v*x for x in c)) for t,v in blendseq])
# Give the outer rays a subtle depth cue. The sphere itself belongs to the next scene.
rng=Random(7724);seeds=[]
order=[2,13,9,8,3,24,6,18,15,1,4,14,22,7,11,10,5,12,16,26,19,0,21,17,23,27,20,25]
assert sorted(order)==list(range(28))
for i in range(28):
 v=V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1))).normalized()
 col=palette[list(main)[i%13]]
 # Visible launches grow a little closer together, through the last frame.
 rank=order.index(i)/27
 startat=82.89+3.49*(1-(1-rank)**1.22)
 finish=83.94+3.36*(1-(1-rank)**1.19)
 p=point('Seed end %02d'%i,base+v*R)
 motion(p,[(t,base+v*(R*(.0001+.9999*factor(t,startat,finish)))) for t in sample(startat,finish,1)])
 d=dup('Mean • shaft','Seed %02d'%i,mix(col,ink,.43),'08 • Further directions')
 shaft(d,far,p,[(F(startat),.0018),(F(startat+.38),.0057),(F(finish),.00231)])
 strength=.10+.165*rng.random()
 fade(d,[(startat,0),(startat+.31,max(.68,strength)),(finish,strength),(87.4,strength)])
 spot=mix(col,ink,.49)
 amp=.29 if i in [2,7,8,13,15,18,24] else .92
 dot('Rising point %02d'%i,p,spot,[(startat,.002),(startat+.32,.019),(finish-.23,.016),(finish,.004)],[(startat,0),(startat+.28,amp),(finish-.25,amp*.85),(finish,0)])
 seeds.append((d,p))
# The final frame and camera hold for Unit 8. Extra names enter only after narration.
finalLabel={'house':(-74,14),'boat':(-74,-6),'wood':(69,7),'brick':(-69,10),'stone':(30,-43),'size':(-46,-17),'age':(53,0),'patrol':(13,29),'sport':(71,0),'speed':(66,-11),'transport':(101,6)}
for i,(k,(x,y))in enumerate(finalLabel.items()):
 a=81.62 if k in ['size','boat','house','wood','transport','patrol']else 84.94+.153*i
 def shown(t):
  u,v=loc2(k,t,x,y)
  return u,max(42,min(674,v))
 label('end '+k,'boats' if k=='boat'else k,shown,(22 if k in ('stone','wood','house','boats','boat')else 25),mix(palette[k],ink,.46),a,89.0,enter=.37)
