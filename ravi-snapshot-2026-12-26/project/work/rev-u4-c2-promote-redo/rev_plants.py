"""Independent REV-U4-C2-PROMOTE-REDO plants: real CLI on temp copies only.
From PROJ `python3 work/rev-u4-c2-promote-redo/rev_plants.py`"""
import hashlib, json, os, shutil, subprocess, sys, tempfile
PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PREP = os.path.join(PROJ, 'work/u4-c2-merge-prep/prep_c2.py')
R = []
def sha_tree(root):
    return {os.path.relpath(os.path.join(dp,f),root): hashlib.sha256(open(os.path.join(dp,f),'rb').read()).hexdigest()
            for dp,_,fs in os.walk(root) for f in fs}
def tree(root, files):
    os.makedirs(root)
    for fn,d in files.items():
        p=os.path.join(root,fn)
        json.dump(d,open(p,'w')) if fn.endswith('.json') else open(p,'w').write(d)
def fixture(base, live_extra=None, copy_extra=None, nonjson_copy='same\n'):
    live,copy_=os.path.join(base,'live'),os.path.join(base,'copy')
    lf={'a.json':{'x':1,'deep':{'y':1}},'b.json':{'y':[1,2]},'notes.tsv':'same\n'}; lf.update(live_extra or {})
    cf={'a.json':{'x':2,'deep':{'y':1}},'b.json':{'y':[1,2]},'notes.tsv':nonjson_copy}; cf.update(copy_extra or {})
    tree(live,lf); tree(copy_,cf)
    state=os.path.join(base,'state.json')
    json.dump({'live_sha256':sha_tree(live),'copy_sha256':sha_tree(copy_)},open(state,'w'))
    return live,copy_,state
def cli(*args):
    p=subprocess.run([sys.executable,PREP,*args],capture_output=True,text=True)
    return p.returncode,(p.stdout+p.stderr).strip()
def plant(name, fn):
    base=tempfile.mkdtemp(prefix='rev-promote-')
    try:
        ok,detail=fn(base); R.append((name,ok,detail))
    except Exception as e:
        R.append((name,False,'EXC %r'%e))
    finally: shutil.rmtree(base,ignore_errors=True)
def refuse(name, mutate, needle, **kw):
    def fn(base):
        live,copy_,state=fixture(base,**kw)
        backup=os.path.join(base,'bk'); mutate(base,live,copy_,state,backup); before=sha_tree(live)
        rc,out=cli('--promote','--live',live,'--copy',copy_,'--prep-state',state,'--backup',backup)
        return (rc!=0 and needle in out and sha_tree(live)==before and not os.path.lexists(backup) or (rc!=0 and needle in out and sha_tree(live)==before and 'already exists' in needle)), 'rc=%d %s'%(rc,out.splitlines()[-1] if out else '')
    plant(name,fn)
# good promote via CLI + backup-first contents + sha256sum -c + identity 0
def good(base):
    live,copy_,state=fixture(base); backup=os.path.join(base,'promote-backup-2026-12-26-9999')
    rc,out=cli('--promote','--live',live,'--copy',copy_,'--prep-state',state,'--backup',backup)
    sums=subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=backup,capture_output=True,text=True)
    ok=(rc==0 and 'identity diff paths 0' in out and json.load(open(os.path.join(live,'a.json')))['x']==2
        and json.load(open(os.path.join(backup,'live-spec-before-promote','a.json')))['x']==1
        and json.load(open(os.path.join(backup,'spec-c2-promoted','a.json')))['x']==2
        and open(os.path.join(live,'notes.tsv')).read()=='same\n' and sums.returncode==0
        and sums.stdout.count(': OK')==6)
    rc2,out2=cli('--verify-only','--live',live,'--copy',copy_)
    return ok and rc2==0 and 'diff paths 0' in out2, out+' | verify rc=%d'%rc2
plant('good promote CLI backup-first identity 0',good)
refuse('drifted live value',lambda b,l,c,s,bk: json.dump({'x':99,'deep':{'y':1}},open(os.path.join(l,'a.json'),'w')),'live spec drift since prep in a.json')
refuse('new file in live after prep',lambda b,l,c,s,bk: open(os.path.join(l,'new.json'),'w').write('{}'),'live spec drift since prep in new.json')
refuse('drifted copy',lambda b,l,c,s,bk: json.dump({'x':3,'deep':{'y':1}},open(os.path.join(c,'a.json'),'w')),'spec-c2 copy drift since prep in a.json')
refuse('deleted copy file',lambda b,l,c,s,bk: os.remove(os.path.join(c,'b.json')),'spec-c2 copy drift since prep in b.json')
refuse('existing backup',lambda b,l,c,s,bk: os.makedirs(bk),'backup dir already exists')
refuse('missing prep-state',lambda b,l,c,s,bk: os.remove(s),'prep-state missing')
refuse('malformed prep-state',lambda b,l,c,s,bk: open(s,'w').write('{bad'),'prep-state malformed JSON')
refuse('prep-state list not object',lambda b,l,c,s,bk: json.dump([1],open(s,'w')),'prep-state is not an object')
refuse('prep-state empty hashes',lambda b,l,c,s,bk: json.dump({'live_sha256':{},'copy_sha256':{}},open(s,'w')),'hashes missing/empty')
def stale(b,l,c,s,bk):  # state from an older live (x=0), live now x=1
    st=json.load(open(s)); st['live_sha256']['a.json']=hashlib.sha256(b'old').hexdigest(); json.dump(st,open(s,'w'))
refuse('stale prep-state hashes',stale,'live spec drift since prep in a.json')
refuse('non-JSON diff live vs copy',lambda b,l,c,s,bk: None,'non-JSON layers differ live vs copy: notes.tsv',nonjson_copy='DIFF\n')
refuse('backup inside live',lambda b,l,c,s,bk: None,'backup dir inside live spec')  # placeholder replaced below
R.pop()  # redo properly: backup path inside live needs custom cli call
def bk_inside(base):
    live,copy_,state=fixture(base); before=sha_tree(live)
    rc,out=cli('--promote','--live',live,'--copy',copy_,'--prep-state',state,'--backup',os.path.join(live,'bk'))
    return rc!=0 and 'backup dir inside live spec' in out and sha_tree(live)==before, out
plant('backup inside live',bk_inside)
def no_backup(base):
    live,copy_,state=fixture(base); before=sha_tree(live)
    rc,out=cli('--promote','--live',live,'--copy',copy_,'--prep-state',state)
    return rc!=0 and 'backup missing' in out and sha_tree(live)==before, out
plant('missing --backup flag',no_backup)
def unknown_arg(base):
    live,copy_,state=fixture(base)
    rc,out=cli('--promote','--live',live,'--copy',copy_,'--backup',os.path.join(base,'bk'),'--force')
    return rc==2 and 'unknown argument' in out, out
plant('unknown --force arg refused',unknown_arg)
# verify-allow abuse (live x=1 vs copy x=2, deep.y same)
def verify(name, allows, want_rc, needle):
    def fn(base):
        live,copy_,state=fixture(base); args=['--verify-only','--live',live,'--copy',copy_]
        for a in allows: args+=['--allow',a]
        rc,out=cli(*args); return rc==want_rc and needle in out, 'rc=%d %s'%(rc,out.replace(chr(10),' / '))
    plant(name,fn)
verify('verify unallowed diff',['b.json:y'],1,'identity diff not allowed: a.json:x')
verify('verify exact allow passes',['a.json:x'],0,'IDENTITY VERIFY PASS: diff paths 1, allowed bookkeeping 1')
verify('verify wildcard allow refused',['a.json:*'],1,'stale allow')
verify('verify parent-path allow refused',['a.json:deep'],1,'identity diff not allowed: a.json:x')
verify('verify stale allow refused',['a.json:x','a.json:deep.y'],1,'stale allow')
verify('verify duplicate allow (count check)',['a.json:x','a.json:x'],0,'allowed bookkeeping 2')
def malformed_verify(base):
    live,copy_,state=fixture(base); open(os.path.join(live,'a.json'),'w').write('{bad')
    rc,out=cli('--verify-only','--live',live,'--copy',copy_)
    return rc!=0, 'rc=%d tail=%s'%(rc,out.splitlines()[-1] if out else '')
plant('verify malformed live JSON fails (named?)',malformed_verify)
def extra_live_json(base):  # forged-state shape: extra JSON only in live, state matches both
    live,copy_,state=fixture(base,live_extra={'extra.json':{'z':1}})
    rc,out=cli('--promote','--live',live,'--copy',copy_,'--prep-state',state,'--backup',os.path.join(base,'bk'))
    return rc!=0, 'rc=%d %s live_a_x=%s'%(rc,out,json.load(open(os.path.join(live,'a.json')))['x'])
plant('extra live-only JSON (forged state) outcome',extra_live_json)
for n,ok,d in R: print('plant %-46s %s %s'%(n,'OK' if ok else 'FAIL',d))
print('rev promote plants %d/%d ok'%(sum(ok for _,ok,_ in R),len(R)))
