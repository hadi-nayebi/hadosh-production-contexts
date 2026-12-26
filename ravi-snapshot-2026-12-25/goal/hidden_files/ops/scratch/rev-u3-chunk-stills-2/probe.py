import json, os, sys
import numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/draft'))
import chunk_stills as CS

def make(n=20, label_move=False, label_alpha=1.0, cam='const', head_extra=None, types_extra=None):
    keys=['Cam','A']; types={'Cam':'CAMERA','A':'FONT'}
    if types_extra: types.update(types_extra)
    pres=np.ones((n,2),dtype=np.uint8)
    mw=np.zeros((n,2,12),dtype=np.float32); col=np.ones((n,2,4),dtype=np.float32)
    for f in range(n):
        for j,x in ((0,0.0),(1,1.0)):
            xx=x+(f*0.1 if (j==1 and label_move) else 0)
            mw[f,j]=[1,0,0,xx, 0,1,0,0, 0,0,1,0]
        col[f,1,3]=label_alpha
    if cam=='nan': mw[:,0,:]=np.nan
    if cam=='inf': mw[:,0,3]=np.inf
    if cam=='zero': mw[:,0,:]=0
    if cam=='move': mw[:,0,3]=np.arange(n)*0.1
    head={'frames':[1,n],'keys':keys,'types':types,'channels':[],'camera_key':'Cam'}
    if head_extra:
        for k,v in head_extra.items():
            if v is None: head.pop(k,None)
            else: head[k]=v
    dump={'pres.u8':pres,'mw.f32':mw,'col.f32':col,'ch.f32':None}
    return head,dump

def trial(name, head, dump, chunk=(1,20)):
    try:
        counts,cam=CS.settled_counts(head,dump)
        r=CS.choose_frame(counts,cam,1,chunk[0],chunk[1],chunk_id='U9-C1')
        print(f"{name}: CHOSEN frame={r[0]} n={r[1]} cam_still={r[2]} counts_max={int(counts.max())} cam_all_still={bool(cam.all())}")
    except CS.Refuse as e:
        print(f"{name}: REFUSED {e}")
    except Exception as e:
        print(f"{name}: CRASH {type(e).__name__} {e}")

trial('baseline settled', *make())
trial('all-moving labels', *make(label_move=True))
trial('all-fading labels', *make(label_alpha=0.0))
trial('no camera keys', *make(head_extra={'camera_key':None}))
trial('exact missing, key valid', *make(head_extra={'camera_key_exact':'Nope'}))
trial('exact FONT, key valid', *make(head_extra={'camera_key_exact':'A'}))
trial('exact empty, key valid', *make(head_extra={'camera_key_exact':''}))
trial('camera_key is list', *make(head_extra={'camera_key':['Cam']}))
trial('types lacks Cam', *make(types_extra={'Cam':None}))
trial('camera matrix NaN', *make(cam='nan'))
trial('camera matrix inf x', *make(cam='inf'))
trial('camera matrix all zero', *make(cam='zero'))
trial('camera moving (control)', *make(cam='move'))

# Real Unit 2 picks
proj=os.path.expanduser('~/workspace/projects/section-zero-blender')
head,dump=CS.load_dump(os.path.join(proj,'unit2-build/dump/gen'))
counts,cam=CS.settled_counts(head,dump)
chunks=CS.load_chunks(os.path.join(proj,'draft/CHUNKS.json'),2)
for c in chunks:
    print(c['chunk'], CS.choose_frame(counts,cam,int(head['frames'][0]),c['frame_start'],c['frame_end'],chunk_id=c['chunk']))
