#!/usr/bin/env python3
"""LIVE-PROMO-PREP: materialize exact git trees (live, staging) locally by blob sha.
Seeds by hardlink from local trees with matching blobs; fetches the rest by blob API (budgeted)."""
import os,sys,json,hashlib,base64,shutil
sys.path.insert(0,os.path.expanduser('~/workspace/custom-connectors/custom.github-pat/bin'))
os.environ.setdefault('GH_CALLER','LIVE-PROMO-PREP')
P=os.path.expanduser('~/workspace/section-zero/polish')
import glob
SEEDROOTS=['work/inbox-val','work/9221/root4','work/u04-staging','work/u03-staging','work/alt-wt','work/9221/root','work/9221/root2','work/9221/root3']+sorted({d[:-len('/system')] for d in glob.glob(P+'/work/*/*/system')+glob.glob(P+'/work/*/system')}, key=lambda x:-os.path.getmtime(x))
def g(p):
    d=open(p,'rb').read(); return hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()
def main(treefile,out,maxcalls):
    T={t['path']:t['sha'] for t in json.load(open(treefile))['body']['tree'] if t['type']=='blob'}
    idx={}
    need=set(T.values())
    for r in SEEDROOTS:
        R=r if r.startswith('/') else os.path.join(P,r)
        for rel,sha in T.items():
            if sha in idx: continue
            q=os.path.join(R,rel)
            if os.path.isfile(q) and g(q)==sha: idx[sha]=q
    # also try any seed path with same sha for different rel (rare) - skip
    miss=[rel for rel,s in T.items() if s not in idx]
    print('seeded',len(T)-len(miss),'missing',len(miss),flush=True)
    import gh
    calls=0
    for rel in miss:
        s=T[rel]
        if s in idx: continue
        if calls>=maxcalls: print('BUDGET STOP'); break
        st,b=gh.call('GET','/repos/hadi-nayebi/hadosh-production-contexts/git/blobs/'+s)
        calls+=1
        if st!=200 or 'content' not in b: print('FETCH FAIL',rel,st,str(b)[:120]); break
        data=base64.b64decode(b['content'])
        tmp=os.path.join(P,'work/live-promo/blobs',s); os.makedirs(os.path.dirname(tmp),exist_ok=True)
        open(tmp,'wb').write(data); assert g(tmp)==s; idx[s]=tmp
    O=os.path.join(P,out)
    for rel,s in T.items():
        if s not in idx: print('MISSING',rel); continue
        d=os.path.join(O,rel); os.makedirs(os.path.dirname(d),exist_ok=True)
        if os.path.lexists(d): os.remove(d)
        try: os.link(idx[s],d)
        except OSError: shutil.copyfile(idx[s],d)
    bad=[rel for rel,s in T.items() if not os.path.isfile(os.path.join(O,rel)) or g(os.path.join(O,rel))!=s]
    print(json.dumps({'out':out,'files':len(T),'fetched':calls,'bad':len(bad),'bad_sample':bad[:5]}))
if __name__=='__main__': main(sys.argv[1],sys.argv[2],int(sys.argv[3]))
