"""Disposable Unit 9 integration study using only the public repository.

Inputs differ from the viewer package. The test uses the earlier Unit 5
yacht, its six arrow profiles, the shared grid with test depth rulers,
temporary word positions and silent PCM. Keep every product inside the
temporary directory. No output of this test is a delivery input.
"""
import json
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave
import zipfile

HERE=Path(__file__).resolve().parent
GEN=HERE.parent
ROOT=GEN.parent
ORIGINAL=ROOT/'unit-05/Direction-05.blend'
HISTORICAL = 'cd70ebd663e3c771d1b02ddbcd3e04c66c93de97f5f10f7230ea3bfc0cef8a48'
PROFILES = {
    'Boat shaft': 'Shaft | canoe', 'Boat head': 'Head | canoe',
    'Boat pin': 'Pin | canoe', 'Shared shaft': 'Mean • shaft',
    'Shared head': 'Mean • head', 'Origin': 'Distant | hearth',
}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()



def native(dest):
    import bpy
    if bpy.app.version != (4, 3, 2) or not bpy.app.background or bpy.data.filepath:
        raise ValueError('Use a clean Blender 4.3.2 background process')
    work = dest / 'filmwork'
    kit = work / 'kit'
    sys.path[:0] = [str(kit), str(work)]
    import yacht09
    if yacht09.SRC.resolve() != work / 'sources/Yacht05.blend':
        raise ValueError('Wrong survey package')
    # Set the source for this disposable extraction only. No production
    # files, pins or source modules are rewritten.
    if digest(ORIGINAL)!=HISTORICAL:
        raise ValueError('Unverified historical boat')
    yacht09.MASTER=HISTORICAL
    yacht09.extract(ORIGINAL)
    meshes = set()
    for label, name in PROFILES.items():
        obj = bpy.context.scene.objects[name]
        data = obj.data.copy()
        if obj.type != 'MESH' or not data.vertices or not data.materials:
            raise ValueError(name)
        data.name = 'Concept | ' + label
        data['ci_source_sha256'] = HISTORICAL
        data['ci_source_object'] = name
        meshes.add(data)
    bpy.data.libraries.write(str(work / 'sources/Concepts.blend'), meshes,
                             compress=True, fake_user=True)
    import grid_asset as ga
    ga.build_library()

    print('Historical yacht and shared profiles extracted for testing',flush=True)

def setup(dest,shared,bin):
    from test_clock09 import test_words,performance
    old={p:sha for sha,p in (row.split(maxsplit=1) for row in
        (ROOT/'SHA256SUMS').read_text().splitlines() if row.strip())}
    for p in (ORIGINAL,*(ORIGINAL.parent/'actions'/f'Arcs-{i:02d}.blend' for i in (1,2))):
        if digest(p)!=old[p.relative_to(ROOT).as_posix()]:
            raise ValueError('Original asset changed '+p.name)
    work=dest/'filmwork'
    kit=work/'kit'
    spec=work/'unit9-build/spec'
    for sub in ('sources','unit9-final','audio','kit/assets','unit9-build/spec'):
        (work/sub).mkdir(parents=True)
    (dest/'checks').mkdir()
    def copy(src,target):
        if src.is_symlink() or not src.is_file() or target.exists():
            raise ValueError(src)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,target)
    for name in ('run.py','continuity.py','render_stamp09.py','batch09.py','edit_test.py'):
        copy(HERE/name,dest/name)
    for src in (GEN/'kit').glob('*.py'):
        copy(src,kit/src.name)
    copy(ROOT/'unit-01-gen/kit/film_frame.py',kit/'film_frame.py')
    for folder in ('','kit'):
        for src in (HERE/'filmwork'/folder).glob('*.py'):
            copy(src,work/folder/src.name)
    for name in ('map','entrance','examples','camera','staging'):
        copy(HERE/'filmwork/unit9-build/spec'/(name+'.json'),spec/(name+'.json'))
    for font in ('Lora_700Bold.ttf','Fraunces_700Bold.ttf','Oswald_700Bold.ttf'):
        copy(ROOT/'opening/fonts'/font,kit/'fonts'/font)
    copy(shared/'hubgrid.py',work/'hubgrid.py')
    copy(shared/'r3/stage_dash.py',work/'origin-grid/stability/dashes/gn_screen_dash.py')
    data,_=performance(test_words(),160,.4,.15)
    data['timing']['study_only']=True
    for key,values in data.items():
        (spec/(key+'.json')).write_text(json.dumps(values))
    with wave.open(str(work/'audio/Unit-09.wav'),'wb') as track:
        track.setparams((2,3,48000,0,'NONE',''))
        track.writeframes(bytes(6*data['timing']['samples']))
    subprocess.run([bin,'-b','--factory-startup','--disable-autoexec','--python-exit-code','1',
                    '-P',str(Path(__file__).resolve()),'--',str(dest)],cwd=dest,check=True)
    from preflight09 import pinned_inputs
    original=pinned_inputs(HERE/'filmwork')
    available={k:digest(work/k) for k in original if (work/k).is_file()}
    assert all(available[k]==original[k] for k in ('kit/fonts/Lora_700Bold.ttf','hubgrid.py'))
    print('Study only. Changed library inputs:',[k for k,h in available.items() if h!=original[k]],
          'Unused:',sorted(set(original)-set(available)),flush=True)
    # Bind the disposable render cache to the actual test inputs.
    (work/'unit9-build/dependencies.json').write_text(json.dumps(available))
    try:
        pinned_inputs(work)
    except ValueError as error:
        assert 'approved Unit 9 asset manifest' in str(error)
    else:
        raise AssertionError('Study libraries accepted as production assets')
    return data

def relocate_study(dest,origin):
    """Exercise the disposable archive with the original root out of reach."""
    assert origin==dest/'working copy'
    assert json.loads((origin/'filmwork/unit9-build/spec/timing.json').read_text())['study_only']
    with tempfile.TemporaryDirectory() as root:
        root=Path(root)
        archive=root/'study.zip'
        extracted=root/'moved copy'
        files={p.relative_to(origin).as_posix():digest(p) for p in origin.rglob('*')
               if p.is_file() and '__pycache__' not in p.parts and not p.name.endswith('.blend1')}
        with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
            for name in sorted(files):
                z.write(origin/name,name)
        with zipfile.ZipFile(archive,'r') as z:
            assert sorted(z.namelist())==sorted(files)
            z.extractall(extracted)
        for name,sha in files.items():
            assert digest(extracted/name)==sha
        # This is the test's own temporary directory. Never rename a production source.
        offline=dest/'offline'
        origin.rename(offline)
        try:
            env=dict(os.environ,THREADS='3',SIZE='100',SAMPLES='4',GLOW='1')
            def check(*args,negative=False):
                proc=subprocess.run([sys.executable,'run.py',*map(str,args)],cwd=extracted,
                                    env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
                if negative:
                    assert proc.returncode!=0 and 'Packed mix differs from staged WAV' in proc.stdout,proc.stdout[-700:]
                elif proc.returncode:
                    raise ValueError(proc.stdout[-1300:])
            check('audit')
            check('handoff')
            check('edit-test',root/'temporary title change')
            check('render',root/'rendered',1)
            assert (root/'rendered/00001.png').stat().st_size>1000
            mix=extracted/'filmwork/audio/Unit-09.wav'
            with mix.open('r+b') as f:
                f.seek(-1,2)
                value=f.read(1)[0]
                f.seek(-1,2)
                f.write(bytes([value^1]))
            check('audit',negative=True)
            shutil.copyfile(offline/'filmwork/audio/Unit-09.wav',mix)
            assert not origin.exists()
            for name,sha in files.items():
                assert digest(extracted/name)==sha,name
            print('PORTABLE09 verified',len(files),'files',archive.stat().st_size,
                  'bytes, isolated edit, handoff, first frame and mismatched packed mix rejection',flush=True)
        finally:
            offline.rename(origin)

def survey(dest,shared):
    from PIL import Image
    import numpy as np
    from test_clock09 import clock09
    binary=str(Path(os.environ['BLENDER']).resolve())
    data=setup(dest,shared,binary)
    def run(*args):
        subprocess.run([sys.executable,'run.py',*map(str,args)],cwd=dest,check=True,
                       env=dict(os.environ,THREADS='3',SIZE='100',SAMPLES='2',GLOW='1'))
    run('build')
    run('audit')
    try:
        run('export')
    finally:
        report=dest/'checks/lettering.json'
        if report.is_file():
            events=json.loads(report.read_text())['exceptions']
            seen={}
            for item in events:
                for pair in item['overlap']:
                    seen.setdefault(tuple(pair),[]).append(item['frame'])
                for box in item['outside']:
                    seen.setdefault((box[0],'edge'),[]).append(item['frame'])
            for names,frames in list(seen.items())[:24]:
                print('Collision',names,min(frames),max(frames),len(frames),flush=True)
    relocate_study(dest.parent, dest)
    clock09.S=dest/'filmwork/unit9-build/spec'
    at=clock09.curve(clock09.points())
    # Opening, transfer, language field, training, both calculator legs,
    # the paper, French and the oblique approach back to English.
    frames=[round(at(f)) for f in (1,211,302,905,1106,1432,1651,1910,1934,1969,
                                    2007,2039,2054,2130,2189,2420,2650,2700)]
    run('render',dest/'renders',*frames)
    for f in frames:
        with Image.open(dest/'renders'/f'{f:05d}.png') as im:
            assert im.size==(1280,720)
            im.load()
            for view in (im,im.resize((412,232),Image.Resampling.LANCZOS)):
                a=np.asarray(view.convert('L'))
                assert a.std()>1.5 and a.max()>75,(f,view.size,'blank or dark')
    print('Study frames checked at 1280 and 412 pixels wide',len(frames),flush=True)
    if os.environ.get('RUN_MOTION_09')=='1':
        from test_motion09 import exercise
        exercise(dest,at,data['timing']['frames'])

if __name__=='__main__':
    if '--' in sys.argv:
        native(Path(sys.argv[-1]).resolve())
    else:
        with tempfile.TemporaryDirectory() as tmp:
            survey(Path(tmp)/'working copy',Path(sys.argv[1]).resolve())
