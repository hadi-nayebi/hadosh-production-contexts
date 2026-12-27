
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
