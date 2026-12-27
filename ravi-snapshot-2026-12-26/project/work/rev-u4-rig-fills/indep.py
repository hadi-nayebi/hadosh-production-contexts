import json,numpy as np
v=json.load(open('unit4-build/dump/v3.json')); K=len(v['keys']); N=v['n_frames']
mw=np.memmap('unit4-build/dump/v3.mw.f32',dtype='<f4',mode='r').reshape(N,K,12)
c=np.asarray(mw[:,v['keys'].index(v['camera_key_exact'])],float)
mov=np.abs(np.diff(c,axis=0)).max(1)>1e-7
fr=np.where(mov)[0]+1
print('moving frame-pairs start',fr.min(),'runs break at', [int(fr[i]) for i in range(1,len(fr)) if fr[i]!=fr[i-1]+1], 'last',fr.max())
R=c.reshape(N,3,4)[:,:,:3]; fwd=-R[:,:,2]
print('max |fwd.z|',np.abs(fwd[:,2]).max(),'min',np.abs(fwd[:,2]).min(),' max |xaxis.z| (roll)',np.abs(R[:,2,0]).max())
f=json.load(open('unit4-build/spec-camera-fill.json'))['rig']
print('knots',len(f['camera_rail']),len(f['aim_rail']),'res',f['rail_resolution'],'dolly keys',len(f['dolly_keys']),'remap keys',len(f['aim_remap_keys']),'constraint',f['constraint'],f['track'],f['up'])
