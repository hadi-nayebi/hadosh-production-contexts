"""Tie each native Unit 7 render to the scene, purpose labels, cue clock and mix."""
from pathlib import Path
import hashlib
import json
import os
import tempfile


def sha(file):
    if file.is_symlink() or not file.is_file():
        raise ValueError('Missing or linked input '+file.name)
    with file.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def edit(root):
    # If the lettering or pickup has changed, the saved scene must be rebuilt.
    return {name:sha(root/name) for name in (
        'build07.py','concepts07.py','clock07.py','orbit07.py',
        'unit7-build/spec/orbit.json','unit7-build/spec/revision.json',
        '../audio-work/cues07.json','../audio-work/Unit-07.wav')}


def inputs(root,scene):
    pins=json.loads((root/'unit7-build/spec/pins.json').read_text())
    libraries={k:v for k,v in pins['filmwork'].items() if k.endswith('.blend')}
    libraries['sources/fleet06.blend']=pins['rig']['sources/fleet06.blend']
    for k,h in libraries.items():
        if sha(root/k)!=h:
            raise ValueError('Check linked library '+k)
    return dict(scene=sha(scene),edit=edit(root),libraries=libraries,
                renderer=sha(root/'render07.py'),size=int(os.getenv('SIZE',100)),
                samples=int(os.getenv('SAMPLES',3)))


def start(folder,data,create):
    stamp=folder/'render-inputs.json'
    if not stamp.exists():
        if not create or any(folder.iterdir()):
            raise ValueError('These frames have no source record. Use an empty render directory.')
        with stamp.open('x') as f:
            json.dump(data,f,sort_keys=True,indent=2)
    if stamp.is_symlink() or json.loads(stamp.read_bytes())!=data:
        raise ValueError('Different source scene, cue, label, library or quality. Use a fresh folder.')
    return sha(stamp)


def record(path,frame,stamp):
    entry=dict(frame=frame,source=stamp,png=sha(path))
    with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,delete=False) as f:
        json.dump(entry,f)
    os.replace(f.name,path.with_suffix('.frame.json'))


def intact(path,frame,stamp):
    receipt=path.with_suffix('.frame.json')
    if path.is_symlink() or receipt.is_symlink() or not path.is_file() or not receipt.is_file():
        return False
    try:
        return json.loads(receipt.read_bytes())==dict(frame=frame,source=stamp,png=sha(path))
    except (ValueError,OSError):
        return False
