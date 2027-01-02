"""Build the small private Drive copy. Run from the full saved scene with a new output directory."""
import bpy,sys,shutil,hashlib,subprocess,zipfile,json
from pathlib import Path
project=Path(__file__).resolve().parents[1]
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=False)
s=bpy.context.scene
assert len(bpy.data.scenes)==1 and len(s.sequence_editor.sequences)==1
assert Path(bpy.data.filepath).resolve()==project/'Chapter-2.blend'
paths={'FONTS.md':'FONTS.md','open_camera.py':'open_camera.py','art/Studio.blend':'art/Studio.blend','art/grid.blend':'art/grid.blend','sound/Continuous.flac':'sound/media/Continuous.flac'}
for name,rel in paths.items():
    p=out/name
    p.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(project/rel,p)
def pcm(p):
    return subprocess.check_output(['ffmpeg','-v','error','-i',p,'-c:a','pcm_s16le','-f','hash','-hash','sha256','-']).decode().strip().split('=')[-1]
assert pcm(out/'sound/Continuous.flac')==pcm(project/'sound/Chapter2.wav')==s['audio_pcm_sha256']
seq=s.sequence_editor.sequences
prev=seq[0];snd=prev.sound;title=prev.name
seq.remove(prev)
assert snd.users==0
bpy.data.sounds.remove(snd)
obj=seq.new_sound(title,str(out/'sound/Continuous.flac'),1,1)
obj.sound.filepath='//sound/Continuous.flac'
obj.show_waveform=True
obj.volume=1.
assert obj.frame_final_end==11609
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Chapter-2.blend'),relative_remap=False,compress=True)
