import copy, json, os, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
sys.path.insert(0, os.path.join(ROOT,'kit')); sys.path.insert(0, os.path.join(ROOT,'unit2-build'))
import fades as FD, sparse_keys as S, spec_eval as E
from roundtrip import validate_fades
P=lambda *a: os.path.join(ROOT,*a)
L=lambda n: json.load(open(P('unit2-build/spec',n+'.json')))
fades, f18, anim, layout = L('fades'), L('fades18'), L('anim'), L('layout')
intended, order = L('intended-differences'), L('INDEX')['order']
owners = sorted({c['owner'] for c in anim['channels'] if c.get('replaced_by')=='U2-DISSOLVE'})
children={}
for n,o in layout['objects'].items(): children.setdefault(o['parent'],[]).append(n)
g=fades['groups'][0]
print('base validate_fades:', validate_fades(fades,f18,owners,children,intended,order))
print('check_spec:', FD.check_spec(fades), 'placeholder exists:', os.path.exists(P('unit2-build/spec/fades-placeholder.json')))
def mut(label, fn):
    b=copy.deepcopy(fades); fn(b)
    print('%-28s problems=%d %s' % (label, len(validate_fades(b,f18,owners,children,intended,order)),
          validate_fades(b,f18,owners,children,intended,order)[:1]))
mut('second event', lambda b: b['groups'].append(dict(b['groups'][0],id='F-9999-x')))
mut('frames +1', lambda b: (b['groups'][0].update(first=1454,last=1469)))
mut('dropped member', lambda b: b['groups'][0].update(members=b['groups'][0]['members'][:-1]))
mut('swapped member', lambda b: b['groups'][0]['members'].__setitem__(0,'Walnut | roll.999'))
mut('kind exit', lambda b: b['groups'][0].update(kind='exit'))
mut('no_gen dropped one', lambda b: b.update(no_gen_fade=b['no_gen_fade'][:-1]))
mut('control wrong', lambda b: b['groups'][0].update(control='B016 | Canoe'))
mut('handle 0.25', lambda b: b['groups'][0].update(handle=0.25))
mut('path instancer', lambda b: b['groups'][0].update(path='instancer'))
mut('hide_after False', lambda b: b['groups'][0].update(hide_after=False))
mut('measured_alpha wrong', lambda b: b['measured_alpha'].update(alpha=[0.5]*16))
mut('curve smoothstep', lambda b: b['groups'][0].update(curve='smoothstep'))
# opacity vs evaluated dump alpha, every frame, every member
ev=json.load(open(P('unit2-build/dump/fix1.json'))); kidx={n:i for i,n in enumerate(ev['keys'])}
col=np.memmap(P('unit2-build/dump/fix1.col.f32'),dtype=np.float32,mode='r').reshape(2748,-1,4)
for handle,label in ((FD.curve_handle(g),'spec handle'),(0.25,'handle 0.25')):
    op=np.array([1.0-FD.fade_value([(g['first'],g['last'],g['kind'],handle)],f) for f in range(1,2749)])
    worst,where=0,None
    for n in g['members']:
        d=np.abs(np.asarray(col[:,kidx[n],3],dtype=np.float64)-op); j=int(d.argmax())
        if d[j]>worst: worst,where=float(d[j]),(n,j+1)
    print('opacity vs dump alpha (%s): max diff %.3g at %s' % (label,worst,where))
# ramp fit from stored keys, all members
ch=[c for c in anim['channels'] if c.get('replaced_by')=='U2-DISSOLVE']
ramps={c['owner']:[S.eval_fcurve(c['keys'],f,'CONSTANT') for f in range(1453,1469)] for c in ch}
ramp=ramps[sorted(ramps)[0]]
spread=max(abs(a-b) for r in ramps.values() for a,b in zip(r,ramp))
prog=FD.normalise_measured(ramp,'enter'); h,res=FD.fit_handle(prog)
print('member ramps: n=%d spread=%.3g fit handle=%.6f residual=%.3g' % (len(ramps),spread,h,res))
print('measured_alpha vs ramp max diff %.3g' % max(abs(a-b) for a,b in zip(fades['measured_alpha']['alpha'],ramp)))
k=ch[0]['keys']; print('stored keys', [(x['co'],x['hl'],x['hr']) for x in k],
      'handle ratio', (k[0]['hr'][0]-k[0]['co'][0])/(k[1]['co'][0]-k[0]['co'][0]))
print('alpha f1452/1453/1468/1469 (dump, member0):',
      [float(col[f-1,kidx[g['members'][0]],3]) for f in (1452,1453,1468,1469)])
# presence merge: hide layer visible runs -> hidden runs, merge fade enter keys
hide=L('u2-hide-render'); runs=hide['objects'][g['members'][0]]['runs']
hidden=E._complement_runs(runs,2748)
merged=E.merge_hidden_runs(hidden,[(1452,1),(1453,0)],2748)
print('member hide-layer visible runs',runs,'hidden',hidden,'after fade merge hidden',merged)
# extract re-author equivalence for the fade layer fields
print('extract would write: handle',round(h,6),'members sorted==spec',sorted(owners)==g['members'],
      'no_gen==spec', [dict(first=x['first'],last=x['last'],kind=x['kind'],status=x['status'])
      for x in f18['intervals'] if x['status']!='real_fade']==fades['no_gen_fade'])
