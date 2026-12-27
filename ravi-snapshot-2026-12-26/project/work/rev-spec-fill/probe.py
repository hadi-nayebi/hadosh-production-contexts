"""REV-U3-SPEC-FILL independent probe. Read-only; values re-derived from dump."""
import copy, hashlib, json, math, os, random, statistics, sys
import numpy as np
ROOT = os.path.expanduser('~/workspace/projects/section-zero-blender')
U3 = os.path.join(ROOT, 'unit3-build'); SPEC = os.path.join(U3, 'spec')
sys.path.insert(0, os.path.join(ROOT, 'kit')); sys.path.insert(0, SPEC)
def L(p): return json.load(open(os.path.join(ROOT, p)))
inv, keys, sdna, geom, extras, ev = (L('unit3-build/dump/%s' % f) for f in
    ('dump-v6.json','keys-v6.json','sdna-v6.json','geom-v6.json','extras-v6.json','v6.json'))
spec = {f: json.load(open(os.path.join(SPEC, f))) for f in os.listdir(SPEC)
        if f.endswith('.json') and f not in ('CONSUMED-PINS.json','catalogue-allow.json')}
objs = {o['name']: o for o in inv['objects']}; kidx = {n:i for i,n in enumerate(ev['keys'])}
mw = np.memmap(os.path.join(U3,'dump/v6.mw.f32'),dtype=np.float32,mode='r').reshape(4084,len(ev['keys']),12)
pres = np.memmap(os.path.join(U3,'dump/v6.pres.u8'),dtype=np.uint8,mode='r').reshape(4084,len(ev['keys']))
def M(n,f): return np.asarray(mw[f-1,kidx[n]],float).reshape(3,4)
def ws(n,f): return float(np.linalg.norm(M(n,f)[:,:3],axis=0).max())
def vis(n):
    i=kidx[n]; m=np.asarray(mw[:,i,:],float).reshape(4084,3,4)
    return (pres[:,i]>0)&(np.linalg.norm(m[:,:,:3],axis=1).max(1)>1e-3)
def runs(n):
    v,r,s=vis(n),[],None
    for f,x in enumerate(v):
        if x and s is None:s=f+1
        if not x and s is not None:r.append([s,f]);s=None
    if s:r.append([s,4084])
    return r
out=[]
def say(k,v): out.append((k,v)); print(k,v)

# TODO / manifest / audit
def todos(o,p=''):
    if isinstance(o,str) and o.startswith('TODO_DUMP'): yield p,o
    elif isinstance(o,dict):
        for kk,v in o.items(): yield from todos(v,p+'.'+kk)
    elif isinstance(o,list):
        for i,v in enumerate(o): yield from todos(v,'%s[%d]'%(p,i))
td={f+p for f,d in spec.items() for p,_ in todos(d)}
tsv={l.split('\t')[0] for l in open(os.path.join(SPEC,'TODO-FILL.tsv')) if l.strip()}
audit=L('unit3-build/proof/spec-fill-audit.json')
say('TODO spec/tsv/audit', (len(td),len(tsv),len(audit['owned_todo_rows']), td==tsv))
say('TODO paths', sorted(td))

# hashes
bad=[]
for p,h in spec['INDEX.json']['inputs'].items():
    got=hashlib.sha256(open(os.path.join(ROOT,p),'rb').read()).hexdigest()[:16]
    if got!=h: bad.append((p,h,got))
ref=spec['INDEX.json']['reference']
say('INDEX input hash mismatches',bad)
say('reference sha ok', hashlib.sha256(open(os.path.join(ROOT,ref['blend']),'rb').read()).hexdigest()==ref['sha256'])

# channel accounting identity
raw=[]
for act,fcs in keys['actions'].items():
    for fc in fcs: raw.append((act,fc['path'],fc['index']))
anim,look=spec['anim.json'],spec['look.json']
got=[(c['action'],c['path'],c['index']) for c in anim['channels']+anim['static']+look['params']]
say('channels raw/anim/static/look/sum', (len(raw),len(anim['channels']),len(anim['static']),len(look['params']),len(got)))
say('channel identity missing/extra/dup', (len(set(raw)-set(got)),len(set(got)-set(raw)),len(got)-len(set(got))))
# compositor is the 1 not in spec?
say('missing channel ids', sorted(set(raw)-set(got))[:5])

# sample anim/static/look vs keys exact (f32)
def f32(x): return float(np.float32(x))
rng=random.Random(20261225); errs=[]
for c in rng.sample(anim['channels'],40)+rng.sample(look['params'],20):
    fc=[x for x in keys['actions'][c['action']] if x['path']==c['path'] and x['index']==c['index']][0]
    if c.get('source')=='U3-ARROW-PLAN': continue
    if len(c['keys'])!=len(fc['keys']) and c.get('source')!='U3-SPARSE-BAKED': errs.append((c['owner'],c['path'],'nkeys'))
    for a,b in zip(c['keys'],fc['keys']):
        if a['co']!=[f32(b['co'][0]),f32(b['co'][1])] and c.get('source')!='U3-SPARSE-BAKED': errs.append((c['owner'],c['path'],a['co'],b['co'])); break
for c in rng.sample(anim['static'],20):
    fc=[x for x in keys['actions'][c['action']] if x['path']==c['path'] and x['index']==c['index']][0]
    vals=[k['co'][1] for k in fc['keys']]
    if max(vals)-min(vals)>1e-9 or abs(c['value']-vals[0])>1e-9: errs.append(('static',c['owner'],c['path']))
say('anim/look/static sample errors',errs[:5])

# layout/assets/dictionary/hide samples
layout=spec['layout.json']['objects']; errs=[]
for n in rng.sample(sorted(layout),40):
    o,e,r=objs[n],sdna['objects'][n],layout[n]
    if r['loc']!=e['loc'] or r['scale']!=e['scale'] or r['parent']!=o['parent'] or r['type']!=o['type']: errs.append(n)
say('layout sample errors / kept', (errs,len(layout)))
ag=spec['assets.json']['groups']
say('assets groups members/animated', {g:(len(v['members']),len(v['animated'])) for g,v in ag.items()})
say('assets members == layout u3_props', sorted(n for v in ag.values() for n in v['members'])==
    sorted(n for n,r in layout.items() if r['group'].startswith('u3_props:')))
dictm=spec['sets.json']['groups']['rigged_assets']['dictionary']['members']
say('dictionary == dump collection', sorted(dictm)==sorted(n for n,o in objs.items()
    if o['collections'] and o['collections'][0][0]=='04  •  B001–02   /   English dictionary'))
hide=spec['u3-hide-render.json']
say('hide partition', (len(hide['objects']),len(hide['always_visible']),len(hide['always_hidden']),
    len(hide['objects'])+len(hide['always_visible'])+len(hide['always_hidden'])))
errs=[]
for n in rng.sample(sorted(hide['objects']),30):
    if hide['objects'][n]['runs']!=runs(n): errs.append(n)
for n in rng.sample(hide['always_visible'],10):
    if not vis(n).all(): errs.append(('av',n))
for n in rng.sample(hide['always_hidden'],10):
    if vis(n).any(): errs.append(('ah',n))
say('hide sample errors',errs)

# render/camera/sound
sc=inv['scene']; r=spec['render.json']
say('render vs scene', (r['frame_end'],sc['markers']==r['markers'],r['camera']==sc['camera'],
    r['v6_cycles']==sc['cycles'],r['scene_props']))
cam=spec['camera.json']; co=objs[sc['camera']]
say('camera data', (cam['object'],cam['data'],co['data']))
say('camera rig TODO keys', [k for k,v in cam['rig'].items() if isinstance(v,str) and 'TODO' in v])
alog=L('unit3-ravi-v2/work/audio/u3-v2.json'); snd=spec['sound.json']['mix']
say('sound takes/frames/gain', (snd['takes']==[[t['take'],t['new']] for t in alog['takes']],
    snd['frames'],alog['frames'],snd['gain'],alog['gain'],snd['end_fade'],alog.get('end_fade')))
flash=int(np.flatnonzero(vis('Flash'))[0])+1
say('flash first full / shutter', (flash,snd['shutter'],alog['shutter']))

# sets tray/grid + arrows
tray='B008 | Tray • fluted stoneware'; verts=sdna['surfaces'][tray]['verts']
floor=min(v[2] for v in verts if abs(v[0])<1.98 and abs(v[1])<1.32 and v[2]>0.05)
say('tray floor local/world/top_z', (floor,float(M(tray,1)[2,3]),spec['sets.json']['tray']['top_z']))
grid=spec['sets.json']['grid']['instance']
say('grid',grid)
say('grid divisions vis',runs('Grid • divisions'))
say('origin objects',[n for n in objs if 'Origin' in n])
items=spec['arrows.json']['map_arrows']['items']
say('arrow lengths median',statistics.median(i['length'] for i in items))
errs=[]
for i in items:
    b=i['id']; shaft=sdna['meshes']['Shaft | '+b]['dims'][0]
    length=float(np.linalg.norm(M('Shaft | '+b,4084)[:,2]))
    if abs(i['shaft_d']-shaft)>1e-9 or abs(i['length']-length)>1e-9: errs.append((b,i['shaft_d'],shaft,i['length'],length))
say('arrow shaft/length errors',errs)
say('history',(spec['arrows.json']['history_axis'],spec['arrows.json']['history_axis_placement']))

# fades
fac=keys['actions']['Compositing NodetreeAction'][0]
say('crossfade keys',[(k['co'][0],k['co'][1],k['ipo']) for k in fac['keys']])
for g in spec['fades.json']['groups']:
    print('FADE',g['id'],g['control'],[(m,objs[m]['parent'],objs[m]['collections'][0][0],runs(m)) for m in g['members']])

# leaders endpoint reconstruction vs extras, anchor era/scale
for rec in spec['leaders.json']['items']+spec['leaders.json']['more_items']:
    lid=rec['id']; first=rec['enter']['frame']; settled=min(first+90,4084)
    pts={}
    for end in ('from','to'):
        o=rec[end]['obj']; pts[end]=M(o,settled)[:,:3]@np.array(rec[end]['local'])+M(o,settled)[:,3]
    ex=extras['tethers'].get(lid)
    expts=None
    if ex:
        rr=[x for x in ex['runs'] if x['f0']<=settled<=x['f1']]
        expts=rr[0]['v'] if rr else None
    print('LEADER',lid,'settled',settled,'from',rec['from']['obj'],'ws',ws(rec['from']['obj'],settled),
          'vis',runs(rec['from']['obj']),'localnorm',float(np.linalg.norm(rec['from']['local'])),
          'to',rec['to']['obj'],'ws',ws(rec['to']['obj'],settled),'vis',runs(rec['to']['obj']),
          'localnorm',float(np.linalg.norm(rec['to']['local'])),
          'recon_from',np.round(pts['from'],4).tolist(),'recon_to',np.round(pts['to'],4).tolist(),'extras',expts)
    # endpoint world at later life frames (anchor scale changes move it)
    for f in [first,settled,1000,2469,4084]:
        if f<first: continue
        p={e:M(rec[e]['obj'],f)[:,:3]@np.array(rec[e]['local'])+M(rec[e]['obj'],f)[:,3] for e in ('from','to')}
        print('  f',f,'from_pt',np.round(p['from'],3).tolist(),'to_pt',np.round(p['to'],3).tolist())

# intended spans recompute
for d in spec['intended-differences.json']['differences']:
    rr=[x for n in d['objects'] if n in kidx for x in runs(n)]
    print('INTENDED',d['id'],d['span'],'recomputed','%d-%d'%(min(x[0] for x in rr),max(x[1] for x in rr)) if rr else None)

# known-bads on temp copies via checker
import check_skeleton as C
u2=sorted(f for f in os.listdir(C.U2) if f.endswith('.json')); man=C.manifest_paths()
live=C.check(copy.deepcopy(spec),u2,man); say('checker live problems',(live[:3],len(live)))
def mut(name,fn):
    s=copy.deepcopy(spec); fn(s); r=C.check(s,u2,man); print('MUTANT',name,'CAUGHT' if r else 'SURVIVED',r[:1])
mut('B023 443',lambda s:[t.__setitem__(1,443) for t in s['sound.json']['mix']['takes'] if t[0].endswith('B023.wav')])
mut('tray 0.086',lambda s:s['sets.json']['tray'].__setitem__('top_z',0.086))
mut('frame_end 4145',lambda s:s['render.json'].__setitem__('frame_end',4145))
mut('map_arrows extra key',lambda s:s['arrows.json']['map_arrows']['items'][0].__setitem__('z_axis',0))
# value typed from notes: canoe length 0.919 (v6 anim settled note) vs dump-derived
mut('canoe length notes 0.919',lambda s:s['arrows.json']['map_arrows']['items'][3].__setitem__('length',0.919))
mut('grid size v6 rect',lambda s:s['sets.json']['grid']['instance'].__setitem__('size',[1.9,1.4]))
mut('leader galleon local huge (live value)',lambda s:None)
