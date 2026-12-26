import sys, os, shutil
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build'))
import numpy as np
import compare_gen_fix1 as C

dd = os.path.expanduser('~/workspace/projects/section-zero-blender/unit2-build/scratch/rev-u2-compare-camera-filter-2/dumps')
shutil.rmtree(dd, ignore_errors=True); os.makedirs(dd)
sets = C.intended_sets()
F = 120
kept = sorted(n for n,o in sets['layout'].items() if o['group'].startswith('u2_props')
              and n not in sets['labels'] and n not in sets['flights']
              and n not in sets['flight_subtree'] and n not in sets['p1_subtree'])[0]
keys = ['Camera | Wide \u2192 Tray', kept]
types = {keys[0]:'CAMERA', kept:'MESH'}
def base():
    mw = np.tile(np.eye(3,4),(F,len(keys),1,1)).astype(np.float64)
    mw[:,1,2,3] = -5.0; mw[:,1,0,3] = 0.5
    return mw.reshape(F,len(keys),12), np.ones((F,len(keys),4)), np.ones((F,len(keys)),np.uint8)
CH = list(C.CAMERA_INTRINSICS)
VALS = [35.0,36.0,0.0,0.0,0.1,1000.0]
def run(gen_chans=CH, gen_ch=None, ref_chans=CH, ref_ch=None, gen_res=(1280.0,720.0), ref_res=(1280.0,720.0)):
    mw,col,pres = base()
    gch = np.tile(VALS,(F,1)) if gen_ch is None else gen_ch
    rch = np.tile(VALS,(F,1)) if ref_ch is None else ref_ch
    C._write_dump(dd,'fix1',keys,types,ref_chans,mw,col,pres,rch,res=ref_res)
    C._write_dump(dd,'gen',keys,types,gen_chans,mw,col,pres,gch,res=gen_res)
    rep = C.compare(dd, require_fixes=False)
    camfails = [f for f in rep['fails'] if 'camera' in f.get('kind','')]
    return rep, camfails

rep,cf = run(); print('BASELINE verdict',rep['verdict'],'n_fails',rep['n_fails'],'camfails',cf,'worst',rep['camera']['worst_px'],'judged',rep['camera']['points_judged'])
results=[]
def check(name, expect_camfail, **kw):
    try:
        rep,cf = run(**kw)
        got = bool(cf)
        ok = got==expect_camfail
        results.append(ok)
        print(('OK  ' if ok else 'BAD ')+name, 'camfail=',got, [f['why'] for f in cf][:2], 'worst',rep['camera']['worst_px'])
    except Exception as e:
        results.append(False); print('CRASH',name,type(e).__name__,e)

badvals = {'camera|lens':50.0,'camera|sensor_width':18.0,'camera|shift_x':0.1,'camera|shift_y':-0.1,'camera|clip_start':0.5,'camera|clip_end':500.0}
for i,name in enumerate(CH):
    for side in ('gen','ref'):
        ch=np.tile(VALS,(F,1)); ch[:,i]=badvals[name]
        check(f'{side} {name} differs', True, **({side+'_ch':ch}))
        ch=np.tile(VALS,(F,1)); ch[57,i]=np.nan
        check(f'{side} {name} nan one frame', True, **({side+'_ch':ch}))
        chans=[c for c in CH if c!=name]; ch=np.delete(np.tile(VALS,(F,1)),i,axis=1)
        check(f'{side} {name} missing', True, **({side+'_chans':chans, side+'_ch':ch}))
        if name in C.CAMERA_POSITIVE_INTRINSICS:
            for v in (0.0,-1.0):
                ch=np.tile(VALS,(F,1)); ch[:,i]=v
                check(f'{side} {name}={v}', True, **({side+'_ch':ch}))
# compensated lens+sensor (same projection, different intrinsics)
ch=np.tile(VALS,(F,1)); ch[:,0]=70.0; ch[:,1]=72.0
check('gen lens+sensor compensated x2', True, gen_ch=ch)
# time-varying diff one frame
ch=np.tile(VALS,(F,1)); ch[119,0]=36.0
check('gen lens differs last frame only', True, gen_ch=ch)
# clip order both sides same wrong
ch=np.tile(VALS,(F,1)); ch[:,4]=2000.0
check('both clip_start>clip_end', True, gen_ch=ch, ref_ch=ch.copy())
# extra channels
for side in ('gen','ref'):
    chans=CH+['camera|sensor_height']; ch=np.hstack([np.tile(VALS,(F,1)),np.full((F,1),24.0)])
    check(f'{side} extra camera|sensor_height', True, **({side+'_chans':chans, side+'_ch':ch}))
    chans=CH+['camera|lens ']; ch=np.hstack([np.tile(VALS,(F,1)),np.full((F,1),99.0)])
    check(f'{side} extra camera|lens<space>', True, **({side+'_chans':chans, side+'_ch':ch}))
# duplicate intrinsic channel: wrong first, correct last (dict picks last)
for side in ('gen','ref'):
    chans=['camera|lens']+CH; ch=np.hstack([np.full((F,1),99.0),np.tile(VALS,(F,1))])
    check(f'{side} duplicate camera|lens wrong-first', True, **({side+'_chans':chans, side+'_ch':ch}))
    chans=CH+['camera|lens']; ch=np.hstack([np.tile(VALS,(F,1)),np.full((F,1),99.0)])
    check(f'{side} duplicate camera|lens wrong-last', True, **({side+'_chans':chans, side+'_ch':ch}))
# res shapes
for side in ('gen','ref'):
    for rname,r in [('bool',[True,720]),('missing',None),('string',['1280',720]),('zero',[0,720]),
                    ('negative',[-1280,720]),('nan',[float('nan'),720]),('inf',[float('inf'),720]),
                    ('len1',[1280]),('len3',[1280,720,1]),('dict',{'w':1280,'h':720}),('differs',[640,360])]:
        check(f'{side} res {rname}', True, **({side+'_res':r}))
check('both res fractional 1280.5x720.5', True, gen_res=[1280.5,720.5], ref_res=[1280.5,720.5])
check('both res tiny 1x1', True, gen_res=[1,1], ref_res=[1,1])
check('both res huge 128000x72000', True, gen_res=[128000,72000], ref_res=[128000,72000])
print('TOTAL', sum(results),'/',len(results))
