# Replace narration text in place (string-level, preserves file formatting). Text only, no timing.
import json,sys,glob
W=sys.argv[1]
SKIP={'B015','B027','B030'}  # held by P051 (J0069) locks
fs={b['id']:b['text'] for b in json.load(open('plans/jobs/P062-full-video/final_script.json'))}
done=[]
for p in sorted(glob.glob(W+'/system/scenes/section-zero/*.json')):
    raw=open(p,encoding='utf-8').read(); d=json.loads(raw); new=raw
    for b in d.get('beats',[]):
        i=b.get('id'); old=(b.get('written') or {}).get('narration')
        if i in fs and old is not None and old.strip()!=fs[i].strip() and i not in SKIP:
            o=json.dumps(old,ensure_ascii=False)[1:-1]; n=json.dumps(fs[i],ensure_ascii=False)[1:-1]
            if new.count(o)!=1:
                o2=json.dumps(old)[1:-1]; n=json.dumps(fs[i])[1:-1]
                assert new.count(o2)==1,(p,i,new.count(o),new.count(o2)); o=o2
            new=new.replace(o,n); done.append((p.split('/')[-1],i))
    if new!=raw:
        json.loads(new); open(p,'w',encoding='utf-8').write(new)
print(done)
