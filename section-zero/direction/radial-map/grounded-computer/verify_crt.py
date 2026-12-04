"""Check final encoded camera path against the original edit and grounded mesh."""
from pathlib import Path
import hashlib,json,subprocess as sp,sys
import cv2 as cv,numpy as np
import entry as e
from timeline import entry_start
D=Path(__file__).resolve().parent
film=D/'Section-Zero-through-screen-entry.mp4'
def ff(*args):return sp.check_output(['ffmpeg','-v','error',*map(str,args)])
def digest(data):return hashlib.sha256(data).hexdigest()
offset=(7182+643)/30+entry_start
cap=cv.VideoCapture(str(film))
assert cap.get(cv.CAP_PROP_FRAME_COUNT)==9137
start=int(offset*30);cap.set(cv.CAP_PROP_POS_FRAMES,start)
shots=[];changes=[];last=None
sel=[0,40,60,76,90,105,115,125,140,151,166,198]
for i in range(9137-start):
 ok,im=cap.read();assert ok
 small=cv.resize(im,(384,216),interpolation=cv.INTER_AREA)
 if i in sel:shots.append(small)
 if last is not None:changes.append(float(cv.absdiff(small,last).mean()))
 last=small
assert max(changes)<25
cv.imwrite(str(D/'encoded-contact.jpg'),np.vstack([np.hstack(shots[i:i+3]) for i in range(0,12,3)]))
foot={}
for name in ['chassis','keyboard body']:
 lo,hi=e.extent(name);assert abs(lo[2])<.000001
 corners=np.array([[x,y,0] for x in [lo[0],hi[0]] for y in [lo[1],hi[1]]])
 screen=e.proj(e.world(corners),e.start_eye,e.start_axes)[:,:2]
 clearance=min(cv.pointPolygonTest(e.corners.astype('f4'),tuple(p),True) for p in screen)
 assert clearance>10
 foot[name]=round(clearance,2)
roll=max(abs(e.camera(t)[1][0][1]) for t in np.linspace(0,1,181))
assert roll<1e-9
report=dict(frames=9137,original_mesh_parts=len(e.names),minimum_table_edge_clearance_in_source_pixels=foot,
            max_roll_basis_error=roll,peak_successive_frame_difference_at_phone_size=max(changes),peak_at=start+1+int(np.argmax(changes)))
if len(sys.argv)>1:
 baseline=Path(sys.argv[1])
 def streamhash(p,sel,limit):
  return ff('-i',p,'-map',sel,*limit,'-c','copy','-f','hash','-hash','sha256','-').decode().strip()
 for name,sel,limit in [('sound','0:a',[]),('prefix','0:v',['-frames:v',str(7825+1080)])]:
  a=streamhash(film,sel,limit);b=streamhash(baseline,sel,limit);assert a==b,(name,a,b)
  report[name+'_packet_hash']=a
(D/'entry-qc.json').write_text(json.dumps(report,indent=2))
print(report)
