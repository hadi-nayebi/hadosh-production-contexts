import os, sys
import numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import chunk_stills as CS

def make(n=60):
    keys=['Cam','Cam2','A']; types={'Cam':'CAMERA','Cam2':'CAMERA','A':'FONT'}
    pres=np.ones((n,3),dtype=np.uint8)
    mw=np.zeros((n,3,12),dtype=np.float32); col=np.ones((n,3,4),dtype=np.float32)
    for j,x in enumerate((0.0,5.0,1.0)):
        mw[:,j]=[1,0,0,x, 0,1,0,0, 0,0,1,0]
    head={'frames':[101,100+n],'keys':keys,'types':types,'channels':[],'camera_key':'Cam'}
    return head,{'pres.u8':pres,'mw.f32':mw,'col.f32':col,'ch.f32':None}

def trial(name, mutate=None, head_extra=None, chunk=(101,160)):
    head,dump=make()
    if mutate: mutate(dump['mw.f32'])
    if head_extra: head.update(head_extra)
    try:
        counts,cam=CS.settled_counts(head,dump)
        r=CS.choose_frame(counts,cam,101,chunk[0],chunk[1],chunk_id='U9-C1')
        print(f"{name}: CHOSEN frame={r[0]} n={r[1]} cam_still={r[2]} cam_still_rows={int(cam.sum())}/{len(cam)}")
    except CS.Refuse as e:
        print(f"{name}: REFUSED {e}")
    except Exception as e:
        print(f"{name}: CRASH {type(e).__name__} {e}")

trial('finite still (control)')
trial('NaN all elements all frames', lambda mw: mw.__setitem__((slice(None),0,slice(None)), np.nan))
trial('inf one frame', lambda mw: mw.__setitem__((29,0,3), np.inf))
trial('-inf one element last frame', lambda mw: mw.__setitem__((59,0,11), -np.inf))
trial('NaN single element first frame', lambda mw: mw.__setitem__((0,0,0), np.nan))
trial('NaN outside chosen chunk', lambda mw: mw.__setitem__((59,0,3), np.nan), chunk=(101,130))
trial('exact=Cam2 NaN, key Cam finite', lambda mw: mw.__setitem__((slice(None),1,slice(None)), np.nan),
      head_extra={'camera_key_exact':'Cam2'})
trial('exact=Cam finite, key Cam2 NaN', lambda mw: mw.__setitem__((slice(None),1,slice(None)), np.nan),
      head_extra={'camera_key_exact':'Cam','camera_key':'Cam2'})
def move(mw): mw[:,0,3]=np.arange(60)*0.1
trial('finite moving camera', move)
def huge(mw): mw[:,0,3]=3.0e38
trial('huge finite constant (degenerate, out of scope)', huge)
def tiny(mw): mw[:,0,:]=0; mw[:,0,0]=1e-42
trial('subnormal finite (degenerate, out of scope)', tiny)

proj=os.path.expanduser('~/workspace/projects/section-zero-blender')
head,dump=CS.load_dump(os.path.join(proj,'unit2-build/dump/gen'))
counts,cam=CS.settled_counts(head,dump)
for c in CS.load_chunks(os.path.join(proj,'draft/CHUNKS.json'),2):
    print('REAL', c['chunk'], CS.choose_frame(counts,cam,int(head['frames'][0]),
          c['frame_start'],c['frame_end'],chunk_id=c['chunk']))
