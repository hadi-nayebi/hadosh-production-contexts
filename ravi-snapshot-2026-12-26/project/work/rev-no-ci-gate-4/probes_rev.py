import hashlib, json, os, shutil, subprocess, sys, tempfile
SRC=os.path.expanduser('~/workspace/projects/section-zero-blender')
T=tempfile.mkdtemp(prefix='tree-',dir=os.path.join(SRC,'work/rev-no-ci-gate-4'))
def w(p,data,mode='w'):
    os.makedirs(os.path.dirname(os.path.join(T,p)),exist_ok=True)
    with open(os.path.join(T,p),mode) as f:f.write(data)
def sha(p):return hashlib.sha256(open(os.path.join(T,p),'rb').read()).hexdigest()
for f in ('film_gate.py','trace_open.py','pin_compare.py'):shutil.copy(os.path.join(SRC,'draft',f),os.path.join(T,'draft',f) if os.makedirs(os.path.join(T,'draft'),exist_ok=True) is None else '')
w('draft/locked-parts.json','{"parts":[]}')
w('draft/draft_core.py','import sys;sys.exit(0)\n')
w('draft/u9/chunks.json',json.dumps({'unit':'u9','frames':100,'chunks':[{'id':'c01','start':1,'end':100}]}))
B='b'*64; R='a'*64
w('draft/u9/c01/manifest.json',json.dumps({'unit':'u9','chunk':'c01','start':1,'end':100,'percent':40,'step':3,'samples':1,'blend':T+'/unit9-build/x.blend','blend_sha256':B,'inputs':None}))
# fake compare: reads spec decl.json (+ extra.json if present, + /tmp file if decl says so), writes proof
w('unit9-build/compare_gen_fake.py','''
import json,os,sys
dd=sys.argv[1]; out=sys.argv[sys.argv.index('--out')+1]
decl=json.load(open(os.path.join(os.path.dirname(__file__),'spec','decl.json')))
extra=os.path.join(os.path.dirname(__file__),'spec','extra.json')
if os.path.exists(extra): json.load(open(extra))
if decl.get('read_tmp'): open('/tmp/rev-gate4-secret.txt').read()
if decl.get('touch_input'):
    p=os.path.join(os.path.dirname(__file__),'spec','decl.json'); orig=open(p).read()
    open(p,'w').write('{"tampered":true}'); open(p,'w').write(orig)
json.dump({'job':'U9-COMPARE','verdict':'PASS','n_fails':0,'frames':[1,100]},open(out,'w'))
''')
w('unit9-build/spec/decl.json','{"ok":true}')
# dumps: gen sealed, ref plain
sys.path.insert(0,os.path.join(T,'draft')); import film_gate as G
shapes={'mw.f32':[100,1,12],'col.f32':[100,1,4],'pres.u8':[100,1],'ch.f32':[100,1]}
item={'mw.f32':4,'col.f32':4,'pres.u8':1,'ch.f32':4}
for lab,src in (('gen',B),('ref',R)):
    for x,sh in shapes.items():
        n=item[x]
        for v in sh:n*=v
        w('unit9-build/dump/%s.%s'%(lab,x),b'\0'*n,'wb')
    h={'label':lab,'sha256_before':src,'sha256_after':src,'frames':[1,100],'keys':['A'],'shapes':shapes}
    if lab=='gen':
        h['files_sha256']={'gen.'+x:sha('unit9-build/dump/gen.'+x) for x in shapes}
        h['head_sha256']=G.head_digest(h)
    w('unit9-build/dump/%s.json'%lab,json.dumps(h))
def run(*a):
    r=subprocess.run([sys.executable]+list(a),cwd=T,capture_output=True,text=True)
    tail=[l for l in (r.stdout+r.stderr).splitlines() if l.strip()]
    return r.returncode,(tail[-1][:220] if tail else '')
def probe(name,*a):
    rc,msg=run(*a);print('PROBE %-42s rc=%d %s'%(name,rc,msg));return rc
probe('pin-write','draft/pin_compare.py','u9','unit9-build/compare_gen_fake.py','unit9-build/dump','gen','ref','U9-COMPARE','--by','REV-TEST','--write')
pin=json.load(open(os.path.join(T,'draft/u9/compare.json')));print('pin inputs',pin['inputs_sha256'])
probe('honest-df','draft/film_gate.py','record','u9','c01','draft-frames')
probe('honest-cmp','draft/film_gate.py','record','u9','c01','every-frame-compare')
w('out.mp4','x');w('out.mp4.report.json',json.dumps({'kind':'chunk','unit':'u9','chunk':'c01','blend_sha256':B,'out_sha256':sha('out.mp4')}))
os.makedirs(os.path.join(T,'dest'),exist_ok=True)
probe('honest-deliver','draft/film_gate.py','deliver','out.mp4.report.json','dest/a.mp4')
# R1 edit decl after record
w('unit9-build/spec/decl.json','{"ok":true,"widened":1}')
probe('R1-decl-edited-after-record-deliver','draft/film_gate.py','deliver','out.mp4.report.json','dest/r1.mp4')
probe('decl-edited-before-record','draft/film_gate.py','record','u9','c01','every-frame-compare')
w('unit9-build/spec/decl.json','{"ok":true}')
# conditional unpinned read (not read at pin time)
w('unit9-build/spec/extra.json','{"x":1}')
probe('conditional-unpinned-read','draft/film_gate.py','record','u9','c01','every-frame-compare')
os.unlink(os.path.join(T,'unit9-build/spec/extra.json'))
# header without seal
h=json.load(open(os.path.join(T,'unit9-build/dump/gen.json')));orig=dict(h)
for k in ('files_sha256','head_sha256'):h.pop(k)
w('unit9-build/dump/gen.json',json.dumps(h))
probe('header-no-seal','draft/film_gate.py','record','u9','c01','every-frame-compare')
# partial re-dump: header gone
os.unlink(os.path.join(T,'unit9-build/dump/gen.json'))
probe('partial-redump-no-header','draft/film_gate.py','record','u9','c01','every-frame-compare')
# truncated data under sealed header
w('unit9-build/dump/gen.json',json.dumps(orig))
with open(os.path.join(T,'unit9-build/dump/gen.mw.f32'),'r+b') as f:f.truncate(100)
probe('truncated-data-sealed-header','draft/film_gate.py','record','u9','c01','every-frame-compare')
# UNLISTED: rewrite data AND hand-edit files_sha256 to match (head_sha256 unchanged: it excludes files_sha256)
n=100*12*4;w('unit9-build/dump/gen.mw.f32',b'\x01'*n,'wb')
h=dict(orig);h['files_sha256']=dict(orig['files_sha256']);h['files_sha256']['gen.mw.f32']=sha('unit9-build/dump/gen.mw.f32')
w('unit9-build/dump/gen.json',json.dumps(h))
probe('UNLISTED-data+files_sha256-handedit','draft/film_gate.py','record','u9','c01','every-frame-compare')
probe('UNLISTED-then-deliver','draft/film_gate.py','deliver','out.mp4.report.json','dest/u.mp4')
# restore honest gen
w('unit9-build/dump/gen.mw.f32',b'\0'*n,'wb');w('unit9-build/dump/gen.json',json.dumps(orig))
# round-3 pin (no inputs)
p=dict(pin);p.pop('inputs_sha256');w('draft/u9/compare.json',json.dumps(p))
probe('round3-pin-no-inputs','draft/film_gate.py','record','u9','c01','every-frame-compare')
w('draft/u9/compare.json',json.dumps(pin))
# n_fails shapes via proof_problem directly
m={'start':1,'end':100}
for val in ('MISSING',True,0.0,'0',1,0,None):
    pr={'job':'U9-COMPARE','verdict':'PASS','frames':[1,100]}
    if val!='MISSING':pr['n_fails']=val
    pp=os.path.join(T,'proof.json');json.dump(pr,open(pp,'w'))
    print('PROBE n_fails=%-8r -> %s'%(val,G.proof_problem(pp,pin,m)))
print('tree',T)
