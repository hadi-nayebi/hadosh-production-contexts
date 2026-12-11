import json,sys,pathlib,re
sys.path.insert(0,'system/capture')
import scene_include as si
ROOT='system/scenes/section-zero-b001-035.final.json'
S=si.load(ROOT)
cues=S.get('cues',{})
def T(v):
    if isinstance(v,(int,float)): return v
    n,o=(v if isinstance(v,list) else [v,0])
    return T(cues[n] if not isinstance(cues[n],dict) else cues[n].get('at',cues[n].get('t'))) + o
# which fragment owns each signal
own={}
for f in sorted(pathlib.Path('system/scenes/section-zero').glob('b0*.json')):
    d=json.load(open(f))
    for k in d.get('signals',{}): own[k]=f.stem
    for k in d.get('cues',{}): own.setdefault('cue:'+k,f.stem)
r=json.load(open(ROOT))
for k in r.get('signals',{}) if isinstance(r.get('signals'),dict) else []:
    if k!='$include': own[k]='root'
# usages of signals
use={}
def walk(o,path,nid=None):
    if isinstance(o,dict):
        nid=o.get('id',nid)
        for a in o.get('add',[]) if isinstance(o.get('add'),list) else []:
            if isinstance(a,dict) and 'signal' in a: use.setdefault(a['signal'],[]).append((nid,path.split('/')[-1],a.get('out'),a.get('gain')))
        for k,v in o.items(): walk(v,path+'/'+k,nid)
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v,path,nid)
walk(S,'')
beats=[(b['id'],b['start'],b['end']) for b in S['beats'] if 'start' in b]
def beat(t):
    for i,s,e in beats:
        if s<=t<e: return i
rows=[]
for k,sp in S['signals'].items():
    if sp.get('type')!='pulse': continue
    ats=sp['at'] if (isinstance(sp['at'],list) and not (len(sp['at'])==2 and isinstance(sp['at'][0],str))) else [sp['at']]
    for a in ats:
        t=T(a); A=sp.get('attack',0.08)
        rows.append(dict(sig=k,owner=own.get(k,'?'),at_raw=a,at=round(t,3),attack=A,release=sp.get('release',0.35),amount=sp.get('amount',0.15),peak=round(t+A,3),beat=beat(t),uses=use.get(k,[]),extra={x:sp[x] for x in sp if x not in('type','at','attack','release','amount')}))
rows.sort(key=lambda r:r['at'])
for r_ in rows: print(json.dumps(r_))
json.dump(rows,open(sys.argv[1],'w'),indent=1)
