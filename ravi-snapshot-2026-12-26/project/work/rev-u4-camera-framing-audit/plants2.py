import importlib.util, numpy as np, os
spec=importlib.util.spec_from_file_location("audit", os.path.expanduser("~/workspace/projects/section-zero-blender/work/u4-camera-framing-audit/audit.py"))
A=importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
# identity camera at origin looking -Z, lens/sensor giving fpx=1280
cam=np.eye(4)[None]; lens=np.array([36.]); sensor=np.array([36.])
def plant(centre,half=0.1):
    m=np.eye(3,4); m[:,3]=centre
    cls,mg=A.judge_bbox(([-half]*3,[half]*3),m[None],np.array([0]),cam,lens,sensor)
    return cls[0], round(float(mg[0]),1) if np.isfinite(mg[0]) else None
print("centred",plant([0,0,-5]))            # clear
print("tight x edge",plant([2.3,0,-5]))    # xmax ~127... margin small >=0 tight
print("just out",plant([2.6,0,-5]))         # out
print("partial plane",plant([0,0,0],0.5))   # corners both sides -> partial
print("behind",plant([0,0,5]))              # behind
print("huge centred crossing all edges",plant([0,0,-5],10)) # out (margin<0)
