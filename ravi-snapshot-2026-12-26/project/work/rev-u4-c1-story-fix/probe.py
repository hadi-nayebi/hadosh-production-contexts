import json, os, wave, copy
import numpy as np
P=os.path.expanduser('~/workspace/projects/section-zero-blender')
J=lambda p: json.load(open(p))
fails=[]
def ck(n,ok,d=''):
    print(('PASS ' if ok else 'FAIL ')+n+' '+str(d))
    if not ok: fails.append(n)

# 1 raw narration: locked words + take starts + WAV onsets (own envelope code)
wd=J(P+'/unit4-ravi-v2/work/project/opening/sound/u4.json')
tk=J(P+'/unit4-build/audio/u4-gen.json')
starts={os.path.basename(t['take']).split('.')[0]:(t['take'],t['new']) for t in tk['takes']}
def env(path):
    w=wave.open(path); sr=w.getframerate(); nc=w.getnchannels()
    raw=np.frombuffer(w.readframes(w.getnframes()),dtype=np.uint8)
    b=raw.reshape(-1,3).astype(np.int32); v=b[:,0]|(b[:,1]<<8)|(b[:,2]<<16)
    v=np.where(v>=1<<23,v-(1<<24),v).astype(float).reshape(-1,nc).mean(1)
    spf=sr//30; n=len(v)//spf
    return 20*np.log10(np.sqrt((v[:n*spf].reshape(n,spf)**2).mean(1))/(1<<23)+1e-12)
def words(beat):
    b=[x for x in wd['beats'] if x['id']==beat][0]; ws=b['words']
    path,new=starts[beat]; e=env(path)
    on=[i for i in range(1,len(e)) if e[i]>-40 and max(e[max(0,i-6):i])<=-40]
    sent0=[ws[0][0]]+[ws[i][0] for i in range(1,len(ws)) if ws[i-1][1].rstrip()[-1:] in '.?!,' and ws[i][0]-ws[i-1][0]>=12]
    cand={}
    for o in on:
        for s0 in sent0:
            S=s0-o; cand[S]=sum(min(abs(S+oo-x) for x in sent0) for oo in on)
    S=min(cand,key=lambda k:(cand[k],k))
    resid=[min(abs(S+oo-x) for x in sent0) for oo in on]
    return new,[(new+(f-S),w) for f,w in ws],on,resid,ws
for beat,word in [('B037','speed'),('B045','size'),('B045','history'),('B045','speed'),('B046','fourth'),('B043','size')]:
    new,ws,on,resid,raw=words(beat)
    hits=[f for f,w in ws if w.strip('.,?!').lower()==word]
    print('WORD',beat,word,hits,'take_start',new,'onsets',on,'resid',resid,'raw_sentence', ' '.join(w for f,w in raw))
ck('B037 speed=185 take143', words('B037')[1] and [f for f,w in words('B037')[1] if w.strip('.,?!').lower()=='speed']==[185] and words('B037')[0]==143)

spec={n:J(P+'/unit4-build/spec/'+n) for n in os.listdir(P+'/unit4-build/spec') if n.endswith('.json')}
copy_spec={n:J(P+'/work/u4-c1-story-fix/spec-copy/'+n) for n in os.listdir(P+'/work/u4-c1-story-fix/spec-copy') if n.endswith('.json')}
fill=J(P+'/unit4-build/spec-rows-C1-story-fill.json')
ck('entries 9',len(fill['entries'])==9, [e['op'] for e in fill['entries']])
ck('changed files only anim+hide',sorted(n for n in spec if spec[n]!=copy_spec.get(n))==['anim.json','u4-hide-render.json'])
ck('live not applied (pill still 84)',spec['u4-hide-render.json']['objects']['Tag | SPEED']['runs']==[[84,514]])

# 2 pill family completeness
layout=spec['layout.json']['objects']
kids={}
for n,o in layout.items(): kids.setdefault(o.get('parent'),[]).append(n)
desc=[]; stack=['B036 | Speed heading']
while stack:
    n=stack.pop(); desc.append(n); stack+=kids.get(n,[])
print('DESCENDANTS',sorted(desc), 'parents', {n:layout[n].get('parent') for n in desc})
ck('descendants==pill5',sorted(desc)==sorted(fill['values']['pill_family']))
# any SPEED-named object anywhere drawn overlapping 84-514 not in family?
hide=spec['u4-hide-render.json']
speed_named=sorted(n for n in set(layout)|set(hide['objects'])|set(hide['always_visible']) if 'SPEED' in n.upper())
print('SPEED_NAMED',[(n,hide['objects'].get(n,{}).get('runs'),'AV' if n in hide['always_visible'] else '') for n in speed_named])
ra_named=sorted(n for n in set(layout)|set(hide['objects']) if 'right angle' in n.lower())
print('RA_NAMED',[(n,hide['objects'].get(n,{}).get('runs')) for n in ra_named])
members=set()
for v in spec['assets.json']['groups'].values(): members|=set(v.get('members',[]))
print('MEMBERS_NOT_LAYOUT',sorted(members-set(layout)))
ck('members-not-layout == early RA 3',sorted(members-set(layout))==sorted(fill['values']['right_angle_early_never_drawn']))
# anim channels for pill owners, all paths
for n in fill['values']['pill_family']:
    chs=[(c['path'],c['index'],[k['co'] for k in c['keys']]) for c in spec['anim.json']['channels'] if c['owner']==n]
    print('ANIM',n,chs)
# fades/look mentions of pill names
for fn in ('fades.json','look.json','leaders.json','arrows.json'):
    s=json.dumps(spec.get(fn,{}))
    print('MENTIONS',fn,{n:s.count(n) for n in fill['values']['pill_family']+fill['values']['right_angle_early_never_drawn']})

# 3 grow eval: own cubic bezier F-curve eval
def eval_keys(keys,f):
    ks=sorted(keys,key=lambda k:k['co'][0])
    if f<=ks[0]['co'][0]: return ks[0]['co'][1]
    if f>=ks[-1]['co'][0]: return ks[-1]['co'][1]
    for a,b in zip(ks,ks[1:]):
        if a['co'][0]<=f<=b['co'][0]:
            # solve bezier x(t)=f (handles hr of a, hl of b), Newton
            x0,x1,x2,x3=a['co'][0],a['hr'][0],b['hl'][0],b['co'][0]
            y0,y1,y2,y3=a['co'][1],a['hr'][1],b['hl'][1],b['co'][1]
            t=(f-x0)/max(1e-9,x3-x0)
            for _ in range(60):
                mt=1-t
                x=mt**3*x0+3*mt*mt*t*x1+3*mt*t*t*x2+t**3*x3
                dx=3*mt*mt*(x1-x0)+6*mt*t*(x2-x1)+3*t*t*(x3-x2)
                if abs(dx)<1e-12: break
                t-=(x-f)/dx; t=min(1,max(0,t))
            mt=1-t
            return mt**3*y0+3*mt*mt*t*y1+3*mt*t*t*y2+t**3*y3
for idx in range(3):
    old=[c for c in spec['anim.json']['channels'] if (c['owner'],c['path'],c['index'])==('B036 | Speed heading','scale',idx)][0]
    new=[c for c in copy_spec['anim.json']['channels'] if (c['owner'],c['path'],c['index'])==('B036 | Speed heading','scale',idx)][0]
    vals={f:eval_keys(new['keys'],f) for f in (183,184,185,190,197,198,199,501,514,515)}
    shifted=max(abs(eval_keys(new['keys'],f)-eval_keys(old['keys'],f-101)) for f in range(185,199))
    over=max(eval_keys(new['keys'],f) for f in range(184,502))
    mono=all(eval_keys(new['keys'],f+1)>=eval_keys(new['keys'],f)-1e-12 for f in range(184,198))
    print('SCALE',idx,vals,'shift_err',shifted,'max184-501',over,'mono_grow',mono,'exit_keys',[k['co'] for k in new['keys'][2:]])
    ck(f'scale{idx} ~0@184 full@198 exit kept',vals[184]<1e-4 and abs(vals[198]-1)<1e-9 and [k['co'] for k in new['keys'][2:]]==[k['co'] for k in old['keys'][2:]] and shifted<1e-9)

# 4/5 presence diff independent + hide_plan consumer
import sys; sys.path.insert(0,P+'/kit')
import spec_eval as E
def presence(sp):
    h=sp['u4-hide-render.json']; mem=set()
    for v in sp['assets.json']['groups'].values(): mem|=set(v.get('members',[]))
    uni=sorted(set(h['objects'])|set(h['always_visible'])|set(h['always_hidden'])|mem|set(sp['layout.json']['objects']))
    out={}
    for n in uni:
        a=np.zeros(1962,bool)
        if n in h['objects']:
            for lo,hi in h['objects'][n]['runs']: a[lo-1:hi]=True
        elif n in h['always_hidden']: pass
        else: a[:]=True
        out[n]=a
    return out
pb,pa=presence(spec),presence(copy_spec)
decl={k:tuple(v) for k,v in fill['values']['declared_presence_diff_windows'].items()}
bad=[]
for n in pb:
    d=np.where(pb[n]!=pa[n])[0]+1
    if len(d) and (n not in decl or d[0]<decl[n][0] or d[-1]>decl[n][1]): bad.append((n,int(d[0]),int(d[-1])))
print('UNDECLARED_DIFFS',bad,'judged',len(pb))
ck('diffs only declared',bad==[])
for n in fill['values']['pill_family']:
    f=np.where(pa[n])[0]+1; ck('pill '+n,(int(f[0]),int(f[-1]),len(f))==(185,514,330))
for n in fill['values']['right_angle_early_never_drawn']:
    ck('RA never '+n,not pa[n].any() and int(pb[n].sum())==1962)
for n in fill['values']['right_angle_c3_unchanged']:
    f=np.where(pa[n])[0]+1; ck('C3 RA '+n,bool((pb[n]==pa[n]).all()) and (int(f[0]),int(f[-1]))==(1748,1815))
# consumer: hide_plan on copy
plan=E.hide_plan(copy_spec['u4-hide-render.json'],copy_spec['assets.json'],copy_spec['sets.json'],{'replaces':[],'strokes':[]},(),frame_end=1962)
print('HIDE_PLAN_RA',{n:plan['keyed'].get(n) for n in fill['values']['right_angle_early_never_drawn']})
ck('hide_plan keys RA hidden all frames',all(plan['keyed'].get(n)==[[1,1962]] for n in fill['values']['right_angle_early_never_drawn']))

# 6 siblings: C3 pill scale full-on-word + FOURTH
for n,word in [('B045 | SIZE',1363),('B045 | HISTORY',1420),('B045 | SPEED',1469)]:
    chs=[c for c in spec['anim.json']['channels'] if c['owner']==n and c['path']=='scale']
    print('C3PILL',n,'runs',hide['objects'][n]['runs'],'scale_ch',[(c['index'],[k['co'] for k in c['keys']]) for c in chs],
          'eval@word-1,word',[(eval_keys(chs[0]['keys'],word-1),eval_keys(chs[0]['keys'],word))] if chs else None)
    # parent chain
    par=[]; cur=n
    while layout.get(cur,{}).get('parent'): cur=layout[cur]['parent']; par.append(cur)
    print('  parents',par)
print('FOURTH runs',hide['objects'].get('Indicator | FOURTH',{}).get('runs'),'B046 fourth word above')
print('C1 SIZE runs',hide['objects']['Tag | SIZE']['runs'],'EARLIER',hide['objects']['Tag | EARLIER']['runs'])

# 7 plants on my judge
def story_bad(p):
    out=[]
    for n in fill['values']['pill_family']:
        f=np.where(p[n])[0]+1
        if len(f)==0 or int(f[0])!=185 or int(f[-1])!=514: out.append(n)
    for n in fill['values']['right_angle_early_never_drawn']:
        if p[n].any(): out.append(n)
    return out
def plant(name,mut):
    m={n:a.copy() for n,a in pa.items()}; mut(m)
    un=[]
    for n in m:
        d=np.where(pb.get(n,np.zeros(1962,bool))!=m[n])[0]+1
        if len(d) and (n not in decl or d[0]<decl[n][0] or d[-1]>decl[n][1]): un.append(n)
    print('PLANT',name,'story_bad',story_bad(m),'undeclared',un)
    ck('plant caught '+name,bool(story_bad(m) or un))
plant('pill 1f early',lambda m: m['Tag | SPEED'].__setitem__(183,True))
plant('RA restored C2 only',lambda m: m['Right angle'].__setitem__(slice(680,1298),True))
plant('missed family member Ink|SPEED at 84',lambda m: m['Ink | SPEED'].__setitem__(slice(83,184),True))
plant('unseen spelling Tag | SPEED.001 drawn 84-514',lambda m: m.__setitem__('Tag | SPEED.001',np.r_[np.zeros(83,bool),np.ones(431,bool),np.zeros(1962-514,bool)]))
print('RESULT','PASS' if not fails else 'FAIL '+str(fails))
