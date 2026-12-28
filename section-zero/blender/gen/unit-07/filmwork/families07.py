"""Four families in A5 narration order, anchored to the thirteen live word tips."""
exec((P/'accents07.py').read_text())
def movie_name(k):return 'boats' if k=='boat' else k
def delivery(k,dx,dy,on,off):
 if k in recall:on=recall[k]+.51
 tag(k,dx,dy,ts(on),ts(off),movie_name(k),title='intro '+k)
 focuslight(main[k],k,ts(on+.035),ts(on+1.04)-ts(on))
for args in [('size',60,0,72.20,76.28),('age',62,11,72.76,76.26),('speed',2,40,73.35,76.31),
             ('water',-86,-4,77.04,80.72),('glass',63,-12,78.94,80.75)]:
 delivery(*args)
# The names appear as their bearings settle. A fine open arc and a heading
# identify the relationship, leaving the earlier relationships readable.
titles={'nature':(217,74),'make':(1063,74),'describe':(1063,646),'do':(217,646)}
offsets={'stone':(-66,-24),'wood':(-79,-10),'water':(-85,-2),
         'boat':(47,-40),'house':(80,-10),'brick':(75,-3),'glass':(78,2),
         'size':(69,1),'age':(66,11),'speed':(82,25),
         'transport':(-128,1),'sport':(-75,13),'patrol':(-74,26)}
for name,g in order.items():
 items=list(g['rays'])
 arrival=g['settle']
 bracket(name,items,ts(arrival-.04),ts(100.08))
 tag6('group '+name,g['title'],titles[name],ink,arrival+.18,100.22,'Oswald',31,.46,.46)
 for i,k in enumerate(items):
  a=arrival-.12+.105*i
  tag(k,*offsets[k],ts(a),ts(100.24),movie_name(k),title='family '+k)
  focuslight(main[k],k,ts(a),ts(a+.80)-ts(a))
for k,ar in arrows.items():
 c=palette[k]
 seq=json.loads(ar[0].get('attention','[]')) if k not in grow else [(grow[k],1),(grow[k]+.9,.95),(min(64.72,grow[k]+2.1),.66)]
 done=set()
 for name,g in order.items():
  a=g['start'];b=g['settle']
  selected=k in g['rays']
  before=.70 if k in done else .42
  seq.extend([(ts(a-.50),before),(ts(a+.27),1 if selected else .67 if k in done else .26),(ts(b+.48),1 if selected else .67 if k in done else .26)])
  done.update(g['rays'])
 seq.extend([(ts(97.95),1),(ts(99.92),1),(87.33,1)])
 for z in ar:tint(z,[(t,tuple(v*x for x in c)) for t,v in seq])
# Give the outer rays a subtle depth cue. The sphere itself belongs to the next scene.
rng=Random(7724);seeds=[]
order=[2,13,9,8,3,24,6,18,15,1,4,14,22,7,11,10,5,12,16,26,19,0,21,17,23,27,20,25]
assert sorted(order)==list(range(28))
for i in range(28):
 v=V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1))).normalized()
 col=palette[(list(main)[:11]+['glass','water'])[i%13]]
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
 a=84.86+.145*i
 def shown(t):
  u,v=loc2(k,t,x,y)
  return u,max(42,min(674,v))
 label('end '+k,'boats' if k=='boat'else k,shown,(22 if k in ('stone','wood','house','boats','boat')else 25),mix(palette[k],ink,.46),a,89.0,enter=.37)
