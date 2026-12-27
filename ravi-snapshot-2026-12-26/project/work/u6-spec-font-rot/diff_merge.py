import json, hashlib, os, sys
W='work/u6-spec-font-rot'
def load(p): return json.load(open(p))
live=load('unit6-build/spec/anim.json'); new=load(W+'/spec-out/anim.json')
def key(c): return (c['owner'],c['path'],c['index'])
for sec in ('channels','static'):
    L={key(c):c for c in live[sec]}; N={key(c):c for c in new[sec]}
    added=sorted(set(N)-set(L)); removed=sorted(set(L)-set(N))
    changed=sorted(k for k in set(L)&set(N) if L[k]!=N[k])
    print(sec,'live',len(L),'new',len(N),'added',len(added),'removed',len(removed),'changed',len(changed))
    print(' added paths',sorted(set(k[1] for k in added)),'owners',len(set(k[0] for k in added)))
    if removed: print(' REMOVED',removed[:10])
    if changed: print(' CHANGED',changed[:10])
    if sec=='channels': added_ch=added
for f in sorted(os.listdir(W+'/spec-out')):
    a='unit6-build/spec/'+f; b=W+'/spec-out/'+f
    if not os.path.exists(a): print(f,'only in new'); continue
    ha=hashlib.sha256(open(a,'rb').read()).hexdigest(); hb=hashlib.sha256(open(b,'rb').read()).hexdigest()
    print(f,'IDENTICAL' if ha==hb else 'differs')
face=load(W+'/pending-out/u6-facing.json')
print('facing',face['facing']); print('census kinds', {k:sum(1 for c in face['census'].values() if c['kind']==k) for k in ('engraved','label')})
if '--merge' in sys.argv:
    # merge ONLY added FONT rotation rows + refused text into live anim; facing file to live spec-pending
    assert all(k[1]=='rotation_quaternion' for k in added_ch)
    rows=[c for c in new['channels'] if key(c) in set(added_ch)]
    live['channels'].extend(rows); live['refused']=new['refused']
    json.dump(live,open('unit6-build/spec/anim.json','w'),indent=1,ensure_ascii=False)
    json.dump(face,open('unit6-build/spec-pending/u6-facing.json','w'),indent=1,ensure_ascii=False)
    print('MERGED rows',len(rows),'into live anim; facing -> unit6-build/spec-pending/u6-facing.json')
