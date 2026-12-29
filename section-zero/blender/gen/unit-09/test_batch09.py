"""Run the real Cycles, still-recovery and mux paths on disposable reference frames.

Point BLENDER at Blender 4.3.2 and run with standard Python. No production media.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

ROOT=Path(__file__).resolve().parent

def camera_only(work):
    import bpy
    sys.path.insert(0,str(ROOT/'filmwork/kit'))
    from rail09 import bind_camera
    from clock09 import read
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    cam=bpy.data.objects.new('Test camera',bpy.data.cameras.new('35 mm'))
    s.collection.objects.link(cam)
    s.camera=cam
    bind_camera(cam,read('entrance')['shared_scene'],read('camera')['rail'])
    s.frame_end=3
    s.render.fps=30
    s.render.resolution_x=1280
    s.render.resolution_y=720
    s.render.engine='CYCLES'
    s.world=bpy.data.worlds.new('Exposure')
    for f,x in enumerate((.1,.3,.5),1):
        s.world.color=(x,.1,.1)
        s.world.keyframe_insert(data_path='color',frame=f)
    s['build']=json.dumps({})
    bpy.ops.wm.save_as_mainfile(filepath=str(work/'unit9-final/Picture-09-GEN.blend'))

def exercise(root):
    from assemble09 import movie
    import render_stamp09 as stamp
    work=root/'filmwork'
    for sub in ('unit9-final','unit9-build/spec','audio'):
        (work/sub).mkdir(parents=True)
    for script in ('assemble09.py','batch09.py','run.py','render_stamp09.py','filmwork/render09.py'):
        shutil.copy2(ROOT/script,root/script)
    (work/'unit9-build/dependencies.json').write_text('{}')
    timing=work/'unit9-build/spec/timing.json'
    timing.write_text(json.dumps(dict(frames=3,fps=30,samples=4800)))
    with wave.open(str(work/'audio/Unit-09.wav'),'wb') as wav:
        wav.setparams((2,2,48000,4800,'NONE',''))
        wav.writeframes(bytes(4800*4))
    env=dict(os.environ,THREADS='2',SIZE='100',SAMPLES='1',GLOW='0')
    subprocess.run([env['BLENDER'],'-b','--factory-startup','--disable-autoexec',
                    '--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',str(work)],check=True)
    directory=root/'cache'
    poses=directory/'poses'
    def run(*args,reject=None):
        result=subprocess.run([sys.executable,*args],cwd=root,env=env,
            stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        if reject is not None:
            assert result.returncode and reject in result.stdout,result.stdout
        elif result.returncode:
            log=directory/'blender.log'
            if log.exists():print(log.read_text()[-2000:])
            raise RuntimeError(result.stdout[-2500:])
        return result.stdout
    # Give both caches matching input identities before simulating a stop.
    directory.mkdir()
    from unittest.mock import patch
    with patch.dict(os.environ,env),patch.object(stamp,'sources',return_value=stamp.sources(root)):
        stamp.verify(directory,create=True)
    run('run.py','render',poses,'1:3')
    preview=root/'stills.mp4'
    run('run.py','encode',poses,preview)
    movie(preview,3)
    extra=poses/'00004.png'
    shutil.copy2(poses/'00001.png',extra)
    run('run.py','encode',poses,root/'extra.mp4',reject='extra stills')
    extra.unlink()
    bad=poses/'00002.png'
    original=stamp.digest(bad)
    shutil.copy2(poses/'00001.png',bad)
    assert stamp.digest(bad)!=original
    run('run.py','encode',poses,root/'bad.mp4',reject='Unverified still')
    # Simulate an interrupted interval. Keep the unpaired clip for diagnosis.
    orphan=directory/'00001.mp4'
    orphan.write_bytes(b'unconfirmed')
    command=['batch09.py',directory,'1','3']
    run(*command)
    assert next(directory.glob('incomplete-*/00001.mp4')).read_bytes()==b'unconfirmed'
    rendered=[int(line.split()[1]) for line in (directory/'blender.log').read_text().splitlines()
              if line.startswith('POSE ')]
    assert rendered==[2],rendered
    assert 'Cycles' not in run(*command)
    stamp.interval(orphan,1,3)
    run('assemble09.py',directory,root/'out')
    film=root/'out/Direction-Unit-09-R3.mp4'
    movie(film,3)
    record=json.loads((root/'out/assembly.json').read_text())
    assert record['frames']==3 and record['films']=={film.name:stamp.digest(film)}
    assert record['inputs']==stamp.sources(root)
    assert 'previous_sha256' not in record and 'lead_sound_sha256' not in record
    timing.write_text(timing.read_text()+'\n')
    run(*command,reject='Different scene')
    print('Cycles and AAC verified. Repaired frame 2 only. Rejected extra frames and changed inputs.')

if __name__=='__main__':
    if '--' in sys.argv:
        camera_only(Path(sys.argv[-1]))
    else:
        with tempfile.TemporaryDirectory() as d:
            exercise(Path(d))
