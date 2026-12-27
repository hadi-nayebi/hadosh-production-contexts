import numpy as np, a08_u5_fleet_world as a
F=1280*35/36; n=120
def screen(cp,cq,x,y,z):
    R=a.quat_to_mat(cq); L,U,B=R[:,0],R[:,1],R[:,2]
    return cp+(L*((x-640)/F)+U*((360-y)/F)-B)*z
q0=np.array([0.9,0.3,0.2,0.25]); q0/=np.linalg.norm(q0)
cp=np.tile([3.4665,1.7535,2.1889],(n,1)); cq=np.tile(q0,(n,1))
xs=np.linspace(200,1100,n); vis=np.ones(n,bool)
P=np.array([screen(cp[i],cq[i],xs[i],186,1.4) for i in range(n)])
out,rep=a.plan_boat({r:P for r in a.ROLES},{r:vis for r in a.ROLES},cp,cq)
assert rep['line_residual']<1e-9 and rep['cam_rel_variation']>0.1; print('static camera, moving boat: PASS', round(rep['travel'],3))
# moving camera, screen-pinned boat -> must fail
cp2=cp+np.outer(np.linspace(0,.5,n),[1,.3,0])
P2=np.array([screen(cp2[i],cq[i],xs[i]+80*np.sin(i/9),186,1.4) for i in range(n)])
try: a.plan_boat({'line':P2},{'line':vis},cp2,cq); print('FAIL not caught')
except AssertionError as e: print('moving cam, pinned+wobble: caught ->',e)
# moving camera, fixed pixel -> straight world line but constant relative to camera -> must fail
P3=np.array([screen(cp2[i],cq[i],640,360,1.4) for i in range(n)])
try: a.plan_boat({'line':P3},{'line':vis},cp2,cq); print('FAIL not caught')
except AssertionError as e: print('moving cam, fixed pixel: caught ->',e)
# layers not co-located -> fail
try: a.plan_boat({'line':P,'rim':P+1e-3},{'line':vis,'rim':vis},cp,cq); print('FAIL not caught')
except AssertionError as e: print('layers apart: caught ->',e)
