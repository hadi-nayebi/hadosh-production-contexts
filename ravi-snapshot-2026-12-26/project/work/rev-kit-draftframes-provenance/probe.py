import sys, os, json, shutil, tempfile, time
sys.path.insert(0, 'draft')
import draft_core as D

fails=[]
def ok(name, cond, extra=''):
    print(('PASS' if cond else 'FAIL'), name, extra if not cond else '')
    if not cond: fails.append(name)

# live chunks: frame_problems + manifest staleness (read-only)
t=json.load(open('draft/u3/chunks.json'))
for c in t['chunks'][:3]:
    fo=D.chunk_folder('draft','u3',c['id'])
    p=D.frame_problems(fo,c)
    m,_=D.read_manifest(fo)
    mp=D.manifest_problems(fo,'u3',c,m['blend_sha256']) if m else ['no manifest']
    print('LIVE',c['id'],'frame_problems',len(p),'manifest_problems',mp)

# scratch chunk from a real live frame copy (copyfile, inode differs)
src='draft/u3/c03/f_1303.png'
assert os.path.isfile(src), src
tmp=tempfile.mkdtemp(dir='work/rev-kit-draftframes-provenance')
fo=os.path.join(tmp,'c99'); os.makedirs(fo)
chunk={'id':'c99','start':1,'end':7}
# frames on step-3 grid: render_frames
rf=D.render_frames(chunk); print('render_frames',rf)
man={'unit':'u9','chunk':'c99','start':1,'end':7,'percent':40,'step':3,'samples':1,
     'blend':'x.blend','blend_sha256':'a'*64,'inputs':[{'kind':'script','path':x,'sha256':D.sha256_file(x)} for x in sorted(D.SCRIPT_INPUTS)]}
# discover exact MANIFEST_KEYS
print('MANIFEST_KEYS',sorted(D.MANIFEST_KEYS))
man={k:man[k] for k in D.MANIFEST_KEYS}
mpath=os.path.join(fo,D.MANIFEST)
json.dump(man,open(mpath,'w'))
base=time.time()-10000
os.utime(mpath,(base,base))
for f in rf:
    q=os.path.join(fo,D.PATTERN%f); shutil.copyfile(src,q)
    assert os.stat(q).st_ino!=os.stat(src).st_ino
    os.utime(q,(base+100,base+100))
ok('honest scratch passes', D.frame_problems(fo,chunk)=={}, D.frame_problems(fo,chunk))

# stale restored with preserved mtime (cp -p shape)
q=os.path.join(fo,D.PATTERN%rf[0]); os.utime(q,(base-3600,base-3600))
p=D.frame_problems(fo,chunk)
ok('preserved-mtime stale refused by name', rf[0] in p and 'stale frame' in p[rf[0]], p)
moved=D.quarantine_chunk(fo,chunk,'u9','a'*64)
ok('quarantine moves only stale', moved==[rf[0]] and not os.path.lexists(q), moved)
shutil.copyfile(src,q); os.utime(q,(base+200,base+200))
ok('redrawn passes', D.frame_problems(fo,chunk)=={})

# equal mtime boundary
os.utime(q,(base,base))
ok('equal-mtime frame passes (boundary)', D.frame_problems(fo,chunk)=={}, D.frame_problems(fo,chunk))
os.utime(q,(base-0.001,base-0.001))
ok('1ms older refused', rf[0] in D.frame_problems(fo,chunk))
os.utime(q,(base+200,base+200))

# manifest rewritten after frames -> all stale, fail-closed
os.utime(mpath,(base+1000,base+1000))
p=D.frame_problems(fo,chunk)
ok('manifest rewritten after frames: all refused stale', len(p)==len(rf) and all('stale' in v for v in p.values()), p)
os.utime(mpath,(base,base))

# stale content with fresh mtime: named limit, passes (document, not silent)
ok('fresh-mtime stale copy passes = named limit', D.frame_problems(fo,chunk)=={})

# hostile manifest shapes: wrong-type/unhashable-ish
for name,content in [('list','[]'),('bool start',json.dumps(dict(man,start=True))),
                     ('inputs dict',json.dumps(dict(man,inputs={'a':1}))),
                     ('inputs unhashable entry',json.dumps(dict(man,inputs=[{'kind':['x'],'path':1,'sha256':None}]))),
                     ('extra key',json.dumps(dict(man,zzz=1))),
                     ('blend_sha int',json.dumps(dict(man,blend_sha256=3)))]:
    open(mpath,'w').write(content); os.utime(mpath,(base,base))
    try:
        p=D.frame_problems(fo,chunk)
        ok('hostile manifest %s refused by name'%name, len(p)==len(rf) and all('provenance unjudged' in v for v in p.values()), p)
    except Exception as e:
        ok('hostile manifest %s refused by name'%name, False, 'crash %r'%e)
json.dump(man,open(mpath,'w')); os.utime(mpath,(base,base))
ok('restored manifest passes', D.frame_problems(fo,chunk)=={})

# pending inputs=None manifest: frame_problems passes, manifest_problems refuses (consumer covers)
json.dump(dict(man,inputs=None),open(mpath,'w')); os.utime(mpath,(base,base))
mp=D.manifest_problems(fo,'u9',chunk,'a'*64)
ok('pending inputs refused by manifest_problems', bool(mp), mp)
json.dump(man,open(mpath,'w')); os.utime(mpath,(base,base))

# symlink frame to stale target refused; broken symlink refused by png_check
q2=os.path.join(fo,D.PATTERN%rf[1]); os.remove(q2)
stale=os.path.join(tmp,'stale.png'); shutil.copyfile(src,stale); os.utime(stale,(base-5000,base-5000))
os.symlink(os.path.abspath(stale),q2)
p=D.frame_problems(fo,chunk)
ok('symlink to stale target refused', rf[1] in p and 'stale' in p[rf[1]], p)
os.remove(q2); os.symlink(os.path.join(tmp,'gone.png'),q2)
p=D.frame_problems(fo,chunk)
ok('broken symlink frame refused', rf[1] in p, p)

print('FAILURES', fails if fails else 'none')
sys.exit(1 if fails else 0)
