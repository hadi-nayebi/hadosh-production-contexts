#!/usr/bin/env python3
"""P072 rough B051-B055 fragment builder (own script). 2D JSON projection fallback:
fragment space3d unproven + root spaces would collide; dense computed keys in JSON.
Cutter tip derived near houseboat (B057 close pair), logged. Voice untouched."""
import json, math, hashlib, os, copy
BASE=os.path.dirname(os.path.abspath(__file__)); HID=os.path.dirname(BASE)
frag=json.load(open(f'{BASE}/b051.json')); orig_audio=copy.deepcopy(frag['audio_runs']); orig_voice={k:copy.deepcopy(v) for k,v in frag['assets'].items()}
wire=json.load(open(f'{HID}/p097-assets/J-wire-set.json'))
colours={b['boat']:b['colour'] for b in wire['boats']}
# measured b031 tips (12) + cutter derived
measured={'galleon':(896.19,364.47),'yacht':(924.63,534.63),'runabout':(471.39,529.68),'kayak':(467.69,400.70),
'canoe':(518.23,402.72),'coracle':(418.97,337.20),'longship':(727.59,348.13),'trireme':(798.90,326.41),
'carrack':(867.98,313.79),'speedboat':(752.38,557.81),'houseboat':(772.39,560.85),'hovercraft':(906.57,590.69),
'cutter':(800.39,542.85)}  # houseboat+(28,-18): derived data, B057 close pair
boats=list(measured)
OF=(420.0,400.0); OB=(150.0,470.0); SRC=(688.0,489.0); SC=1.2
fan={b:(OF[0]+(x-SRC[0])*SC, OF[1]+(y-SRC[1])*SC) for b,(x,y) in measured.items()}
mx=sum(p[0] for p in fan.values())/13; my=sum(p[1] for p in fan.values())/13
side={b:(1020+(p[0]-mx)*0.18, 300+(p[1]-my)*0.35) for b,p in fan.items()}
avg=(sum(p[0] for p in side.values())/13, sum(p[1] for p in side.values())/13)
print('fan span x',min(p[0] for p in fan.values()),max(p[0] for p in fan.values()))
print('side shafts min',min(math.hypot(p[0]-OB[0],p[1]-OB[1]) for p in side.values()),'avg tip',avg)
def ease_trap(u,ramp=0.18):
    # cosine-ramp trapezoid velocity, peak ~1/(1-ramp/ ? ) numeric integrate
    N=200; vs=[]
    for i in range(N+1):
        x=i/N
        v=1.0
        if x<ramp: v=0.5-0.5*math.cos(math.pi*x/ramp)
        elif x>1-ramp: v=0.5-0.5*math.cos(math.pi*(1-x)/ramp)
        vs.append(v)
    tot=sum(vs); k=int(u*N); return sum(vs[:k])/tot
def lerp(a,b,u): return (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)
def ray_keys(b):
    """angle/length keys: fan hold, recede tip-locked, orbit to side, hold+drift"""
    ang=[]; ln=[]
    def add(t,origin,tip):
        ang.append([round(t,3),round(math.degrees(math.atan2(tip[1]-origin[1],tip[0]-origin[0])),3),'linear'])
        ln.append([round(t,3),round(math.hypot(tip[0]-origin[0],tip[1]-origin[1])/100.0,4),'linear'])
    add(329.091,OF,fan[b]); add(339.8,OF,fan[b])
    for i in range(1,10):
        u=ease_trap(i/9); add(339.8+2.4*i/9, lerp(OF,OB,u), fan[b])
    add(343.2,OB,fan[b])
    for i in range(1,23):
        u=ease_trap(i/22); add(343.2+6.8*i/22, OB, lerp(fan[b],side[b],u))
    add(366.444,OB,side[b]); add(373.485,OB,side[b])
    ang[0]=ang[0][:2]; ln[0]=ln[0][:2]
    return ang,ln
def path(id_,d,color,w,fill=None,extra=None):
    n={'id':id_,'type':'path','path':{'d':d,'strokes':[{'color':color,'width':w,'cap':'round'}]}}
    if fill: n['path']['fill']={'color':fill}
    if extra: n.update(extra)
    return n
children=[]
# void background + drifting stars (no still >3s)
children.append(path('void2-bg','M 0 0 L 1280 0 L 1280 720 L 0 720 Z','#0a0a10',0,fill='#0a0a10'))
stars=[]
import random; random.seed(72)
for i in range(90):
    x,y=random.uniform(0,1400),random.uniform(0,720); r=random.uniform(0.8,2.2)
    stars.append(f'M {x:.0f} {y:.0f} a {r:.1f} {r:.1f} 0 1 0 {2*r:.1f} 0 a {r:.1f} {r:.1f} 0 1 0 {-2*r:.1f} 0')
children.append({'id':'void2-stars','type':'group','time':[329.091,373.485],
 'tracks':{'x':[[329.091,0],[373.485,-60,'linear']]},
 'children':[path('void2-starfield',' '.join(stars),'#8a93b8',0.6,fill='#8a93b8')]})
# axes + plane grid + plaques (exit after B051 question)
axes=[]
for name,(dx,dy),c in [('size',(330,0),'#e8e2d0'),('history',(230,-190),'#e8e2d0'),('speed',(230,170),'#efa17e')]:
    axes.append(path(f'axis-{name}-void2',f'M {OF[0]} {OF[1]} L {OF[0]+dx} {OF[1]+dy}',c,3.5))
grid=[]
for i in range(-4,5):
    grid.append(f'M {OF[0]+i*70} {OF[1]+150} L {OF[0]+i*70+120} {OF[1]-130}')
    grid.append(f'M {OF[0]-260} {OF[1]+i*36} L {OF[0]+330} {OF[1]+i*36-40}')
axes.append(path('plane-grid-void2',' '.join(grid),'#3a4060',1.2))
def plaque(id_,asset,box,signal=None):
    n={'id':id_,'type':'image','asset':asset,'box':box,'origin':[0.5,0.5]}
    if signal: n['tracks']={'scale':{'base':1,'add':[{'signal':signal,'out':'scale','gain':1}]}}
    return n
axes += [plaque('plaque-size-void2','label-size-b051',[770,378,125,68],'pulse-three-b051'),
 plaque('plaque-history-void2','label-history-b051',[610,170,216,68],'pulse-three-b051'),
 plaque('plaque-speed-void2','label-speed-b051',[640,552,186,68],'pulse-three-b051'),
 plaque('label-houseboat-void2','label-houseboat-plate-b051',[560,500,308,68]),
 path('leader-houseboat-void2',f'M 640 500 L {fan["houseboat"][0]:.0f} {fan["houseboat"][1]:.0f}','#f2eef6',1.5)]
children.append({'id':'recall-b051','type':'group','time':[329.091,336.588],
 'tracks':{'opacity':[[329.091,0],[329.391,1,'smooth'],[335.85,1,'hold'],[336.05,0,'smooth']],
           'x':[[329.091,0],[335.85,8,'linear']]},'children':axes})
# rays
ray_children=[]
for b in boats:
    ang,ln=ray_keys(b); c=colours[b]
    shaft={'id':f'ray-{b}-void2-shaft','type':'path','box':[0,-6,100,12],
      'path':{'d':'M 0 6 L 100 6','strokes':[{'color':c,'width':3,'cap':'round'}]},
      'tracks':{'stretchX':ln,'opacity':[[329.091,0],[329.391,1,'smooth'],[356.55,1,'hold'],[357.0,0.6,'smooth'],[373.485,0.6,'linear']]}}
    head={'id':f'ray-{b}-void2-head','type':'path','box':[-14,-8,16,16],
      'path':{'d':'M 16 8 L 0 0 L 0 16 Z','strokes':[{'color':c,'width':0.8}],'fill':{'color':c}},
      'tracks':{'x':[[k[0],round(k[1]*100,1)]+k[2:] for k in ln],
                'opacity':[[329.091,0],[329.391,1,'smooth'],[373.485,1,'linear']]}}
    ray_children.append({'id':f'ray-{b}-void2','type':'group','box':[OF[0],OF[1],0,0],'origin':[0,0],
      'time':[329.091,373.485],
      'tracks':{'angle':ang,'x':[[329.091,0],[339.8,0,'hold'],[342.2,OB[0]-OF[0],'smooth'],[373.485,OB[0]-OF[0],'linear']],
                'y':[[329.091,0],[339.8,0,'hold'],[342.2,OB[1]-OF[1],'smooth'],[373.485,OB[1]-OF[1],'linear']]},
      'children':[shaft,head]})
    # tip ring (pulse target), follows tip via dense keys
    tx=[];ty=[]
    for t,origin,tip in [(329.091,OF,fan[b]),(339.8,OF,fan[b]),(342.2,OB,fan[b]),(343.2,OB,fan[b])]:
        tx.append([t,round(tip[0],1),'linear']); ty.append([t,round(tip[1],1),'linear'])
    for i in range(1,23):
        u=ease_trap(i/22); p=lerp(fan[b],side[b],u)
        tx.append([round(343.2+6.8*i/22,3),round(p[0],1),'linear']); ty.append([round(343.2+6.8*i/22,3),round(p[1],1),'linear'])
    tx.append([373.485,round(side[b][0],1),'linear']); ty.append([373.485,round(side[b][1],1),'linear'])
    tx[0]=tx[0][:2]; ty[0]=ty[0][:2]
    ray_children.append({'id':f'tip-{b}-void2','type':'group','box':[0,0,0,0],'origin':[0,0],'time':[329.091,373.485],
      'tracks':{'x':tx,'y':ty,'scale':{'base':1,'add':[{'signal':'pulse-tips-b052','out':'scale','gain':1},
        {'signal':'pulse-arrowheads-b054','out':'scale','gain':1}]}},
      'children':[path(f'tip-{b}-void2-ring','M -7 0 a 7 7 0 1 0 14 0 a 7 7 0 1 0 -14 0',c,2.2)]})
children.append({'id':'fan-void2','type':'group','time':[329.091,373.485],'children':ray_children})
# origin halo
children.append({'id':'void2-origin','type':'group','box':[OF[0],OF[1],0,0],'origin':[0,0],'time':[329.091,373.485],
 'tracks':{'x':[[329.091,0],[339.8,0,'hold'],[342.2,OB[0]-OF[0],'smooth'],[373.485,OB[0]-OF[0],'linear']],
           'y':[[329.091,0],[339.8,0,'hold'],[342.2,OB[1]-OF[1],'smooth'],[373.485,OB[1]-OF[1],'linear']],
           'scale':{'base':1,'add':[{'signal':'pulse-starting-b052','out':'scale','gain':1}]}},
 'children':[{'id':'void2-halo','type':'group','box':[0,0,0,0],'origin':[0,0],
   'tracks':{'scale':[[329.091,1],[339.8,1,'hold'],[342.2,0.25,'smooth'],[373.485,0.25,'linear']],
             'opacity':[[329.091,0],[329.391,0.9,'smooth'],[339.8,0.9,'hold'],[342.2,0.45,'smooth'],[373.485,0.45,'linear']]},
   'children':[path('void2-halo-ring','M -26 0 a 26 26 0 1 0 52 0 a 26 26 0 1 0 -52 0','#f2eef6',3),
               path('void2-origin-dot','M -5 0 a 5 5 0 1 0 10 0 a 5 5 0 1 0 -10 0','#f2eef6',1,fill='#f2eef6')]}]})
# wire procession
fleet=[]
for i,b in enumerate(wire['boats']):
    name=b['boat']; sub=[]
    for pl in b['polylines']:
        pts=[(p[0]*150, -p[2]*150+p[1]*45) for p in pl['points']]
        sub.append('M '+' L '.join(f'{x:.1f} {y:.1f}' for x,y in pts))
    x0=1360+i*180; t0=351.0; speed=150.0  # 5px/frame at 30fps
    def tx_at(x): return round(t0+(x0-x)/speed,3)
    op=[[350.2,0],[tx_at(1376),0,'linear'],[tx_at(1280),1,'linear']]
    if tx_at(96)<373.485: op += [[tx_at(96),1,'linear'],[tx_at(0),0,'linear']]
    op.append([373.485,op[-1][1],'linear'])
    fleet.append({'id':f'wire-{name}-b053','type':'group','box':[0,610,0,0],'origin':[0,0],'time':[350.2,373.485],
      'tracks':{'x':[[351.0,x0],[373.485,round(x0-speed*(373.485-351.0),1),'linear']],'opacity':op},
      'children':[path(f'wire-{name}-b053-lines',' '.join(sub),b['colour'],1.8)]})
children.append({'id':'wirefleet-b053','type':'group','time':[350.2,373.485],'children':fleet})
# average + boatness label
alen=math.hypot(avg[0]-OB[0],avg[1]-OB[1]); aang=math.degrees(math.atan2(avg[1]-OB[1],avg[0]-OB[0]))
children.append({'id':'avg-b055','type':'group','box':[OB[0],OB[1],0,0],'origin':[0,0],'time':[356.4,373.485],
 'tracks':{'angle':aang,'scale':{'base':1,'add':[{'signal':'pulse-average-b055','out':'scale','gain':1},
   {'signal':'pulse-share-b055','out':'scale','gain':1}]}},
 'children':[{'id':'avg-b055-shaft','type':'path','box':[0,-7,100,14],
   'path':{'d':'M 0 7 L 100 7','strokes':[{'color':'#ffffff','width':7,'cap':'round'}]},
   'tracks':{'stretchX':alen/100,'draw':[[356.55,0],[357.0,1,'smooth']],'opacity':[[356.55,0],[356.7,1,'smooth'],[373.485,1,'linear']]}},
  {'id':'avg-b055-head','type':'path','box':[alen-22,-13,26,26],
   'path':{'d':'M 26 13 L 0 0 L 0 26 Z','strokes':[{'color':'#ffffff','width':1}],'fill':{'color':'#ffffff'}},
   'tracks':{'opacity':[[356.85,0],[357.0,1,'smooth'],[373.485,1,'linear']]}}]})
children.append(path('leader-boatness-b055',f'M 700 190 L {OB[0]+(avg[0]-OB[0])*0.62:.0f} {OB[1]+(avg[1]-OB[1])*0.62:.0f}','#f2eef6',1.5,
  extra={'time':[362.1,373.485],'tracks':{'opacity':[[362.1,0],[362.4,1,'smooth'],[373.485,1,'linear']]}}))
children.append({'id':'label-boatness','type':'image','asset':'label-boatness-plate-b051','box':[570,120,267,68],
 'origin':[0.5,0.5],'time':[362.1,373.485],
 'tracks':{'opacity':[[362.1,0],[362.4,1,'smooth'],[373.485,1,'linear']],
           'y':[[362.1,14],[362.4,0,'smooth'],[373.485,0,'linear']]}})
frag['nodes']={'in-film-9':[{'id':'b051-055-rough','type':'group','time':[329.091,373.485],
 'why':'P072 rough B051-B055 self-contained void stage (2D projection keys); exports avg-b055, label-boatness, wirefleet-b053 held into B056 for P073 handoff',
 'tracks':{'opacity':[[329.091,0],[329.391,1,'smooth'],[373.485,1,'linear']]},'children':children}]}
# assets: reuse P097 plaques (copy files into branch asset folder at push), label-size by reference
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
frag['assets']['label-size-b051']={'src':'assets/opening/muse/b021-025/J0013-label-size.webp','note':'reuse root label-size src (P097 audit)'}
frag['assets']['label-history-b051']={'src':'assets/opening/muse/b051-055/J-label-history.svg','sha256':sha(f'{HID}/p097-assets/J-label-history.webp'),'note':'P097 plaque reuse, cap>=34 at h68, contrast 9.82:1'}
frag['assets']['label-speed-b051']={'src':'assets/opening/muse/b051-055/J-label-speed.svg','sha256':sha(f'{HID}/p097-assets/J-label-speed.webp'),'note':'P097 plaque reuse'}
frag['assets']['label-boatness-plate-b051']={'src':'assets/opening/muse/b051-055/J-label-boatness-plate.svg','sha256':sha(f'{HID}/p097-assets/J-label-boatness-plate.webp'),'note':'P097 void label plate variant, cap 38px at display'}
frag['assets']['label-houseboat-plate-b051']={'src':'assets/opening/muse/b051-055/J-label-houseboat-void-plate.svg','sha256':sha(f'{HID}/p097-assets/J-label-houseboat-void-plate.webp'),'note':'P097 void label plate variant'}
frag['assets']['wire-set-b053']={'src':'assets/opening/muse/b051-055/J-wire-set.json','sha256':sha(f'{HID}/p097-assets/J-wire-set.json'),'note':'P097 wire data (13 boats); polylines projected into path nodes by build_p072.py, data asset kept for P073'}
# cues/signals: onset estimates proportional, cue = onset-0.17 (JSON-P), peak onset-0.02
onsets={'three-b051':329.57,'tips-b052':337.43,'starting-b052':339.66,'arrowheads-b054':351.95,'average-b055':358.45,'share-b055':361.66}
frag['cues']={f'say-{k}':round(v-0.17,3) for k,v in onsets.items()}
frag['signals']={f'pulse-{k}':{'type':'pulse','at':f'say-{k}','amount':0.10,'attack':0.15,'release':0.20,
 'mention':f'estimated onset {v} (proportional, +-0.35s; re-measure waveform before VERIFY V-G)'} for k,v in onsets.items()}
assert frag['audio_runs']==orig_audio
for k,v in orig_voice.items(): assert frag['assets'][k]==v
json.dump(frag,open(f'{BASE}/b051-055.new.json','w'),indent=1)
print('written',os.path.getsize(f'{BASE}/b051-055.new.json'),'avg',avg,'alen',alen)
