"""Two different questions about brick, followed by the three human actions."""
exec((P/'accents07.py').read_text())
# Inside the tips, a fine partial arc makes membership visible without moving the names.
for text,items,a,b,xy,enter,leave in [
 ('build with',['wood','brick','stone'],69.83,72.27,(1026,217),69.84,72.08),
 ('we make',['boat','brick','house'],73.46,75.94,(197,197),72.74,76.3),
 ('we do',['patrol','sport','transport'],77.87,80.30,(307,553),76.73,80.32)]:
 bracket(text,items,a,b)
 label('ask '+text,{'build with':'What can we build with?', 'we make':'What do we make?', 'we do':'What do we do?'}[text],(264 if text=="we make" else 640,48),30,ink,{'build with':69.13,'we make':72.22,'we do':76.57}[text],leave,'Lora',.25,.24)
def on_rim(t):
 x,y=loc2('brick',t,0,0)
 a=math.atan2(360-y,x-640)
 rx=math.cos(a);ry=math.sin(a)
 return 640+355*rx,360-309*ry
label('brick changes family','brick',on_rim,29,mix(palette['brick'],milk,.4),63.9,75.69,enter=.39,leave=.42)
focuslight(main['brick'],'brick',65.22,3.0)
aura('Same brick',main['brick'],palette['brick'],.077,64.0,75.73,.87)
for k,dx,dy,a,b,at in [
 ('wood',79,8,69.96,71.73,70.18),
 ('stone',92,-6,70.65,71.73,70.77),
 ('house',-88,7,74.14,75.92,74.38),
 ('boat',-68,-29,74.64,75.94,74.96),
 ('patrol',-85,7,77.01,80.19,77.25),
 ('sport',0,42,77.82,80.18,78.14),
 ('transport',127,13,78.37,80.22,78.76)]:
 tag(k,dx,dy,a,b,'boats' if k=='boat' else k,h=26)
 focuslight(main[k],k,at,.84)
# Direct attention to the active question and let the prior group recede.
for k,ar in arrows.items():
 c=palette[k]
 blendseq=json.loads(ar[0].get("attention","[]"))+[(66.72,1 if k in ('brick',) else .36)]
 for group0,a,b in [
   (('brick',),67.5,68.34),
   (('wood','stone','brick'),69.32,71.52),
   (('brick',),72.22,72.54),
   (('boat','house','brick'),73.43,75.54),
   (('patrol','sport','transport'),76.54,79.09)]:
  v=1 if k in group0 else (.22 if k not in ['water','glass'] else .10)
  blendseq.extend([(a,v),(b,v)])
 blendseq.extend([(79.96,.87 if k not in ('water','glass') else .49),(80.87,1),(87.33,1)])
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
 if k=='wood':a=82.96
 def shown(t):
  u,v=loc2(k,t,x,y)
  return u,max(42,min(674,v))
 label('end '+k,'boats' if k=='boat'else k,shown,(22 if k in ('stone','wood','house','boats','boat')else 25),mix(palette[k],ink,.46),a,89.0,enter=.37)
