"""Encode the isolated tree study. Blender 4.3.2 and ffmpeg.
    blender -b Outward.blend --python-exit-code 1 -P proof_movie.py -- /tmp/images /tmp/out.mp4
"""
from pathlib import Path
import os,sys,subprocess,time,shutil
import bpy
import numpy as np

def make(frames,dest):
    if dest.exists() or frames.exists():raise FileExistsError('Use a fresh directory')
    frames.mkdir()
    scene=bpy.context.scene
    r=scene.render
    assert scene.frame_start==1 and scene.frame_end==480 and r.fps==30
    assert not scene.sequence_editor and not len(bpy.data.sounds)
    encoder=os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not encoder:raise RuntimeError('Missing FFmpeg')
    scene.cycles.samples=2
    r.resolution_x=640;r.resolution_y=360;r.resolution_percentage=100
    r.use_persistent_data=True;r.image_settings.file_format='PNG'
    r.image_settings.compression=9
    t0=time.monotonic()
    def batch(indices):
        for i in indices:
            scene.frame_set(i)
            path=frames/f'{i:04d}.png'
            r.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            if path.stat().st_size<1800:raise RuntimeError('Empty frame %d'%i)
            if i in (1,45,129,211,387,479):
                image=bpy.data.images.load(str(path))
                p=np.array(image.pixels[:]).reshape((360,640,4))[:,:,:3]
                peak=p.max(axis=2)
                lit=float(np.mean(peak>.16))
                print('Frame',i,'lit fraction',lit,'peak',float(peak.max()),flush=True)
                assert 0.0001<lit<.95 and peak.max()>.18
                bpy.data.images.remove(image)
    # Two full-length passes protect the entire turn if compute is limited.
    batch(range(1,481,2))
    fps=15
    if time.monotonic()-t0 < float(os.environ.get('DOUBLE_PASS_IF','225')):
        batch(range(2,481,2));fps=30
    manifest=frames/'concat.txt'
    with manifest.open('w') as w:
        for i in range(1,481,30//fps):
            w.write("file '%04d.png'\nduration %.9f\n"%(i,1/fps))
    # Use a continuous frame counter for timing, independent of PNG demuxer rate.
    subprocess.run([encoder,'-loglevel','error','-xerror','-nostdin','-n',
                    '-f','concat','-safe','1','-i',str(manifest),'-vf',f'settb=1/{fps},setpts=N',
                    '-r',str(fps),'-an','-c:v','libx264','-preset','veryfast','-crf','14',
                    '-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],check=True)
    out=subprocess.check_output([encoder,'-v','error','-xerror','-i',str(dest),
                                 '-vf','scale=16:9','-pix_fmt','gray','-f','rawvideo','-'])
    assert len(out)==16*9*fps*16,(len(out),fps)
    assert len(set(out[i:i+144] for i in range(0,len(out),144)))>=fps*8
    print('Decoded',fps*16,'frames at',fps,'fps, 16 seconds, silent.')
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    make(*[Path(s).resolve() for s in args])
