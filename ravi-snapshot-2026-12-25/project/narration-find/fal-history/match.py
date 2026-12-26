import json,re,ast,difflib,collections
L=json.load(open('locked-beats.json'))
L={k:v for k,v in L.items() if v[0]>=7}
items=json.load(open('fal-history/requests-raw.json'))['items']
def norm(s): s=s.lower().replace('’',"'").replace('2017','twenty seventeen'); return re.sub(r"[^a-z0-9' ]+"," ",s).split()
def sents(s): return [x for x in re.split(r'(?<=[.?!])\s+',s.strip()) if x]
reqs=[]
for it in items:
    inp=it['json_input'] if isinstance(it['json_input'],dict) else ast.literal_eval(it['json_input'] or '{}')
    out=it['json_output'] if isinstance(it['json_output'],dict) else (ast.literal_eval(it['json_output']) if it['json_output'] else {})
    inp=inp or {}; out=out or {}
    reqs.append(dict(id=it['request_id'],t=it['started_at'],text=inp.get('text',''),seed=inp.get('seed'),ex=inp.get('exaggeration'),cfg=inp.get('cfg'),temp=inp.get('temperature'),ref=(inp.get('audio_url') or '').split('/')[-1],url=(out.get('audio') or {}).get('url')))
res={};priv=[]
for b,(u,txt) in L.items():
    bn=norm(txt);best=[]
    for r in reqs:
        rn=norm(r['text'])
        if not rn: continue
        if rn==bn: kind='exact'
        elif ' '.join(rn) in ' '.join(bn) and len(rn)>=4: kind='sentence-exact'
        else:
            q=difflib.SequenceMatcher(None,rn,bn).ratio()
            kind='near' if q>=0.85 else None
        if kind: best.append((kind,r))
    res[b]=dict(unit=u,text=txt,matches=[dict(kind=k,date=r['t'][:10],text=r['text'],seed=r['seed'],settings=[r['ex'],r['cfg'],r['temp']],ref=r['ref']) for k,r in best])
    for k,r in best: priv.append(dict(beat=b,kind=k,**r))
json.dump(res,open('fal-history/matches.json','w'),indent=1)
json.dump(priv,open('fal-history/private-index.json','w'),indent=1)
c=collections.Counter()
for b,v in res.items():
    ks=[m['kind'] for m in v['matches']]
    c['exact' if 'exact' in ks else 'sentence-exact' if 'sentence-exact' in ks else 'near' if 'near' in ks else 'none']+=1
print(len(L),c)
for b,v in res.items():
    if v['matches']: print(b,[(m['kind'],m['date'],m['seed']) for m in v['matches']][:8])
print(collections.Counter((r['ref'],r['ex'],r['cfg'],r['temp']) for r in reqs).most_common(8))
