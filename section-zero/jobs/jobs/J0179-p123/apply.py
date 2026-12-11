import json
P='wt/system/scenes/section-zero/b036-040.json'
f=json.load(open(P)); rows=json.load(open('pulse_rows.json'))
def find(n,i):
    if isinstance(n,list):
        for x in n:
            r=find(x,i)
            if r: return r
        return None
    if n.get('id')==i: return n
    for c in n.get('children',[]):
        r=find(c,i)
        if r: return r
root=f['nodes']['in-film-8']
# 1) move-window shifts so each named object is at rest during its pulse
SHIFT=[('b36-boat-speedboat',248.316667,249.116667,0.45,'B037 lift now starts after the "speedboat" pulse settles, on "points above"'),
       ('b36-boat-houseboat',250.366667,251.166667,0.30,'B037 sink now starts after the "houseboat" pulse settles, on "points below"'),
       ('b36-boat-speedboat',253.116667,254.116667,0.05,'B038 rise starts after the "speedboat" pulse settles')]
def shift(n,t0,t1,d):
    c=0
    for k,v in (n.get('tracks') or {}).items():
        if isinstance(v,list) and v and isinstance(v[0],list):
            for x in v:
                if t0-1e-4<=x[0]<=t1+1e-4: x[0]=round(x[0]+d,6); c+=1
            ts=[x[0] for x in v]; assert ts==sorted(ts),(n['id'],k)
    for ch in n.get('children',[]): c+=shift(ch,t0,t1,d)
    return c
for nid,t0,t1,d,why in SHIFT:
    print(nid,t0,'+',d,'keys',shift(find(root,nid),t0,t1,d))
# 2) signals + scale adds
f.setdefault('signals',{})
for r in rows:
    name='pulse-%s-%s'%(r['word'],r['beat'].lower())
    f['signals'][name]={'type':'pulse','at':r['at_node'],'amount':0.1,'attack':0.15,'release':0.2,
        'mention':'%s "%s"'%(r['beat'],r['word']),
        'sync':'peak %.3f = waveform stressed onset %.3f (film %.3f) - 0.02; node clock = film - 2.1333 (P123/J0179)'%(r['peak_node'],r['onset_node'],r['onset_film'])}
    n=find(root,r['node']); tr=n.setdefault('tracks',{})
    base=tr.get('scale',1)
    if isinstance(base,dict) and 'add' in base: base['add'].append({'signal':name,'out':'scale','gain':1})
    else: tr['scale']={'base':base,'add':[{'signal':name,'out':'scale','gain':1}]}
    print(name,r['node'],r['at_node'])
for b in f['beats']:
    if b['id'] in ('B037','B038'):
        b['visual']['notes_build']+=' P123/J0179: pulses on spoken names (chip/ring/label +10%%, peak 20 ms before the waveform stressed onset); %s'%('; '.join(w for _,_,_,_,w in SHIFT if ('B037' in w)==(b['id']=='B037')))
json.dump(f,open(P,'w'),ensure_ascii=False,indent=1); open(P,'a').write('\n')
