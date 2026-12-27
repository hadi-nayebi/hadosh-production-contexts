import json, math, os, sys
ROOT=os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'kit')); sys.path.insert(0, os.path.join(ROOT,'unit3-build')); sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import numpy as np
import drawn_opacity as DO
import check_text_overlap as CTO
fails=[]
def expect(name, cond, detail=''):
    print(('PASS' if cond else 'FAIL'), name, detail if not cond else '')
    if not cond: fails.append(name)
def refusal(name, fn, needle):
    try:
        r=fn(); expect(name, False, f'no refusal, returned {r!r}')
    except Exception as e:
        expect(name, needle in str(e), f'{type(e).__name__}: {e}')

# 1 faded card under visible text: ordering must FAIL; control card open passes ordering (2 texts non-overlap)
def table(card_open, tol=1.0):
    row=lambda n,k,c,o,box: {"name":n,"kind":k,"card":c,"pres":[1,1],"box":[box,box],"open":o,"full_scale":[1.0,1.0]}
    return {"res":[1280,720],"frame_start":1,"frame_end":2,"drawn_epsilon":0.05,"track_tol":0.02,
      "overlap_tol_px":tol,"element_count":3,"elements":[
        row("Card","card",None,card_open,[0,0,200,100]),
        row("Ink a","text","Card",[1.0,1.0],[10,10,90,40]),
        row("Ink b","text","Card",[1.0,1.0],[110,10,190,40])]}
ok,p=CTO.check_text_overlap(table([0.0,0.0])); expect('faded card under visible text FAILS ordering', not ok and any('ahead of its card' in x for x in p), p)
ok,p=CTO.check_text_overlap(table([1.0,1.0])); expect('open card control passes', ok, p)
# tolerance cap: boundary
ok,p=CTO.check_text_overlap(table([1.0,1.0],tol=10000)); expect('overlap_tol 10000 refused', not ok and any('overlap_tol_px' in x for x in p), p)
ok,p=CTO.check_text_overlap(table([1.0,1.0],tol=4.0)); expect('overlap_tol 4.0 boundary allowed', ok, p)
ok,p=CTO.check_text_overlap(table([1.0,1.0],tol=4.0001)); expect('overlap_tol 4.0001 refused', not ok, p)
ok,p=CTO.check_text_overlap(table([1.0,1.0],tol=float('nan'))); expect('overlap_tol NaN refused', not ok, p)

# 2 NaN / alpha / missing / undeclared at model level
refusal('NaN sz_fade refuses', lambda: DO.drawn_opacity({'name':'Ink','pres':1,'scale_fraction':1.0,'sz_fade':float('nan')},7),'not a finite')
refusal('inf sz_fade refuses', lambda: DO.fade_opacity(float('inf'),'Ink',7),'not a finite')
refusal('bool sz_fade refuses', lambda: DO.fade_opacity(True,'Ink',7),'not a finite')
refusal('colour alpha key refused', lambda: DO.drawn_opacity({'name':'Ink','pres':1,'scale_fraction':1.0,'alpha':0.0},7),'unknown element keys')
refusal('col_alpha key refused', lambda: DO.drawn_opacity({'name':'Ink','pres':1,'scale_fraction':1.0,'col_alpha':0.0},7),'unknown element keys')
refusal('pres 255 refuses', lambda: DO.drawn_opacity({'name':'Ink','pres':255,'scale_fraction':1.0},7),'not 0 or 1')
expect('sz_fade clamp >1 -> 0', DO.fade_opacity(1.7)==0.0)
expect('sz_fade clamp <0 -> 1', DO.fade_opacity(-0.3)==1.0)

# synthetic dump helper
def synth(channels, chvals, scales=None, pres=None, n=4):
    keys=['Card','Ink','Cam']; scales=scales or {}
    mw=np.zeros((n,3,3,4)); 
    for i,k in enumerate(keys):
        for j in range(n):
            sx,sy=scales.get(k,[(1.0,1.0)]*n)[j]
            mw[j,i]=[[sx,0,0,0],[0,sy,0,0],[0,0,1,0]]
    hdr={'keys':keys,'frames':[1,n],'channels':channels}
    arr={'pres':np.array(pres if pres is not None else [[1,1,1]]*n),'mw':mw.reshape(n,3,12),'ch':np.array(chvals,float).reshape(n,-1)}
    return hdr,arr
spec={'groups':[{'id':'g','control':'Card','members':['Card','Ink']}]}
hdr,arr=synth([],np.zeros((4,0)))
refusal('fade member missing control channel refuses', lambda: DO.DumpOpacity(hdr,arr,fades_spec=spec).series('Ink'),'no channel')
hdr,arr=synth([DO.channel_name('Ink')],[[0.0],[0.5],[1.0],[1.0]])
refusal('undeclared sz_fade channel refuses (no spec)', lambda: DO.DumpOpacity(hdr,arr).series('Ink'),'no fade group')
refusal('undeclared sz_fade channel refuses (spec for other)', lambda: DO.DumpOpacity(hdr,arr,fades_spec={'groups':[]}).series('Ink'),'no fade group')
hdr,arr=synth([DO.channel_name('Card')],[[0.0],[float('nan')],[0.0],[0.0]])
refusal('dump NaN sz_fade refuses by name+frame', lambda: DO.DumpOpacity(hdr,arr,fades_spec=spec).series('Ink'),'not finite at f2')

# 3 pulse vs settled: 20 settled 1.0, 3 pulse 1.042, grow frames
vals=[1.0]*20+[1.042]*3+[0.5,0.8]
expect('settled modal ignores pulse peak', abs(DO.settled_scale(vals)-1.0)<1e-9, DO.settled_scale(vals))
# chaining probe: gradual ramp each step <0.5%
ramp=[1.0*(1.004**i) for i in range(50)]  # 1.0 -> 1.216
print('INFO settled_scale gradual ramp 1.0..%.3f -> %.4f'%(ramp[-1],DO.settled_scale(ramp)))
# y-only grow reads both axes
expect('y-only grow: min axis', DO.drawn_opacity({'name':'Card','pres':1,'scales':(1.0,0.25),'full_scale':[1.0,1.0]},1)==0.25)
expect('x-only grow: min axis', DO.drawn_opacity({'name':'Card','pres':1,'scales':(0.25,1.0),'full_scale':[1.0,1.0]},1)==0.25)

# 4 walnut live, independent raw read
hdr=json.load(open(os.path.join(ROOT,'unit2-build/dump/gen.json')))
print('INFO U2 dump header:', {k:hdr.get(k) for k in ('label','frames','eval_mode','source') if k in hdr})
sh=hdr['shapes']; arrays={}
for field,suffix,dtype in (('pres','pres.u8',np.uint8),('mw','mw.f32',np.float32),('ch','ch.f32',np.float32)):
    arrays[field]=np.memmap(os.path.join(ROOT,'unit2-build/dump','gen.'+suffix),dtype=dtype,mode='r',shape=tuple(sh[suffix]))
u2=json.load(open(os.path.join(ROOT,'unit2-build/spec/fades.json')))
g=u2['groups'][0]; member='Porcelain pin.043'
expect('walnut member is declared member', member in g['members'], g['members'][:3])
d=DO.DumpOpacity(hdr,arrays,fades_spec=u2)
op,full,pres=d.series(member)
ci=hdr['channels'].index(DO.channel_name(g['control']))
raw=np.asarray(arrays['ch'][:,ci],float)
# independent: pres + scale from mw columns
ki=hdr['keys'].index(member); f0=hdr['frames'][0]
def raw_op(f):
    j=f-f0; m=np.asarray(arrays['mw'][j,ki],float).reshape(3,4)
    sx=np.linalg.norm(m[:,:1]); sy=np.linalg.norm(m[:,1:2])
    return int(arrays['pres'][j,ki])*min(sx/full[0],sy/full[1])*(1-min(1,max(0,raw[j])))
for f in (1452,1453,1460,1468,1469,2000):
    print('INFO walnut f%d pres=%s op=%.4f raw=%.4f sz=%.4f'%(f,pres[f-f0],op[f-f0],raw_op(f),raw[f-f0]))
expect('walnut f1453 ~0', op[1453-f0]<0.05, op[1453-f0])
expect('walnut f1468 solid ~1', op[1468-f0]>0.99, op[1468-f0])
expect('walnut solid after f1468 (sampled to end)', min(op[1468-f0:])>0.99, min(op[1468-f0:]))
expect('walnut matches independent raw product', all(abs(op[f-f0]-raw_op(f))<1e-6 for f in range(1440,1500)))
# Ink twice pulse
op2,full2,pres2=d.series('Ink | twice')
print('INFO Ink twice full',full2,'max op %.4f'%max(op2),'settled frames op~1 count',sum(1 for o in op2 if abs(o-1)<1e-3))
expect('Ink twice settled full not pulse (max>1, modal=1)', max(op2)>1.0 and sum(1 for o in op2 if abs(o-1)<1e-3)>10)
print('FAILS',fails)
sys.exit(1 if fails else 0)
