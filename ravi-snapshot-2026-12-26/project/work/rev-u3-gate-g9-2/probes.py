import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..','..','unit3-build'))
import gate_u3_gen as G
cfg=G.config(); hub=np.array(cfg['hub']); results=[]
def run(name, keys, pres_fn, mw_fn, nf=12, want=True, code='G9'):
    mw=np.zeros((nf,len(keys),3,4))
    for j in range(len(keys)): mw[:,j,0,0]=mw[:,j,1,1]=mw[:,j,2,2]=1.0
    mw[:,0,:,:3]*=cfg['size']; mw[:,0,:,3]=hub
    pres=np.zeros((nf,len(keys)),dtype=np.uint8); pres[:,1]=1
    pres_fn(pres); mw_fn(mw)
    meta=dict(eval_mode='depsgraph',not_evaluated=[],late_keys=[],unreadable=[],keys=keys,
      frames=[1,nf],shapes={'pres.u8':[nf,len(keys)]},camera_key_exact='Camera',
      channels=['camera|lens','camera|sensor_width'],libraries=[])
    ch=np.zeros((nf,2)); ch[:,0]=35; ch[:,1]=36
    rows,_=G.check(meta,mw,pres,np.ones((nf,len(keys),4)),ch,cfg,rng=(1,nf))
    got=[r for r in rows if r[0]==code]
    ok=bool(got) and got[0][1]==want
    results.append(ok); print(('ok  ' if ok else 'BAD '),name,'->',got[0][1] if got else 'no row','want',want,'|',(got[0][2][:150] if got else rows))
K=[G.GRID_GEN,'Camera','Shaft | galleon','Shaft | yacht','Rod | B023 EARLIER','Arrowhead | B023 EARLIER']
def shaft(mw,j,off=0.0): mw[:,j,:,3]=hub+[off,0,0.5]
# partial overlap: grid f1-8, shaft f5-12, tail off only last disjoint frame
run('partial overlap shaft off f12 only',K,lambda p:(p.__setitem__((slice(0,8),0),1),p.__setitem__((slice(4,12),2),1)),
    lambda mw:(shaft(mw,2),mw.__setitem__((11,2,0,3),hub[0]+0.02)),want=False)
run('partial overlap shaft on hub',K,lambda p:(p.__setitem__((slice(0,8),0),1),p.__setitem__((slice(4,12),2),1)),
    lambda mw:shaft(mw,2),want=True)
# shaft before grid
run('shaft before grid off',K,lambda p:(p.__setitem__((slice(6,12),0),1),p.__setitem__((slice(0,6),2),1)),
    lambda mw:shaft(mw,2,0.03),want=False)
run('shaft before grid on',K,lambda p:(p.__setitem__((slice(6,12),0),1),p.__setitem__((slice(0,6),2),1)),
    lambda mw:shaft(mw,2),want=True)
# second shaft disjoint bad, first co-drawn good
run('second shaft disjoint bad',K,lambda p:(p.__setitem__((slice(0,6),0),1),p.__setitem__((slice(0,6),2),1),p.__setitem__((slice(6,12),3),1)),
    lambda mw:(shaft(mw,2),shaft(mw,3,-0.04)),want=False)
# Arrowhead (not just Rod) disjoint
run('disjoint arrowhead plane off',K,lambda p:(p.__setitem__((slice(0,6),0),1),p.__setitem__((slice(6,12),5),1)),
    lambda mw:mw.__setitem__((slice(None),5,slice(None),3),hub+[0.2,0,0.05]),want=False)
run('disjoint arrowhead plane on',K,lambda p:(p.__setitem__((slice(0,6),0),1),p.__setitem__((slice(6,12),5),1)),
    lambda mw:mw.__setitem__((slice(None),5,slice(None),3),hub+[0.2,0,0]),want=True)
# rod co+disjoint, z off only disjoint frames
def rodmw(mw):
    mw[:,4,:,3]=hub+[0.2,0,0]; mw[8:,4,2,3]=hub[2]+0.02
run('rod z off disjoint tail frames',K,lambda p:(p.__setitem__((slice(0,8),0),1),p.__setitem__((slice(4,12),4),1)),rodmw,want=False)
# boundary hub_u=0.0001
for off,want in ((0.00009,True),(0.00011,False)):
    run(f'disjoint shaft boundary {off}',K,lambda p:(p.__setitem__((slice(0,6),0),1),p.__setitem__((slice(6,12),2),1)),
        lambda mw,o=off:shaft(mw,2,o),want=want)
# arrowless on/off, arrow never with grid (on hub), no subject
run('arrowless on',K,lambda p:p.__setitem__((slice(None),0),1),lambda mw:None,want=True)
run('arrowless off',K,lambda p:p.__setitem__((slice(None),0),1),lambda mw:mw.__setitem__((slice(None),0,2,3),hub[2]+0.038),want=False)
run('arrow never grid on-hub',K,lambda p:p.__setitem__((slice(None),2),1),lambda mw:shaft(mw,2),want=False)
run('no subject chunk',K,lambda p:None,lambda mw:None,want=True)
# NaN disjoint shaft matrix -> G0 fail closed
run('NaN disjoint shaft',K,lambda p:(p.__setitem__((slice(0,6),0),1),p.__setitem__((slice(6,12),2),1)),
    lambda mw:(shaft(mw,2),mw.__setitem__((8,2,0,3),np.nan)),want=False,code='G0')
print('PROBES',sum(results),'/',len(results)); sys.exit(0 if all(results) else 1)
