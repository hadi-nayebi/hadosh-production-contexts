"""Render around one local label edit, undo it, and compare the actual pixels."""
import bpy,sys,hashlib,json,os
from pathlib import Path
s=bpy.context.scene;out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
s.render.use_sequencer=False;s.render.use_persistent_data=True
s.cycles.samples=3;s.cycles.use_denoising=False
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=12
s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('THREADS','5'))
def expose(f,k):
 s.frame_set(f)
 p=out/f'{k}-{f}.png';s.render.filepath=str(p);bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(str(p));h=hashlib.sha256();import array
 bits=array.array('f',[0.]*(1280*720*4));im.pixels.foreach_get(bits);h.update(bits.tobytes());bpy.data.images.remove(im)
 return h.hexdigest()
o=[s.objects[name+' | Ride • derived noun'] for name in ['Text','Shade']]
old=[i.data.body for i in o]
assert set(old)=={'newness'}
frames=[2086,2296,2395]
before=[expose(f,'before')for f in frames]
for i in o:i.data.body='softness'
after=[expose(f,'changed')for f in frames]
for i,word in zip(o,old):i.data.body=word
restore=expose(frames[1],'restored')
assert before[0]==after[0] and before[1]!=after[1] and before[2]==after[2] and restore==before[1]
print('Local edit passed')
(out/'edit.json').write_text(json.dumps(dict(frames=frames,before=before,after=after,restore=restore),indent=1)+'\n')
