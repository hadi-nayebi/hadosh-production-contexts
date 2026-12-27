"""Check the keepsake against the actual pre-shutter picture, prior to H.264.
Use with the same CACHE as the movie. The card holds at one fifth of the frame.
"""
import sys,bpy,os,subprocess,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import fast,focus
s=bpy.context.scene
u=s['unit']
cue,frame,hold,back={3:('B033',2972,3012,'cam1385.png'),4:('B040',700,724,'cam0097.png')}[u]
mat=bpy.data.materials[cue+' | Photograph']
image=mat.node_tree.nodes['Exposure'].image
assert mat['capture_frame']==frame and tuple(image.size)==(1280,720)
data=image.packed_file.data
assert mat['capture_sha256']==hashlib.sha256(data).hexdigest()
p=Path(os.environ.get('CACHE','/tmp/opening'))/f'u{u}'/back
actors=[o for o in s.objects if o.get('lesson')==u and not o.get('background')]
s.frame_set(frame)
r=fast.Renderer(s,actors,focus.plate(p) if u==4 else p)
def decode(filter):
    return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i','pipe:0','-vf',filter,
                                    '-pix_fmt','rgb24','-f','rawvideo','-'],input=data)
assert r.render()==decode('null'), 'Map changed. Re-run exposure.py to update the photo.'
reference=decode('scale=256:144:flags=area')
for f in (frame+22,hold,frame+83):
    s.frame_set(f)
    full=r.render()
    tile=b''.join(full[(y*1280+32)*3:(y*1280+288)*3] for y in range(30,174))
    assert tile==reference, (cue,f,'Photo changed position, dimensions or content')
r.close()
print('Full frame and all 36,864 thumbnail pixels match',cue,frame)
