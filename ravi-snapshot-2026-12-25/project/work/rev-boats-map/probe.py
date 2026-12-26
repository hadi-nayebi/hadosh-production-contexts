import ast, copy, json, math, os, sys
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
UB=os.path.join(ROOT,'unit3-build'); sys.path.insert(0,os.path.join(ROOT,'kit'))
# 1) parse maproom.py XY from AST (no import: it imports Blender motifs)
src=open(os.path.join(ROOT,'unit3-ravi-v3/work/project/opening/maproom.py')).read()
tree=ast.parse(src)
def ev(node):
    if isinstance(node,ast.Constant): return node.value
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub): return -ev(node.operand)
    if isinstance(node,ast.Tuple): return tuple(ev(e) for e in node.elts)
    if isinstance(node,ast.Call) and getattr(node.func,'id',None)=='true_xy':
        a,l=(ev(x) for x in node.args); return (l*math.cos(math.radians(a)), l*math.sin(math.radians(a))), ('true_xy',a,l)
    raise ValueError(ast.dump(node))
XY={}; origin={}
for st in tree.body:
    if isinstance(st,ast.Assign) and getattr(st.targets[0],'id',None)=='XY':
        for k,v in zip(st.value.keys,st.value.values):
            r=ev(v)
            if isinstance(r,tuple) and len(r)==2 and isinstance(r[1],tuple): XY[k.value],origin[k.value]=r
            else: XY[k.value],origin[k.value]=r,('literal',r)
    if isinstance(st,ast.Expr) and isinstance(st.value,ast.Call) and getattr(st.value.func,'attr',None)=='update':
        for kw in st.value.keywords:
            r=ev(kw.value)
            if isinstance(r,tuple) and len(r)==2 and isinstance(r[1],tuple): XY[kw.arg],origin[kw.arg]=r
            else: XY[kw.arg],origin[kw.arg]=r,('literal',r)
print('maproom XY boats',len(XY),sorted(XY))
fill=json.load(open(os.path.join(UB,'spec-boats-map-fill.json')))
arrows=json.load(open(os.path.join(UB,'spec/arrows.json')))
items={e['id']:e for e in arrows['map_arrows']['items']}
rows={b['boat']:b for b in fill['boats']}
assert set(rows)==set(XY)==set(items), (set(rows)^set(XY), set(rows)^set(items))
assert len(fill['boats'])==12 and all(set(b)=={'boat','angle_deg','length'} for b in fill['boats'])
worst_a=worst_l=0
for name,(x,y) in XY.items():
    ang=math.degrees(math.atan2(y,x)); rad=math.hypot(x,y); b=rows[name]
    worst_a=max(worst_a,abs(ang-b['angle_deg'])); worst_l=max(worst_l,abs(items[name]['length']-b['length']))
    print(f"{name:11s} {origin[name][0]:8s} src_xy=({x:.9f},{y:.9f}) ang={ang:.9f} fill={b['angle_deg']:.9f} rad={rad:.9f} len={b['length']:.9f} rad-len={rad-b['length']:.9f} overlap={items[name].get('overlap')}")
    assert abs(ang-b['angle_deg'])<1e-12 and b['length']==items[name]['length']
    assert abs(rad-b['length']-0.091)<1e-6
print('worst angle diff vs AST source',worst_a,'worst length diff vs arrows.json',worst_l)
# story-equal: pin radii
for a,c in [('canoe','kayak'),('speedboat','houseboat')]:
    print('story-equal',a,c,math.hypot(*XY[a]),math.hypot(*XY[c]),rows[a]['length'],rows[c]['length'])
# 2) dump cross-check own code, settled + all present frames for pin
import numpy as np
d=json.load(open(os.path.join(UB,'dump/v6.json'))); keys=d['keys']; ki={k:i for i,k in enumerate(keys)}
mw=np.memmap(os.path.join(UB,'dump/v6.mw.f32'),dtype=np.float32,mode='r').reshape(4084,len(keys),12)
pres=np.memmap(os.path.join(UB,'dump/v6.pres.u8'),dtype=np.uint8,mode='r').reshape(4084,len(keys))
HUB=(0.1,-0.58)
for label,frames in [('settled',(2600,2900,3200,3600,4084))]:
    wa=wr=0; wz=[]
    for name in XY:
        for pre,want_r in [('Map pin | ',math.hypot(*XY[name])),('Head | ',math.hypot(*XY[name])-0.096)]:
            n=pre+name
            for f in frames:
                assert pres[f-1,ki[n]],(n,f)
                m=np.asarray(mw[f-1,ki[n]],dtype=np.float64).reshape(3,4)
                dx,dy=m[0,3]-HUB[0],m[1,3]-HUB[1]
                wa=max(wa,abs(math.degrees(math.atan2(dy,dx))-rows[name]['angle_deg']))
                wr=max(wr,abs(math.hypot(dx,dy)-want_r)); wz.append(m[2,3])
    print(label,'worst_angle_deg',wa,'worst_radius',wr,'z range',min(wz),max(wz))
# all present pin frames: angle stability (pin static?)
wa=0; cnt=0
for name in XY:
    n='Map pin | '+name; idx=np.where(pres[:,ki[n]]>0)[0]
    for f in idx:
        m=np.asarray(mw[f,ki[n]],dtype=np.float64).reshape(3,4)
        dx,dy=m[0,3]-HUB[0],m[1,3]-HUB[1]
        if math.hypot(dx,dy)>0.05:
            wa=max(wa,abs(math.degrees(math.atan2(dy,dx))-rows[name]['angle_deg'])); cnt+=1
print('all-present pin frames checked',cnt,'worst angle deg',wa)
# 3) consumer
import arrow_layer
arr=copy.deepcopy(arrows)
if isinstance(arr.get('overlap_episodes'),str): arr['overlap_episodes']=None
for e in arr['map_arrows']['items']: e.setdefault('material',{'shaft':'p-'+e['id'],'head':'p-'+e['id']})
for e in arr.get('history_axis',[]): e.setdefault('material',{'shaft':'p-axis','head':'p-axis'})
plans=arrow_layer.plan_arrows(arr,{'boats':fill['boats']},(0.1,-0.58,0.1442))
mp=[p for p in plans if p['kind']=='map']
print('consumer map plans',len(mp),'tails hub',all(p['tail']==(0.1,-0.58,0.1442) for p in mp),
      'max dir err rad',max(abs(math.atan2(p['dir'][1],p['dir'][0])-math.radians(rows[p['id']]['angle_deg'])) for p in mp))
# 4) own known-bads: builder validate + consumer
sys.path.insert(0,UB)
import boats_map_fill as bf
def trial(label,mut):
    bad=copy.deepcopy(fill['boats']); mut(bad)
    out=[]
    for who,fn in [('validate',lambda:bf.validate(bad,arrows)),('plan_arrows',lambda:arrow_layer.plan_arrows(arr,{'boats':bad},(0.1,-0.58,0.1442)))]:
        try: fn(); out.append(who+':ACCEPTED')
        except Exception as e: out.append(who+':refused:'+str(e)[:110])
    print('KB',label,' | '.join(out))
trial('angle off 1deg',lambda b:b[3].update(angle_deg=148.0))
trial('angle swapped canoe/kayak',lambda b:(b[3].update(angle_deg=141.0),b[4].update(angle_deg=149.0)))
trial('length story radius',lambda b:b[0].update(length=math.hypot(*XY['galleon'])))
trial('photo row',lambda b:b.append({'boat':'photo','angle_deg':0,'length':1}))
trial('TODO string',lambda b:b.__init__() or None)
# TODO as whole value separately
for who,fn in [('validate',lambda:bf.validate('TODO_DUMP:x',arrows)),('plan',lambda:arrow_layer.plan_arrows(arr,{'boats':'TODO_DUMP:x'},(0.1,-0.58,0.1442)))]:
    try: fn(); print('KB TODO whole',who,'ACCEPTED')
    except Exception as e: print('KB TODO whole',who,'refused',str(e)[:110])
trial('story-equal broken kayak +0.01',lambda b:b[4].update(length=b[4]['length']+0.01))
trial('NaN angle',lambda b:b[0].update(angle_deg=float('nan')))
trial('bool length',lambda b:b[0].update(length=True))
trial('extra key shrink',lambda b:b[1].update(shrink=0.9))
trial('angle +360',lambda b:b[0].update(angle_deg=b[0]['angle_deg']+360))
trial('duplicate',lambda b:b.append(dict(b[0])))
trial('missing speedboat',lambda b:b.pop())
print('PROBE DONE')
