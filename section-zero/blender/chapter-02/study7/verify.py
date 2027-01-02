"""Compare coded frames with the actual Blender packet sequence. Run from the extracted R6 kit."""
import numpy as np,subprocess as sp,json,hashlib,sys
from pathlib import Path as P
sys.path.insert(0,str(P(__file__).resolve().parent.parent))
import map6 as A
target=P('out7/Direction-Chapter-02-Brick-Study.mp4')
root=P('study7')
j=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
meta=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_packets','-show_data_hash','sha256',str(target)]))
assert len(meta['streams'])==1
s=meta['streams'][0]
assert [s[k] for k in ('width','height','nb_frames','avg_frame_rate','codec_name')]==[1280,720,'1380','30/1','h264']
assert abs(float(s['duration'])-46)<1e-6
assert sorted(int(p['pts'])for p in meta['packets'])==list(range(0,1380*512,512))
def framehash(p):
 o=sp.check_output(['ffmpeg','-threads','1','-v','error','-xerror','-i',str(p),'-map','0:v:0','-fps_mode','passthrough','-f','framehash','-hash','sha256','-']).decode()
 return [q.split(',')[-1].strip()for q in o.splitlines()if not q.startswith('#')]
frames=framehash(target)
parts=[x for p in sorted((root/'parts').glob('*.mp4'))for x in framehash(p)]
assert len(frames)==1380 and frames==parts
m=A.D.HOMES.index('mansion')
idx=[A.D.HOMES.index(n)for n in ['villa','high-rise','townhouse']]
assert np.allclose(A.local.mean(axis=0),0)
test={}
for key,x in [('input',A.X),('space',A.local)]:
 t=x[idx].mean(0);u=x[m];v=x[[*idx,m]].mean(0)
 angle=lambda a,b:float(np.degrees(np.arccos(a@b/np.linalg.norm(a)/np.linalg.norm(b))))
 order=sorted((float(np.linalg.norm(x[i]-t)),A.D.HOMES[i])for i in range(12) if i not in idx)
 byangle=sorted((angle(t,x[i]),A.D.HOMES[i])for i in range(12) if i not in idx)
 assert order[0][1]==byangle[0][1]=='mansion' and np.linalg.norm(u)>np.linalg.norm(t)
 assert angle(t,v)<5
 test[key]=dict(closest=order[:2],closest_in_direction=byangle[:2],change_degrees=angle(t,v))
assert np.allclose(A.pos[[*idx,m]].mean(0),A.dest['brick'])
study=j(root/'evidence.json')
assert 9.9<study['angle_deg']<10.1 and 3.6<study['change_deg']<3.8
tips=[r for r in study['tips']if 225<r['time']<235.7]
d=[np.linalg.norm(np.array(r['M'])-r['3']) for r in tips]
assert min(d)>65
out=dict(seconds=46,frames=len(frames),camera='Inherited R6',audio='silent study',study=sha(root/'Study.blend'),base=sha(P('final6/Chapter-2.blend')),film=sha(target),width=1280,height=720,fps=30,matching_decoded_parts=frames==parts,first_last=[5881,7260],min_sample_mansion_separation_px=float(min(d)),example=test,limits='The viewer has not seen the fourth wall. All twelve wall measurements were already used in arranging the original example. This is a reading exercise, not validation on new data.')
(root/'verified.json').write_text(json.dumps(out,indent=2))
print(out)
