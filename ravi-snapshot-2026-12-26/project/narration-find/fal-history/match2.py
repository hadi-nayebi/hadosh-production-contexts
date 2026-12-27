import json,re,difflib,collections
L=json.load(open('locked-beats.json'))
items=json.load(open('fal-history/requests-raw.json'))['items']
def norm(s): s=s.lower().replace('’',"'").replace('2017','twenty seventeen'); return ' '.join(re.sub(r"[^a-z0-9' ]+"," ",s).split())
def sents(s): return [x for x in re.split(r'(?<=[.?!…])\s+',s.strip()) if x]
R=[]
for it in items:
    i=it['json_input'] or {}; o=it['json_output'] or {}
    R.append(dict(id=it['request_id'],t=it['started_at'],text=i.get('text',''),seed=i.get('seed'),settings=[i.get('exaggeration'),i.get('cfg'),i.get('temperature')],url=(o.get('audio') or {}).get('url'),rsent=[norm(x) for x in sents(i.get('text',''))],rn=norm(i.get('text',''))))
out={};priv=[];summ=collections.Counter();after=collections.Counter()
for b,(u,txt) in L.items():
    bs=[norm(x) for x in sents(txt)];bn=norm(txt)
    full=[r for r in R if r['rn']==bn]
    nearfull=[(round(difflib.SequenceMatcher(None,r['rn'],bn).ratio(),3),r) for r in R]
    nearfull=[x for x in nearfull if x[0]>=0.9 and x[1]['rn']!=bn]
    sent_hits={}
    for k,s in enumerate(bs):
        if len(s.split())<3: continue
        h=[r for r in R if s in r['rsent']]
        if h: sent_hits[k]=h
    kind='exact' if full else 'near' if nearfull else ('sentence' if sent_hits else 'none')
    summ[kind]+=1
    out[b]=dict(unit=u,kind=kind,text=txt,n_sent=len(bs),sentences_matched=sorted(sent_hits),
      best_near=(max(nearfull,key=lambda x:x[0])[0] if nearfull else None),
      near_text=(max(nearfull,key=lambda x:x[0])[1]['text'] if nearfull else None),
      dates=sorted({r['t'][:10] for r in full}|{r['t'][:10] for _,r in nearfull}|{r['t'][:10] for h in sent_hits.values() for r in h}))
    for r in full: priv.append(dict(beat=b,kind='exact',id=r['id'],t=r['t'],seed=r['seed'],settings=r['settings'],url=r['url'],text=r['text']))
    for q,r in nearfull: priv.append(dict(beat=b,kind='near',ratio=q,id=r['id'],t=r['t'],seed=r['seed'],settings=r['settings'],url=r['url'],text=r['text']))
    for k,h in sent_hits.items():
        for r in h: priv.append(dict(beat=b,kind='sentence',sentence=k,id=r['id'],t=r['t'],seed=r['seed'],settings=r['settings'],url=r['url'],text=r['text']))
json.dump(out,open('fal-history/matches.json','w'),indent=1)
json.dump(priv,open('fal-history/private-index.json','w'),indent=1)
print(len(L),summ)
for b,v in out.items():
    if v['kind']!='none': print(b,v['kind'],v['n_sent'],v['sentences_matched'],v['best_near'],v['dates'])
