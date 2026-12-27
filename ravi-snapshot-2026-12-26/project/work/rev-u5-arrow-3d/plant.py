import json, os, shutil, sys, tempfile, copy
sys.path.insert(0,'kit'); import arrow_layer as AL
src='unit5-build/spec'
def run(name, mut):
    top=tempfile.mkdtemp(prefix='rev-u5a3d-'); d=os.path.join(top,'spec'); os.mkdir(d)
    try:
        for fn in os.listdir(src):
            p=os.path.join(src,fn)
            if os.path.isfile(p): shutil.copyfile(p, os.path.join(d,fn))
        for fn in os.listdir('unit5-build'):
            if fn.startswith('spec-') and fn.endswith('.json'): shutil.copyfile(os.path.join('unit5-build',fn), os.path.join(top, fn))
        a=json.load(open(os.path.join(d,'arrows.json'))); mut(a); json.dump(a,open(os.path.join(d,'arrows.json'),'w'))
        try:
            AL.plan_layer(d); print('%-40s ACCEPTED (finding)'%name)
        except Exception as e:
            print('%-40s refused: %s: %s'%(name,type(e).__name__,str(e)[:140]))
    finally: shutil.rmtree(top)
def it0(a): return a['tip_arrows']['items'][0]
run('baseline (copy)', lambda a: None)
run('hub trailing space', lambda a: it0(a)['hub_spans'][1].__setitem__(2,'Hub | distant '))
run('hub as int', lambda a: it0(a)['hub_spans'][1].__setitem__(2,7))
run('span last as float 929.5', lambda a: it0(a)['hub_spans'][0].__setitem__(1,929.5))
run('shaft_d string "0.001"', lambda a: it0(a).__setitem__('shaft_d','0.001'))
run('tip key co inf', lambda a: it0(a)['tip_keys']['x'][0].__setitem__('co',[1.0,float('inf')]))
