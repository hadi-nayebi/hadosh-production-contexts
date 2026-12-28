"""Identify the source of reusable Unit 9 frames and encoded intervals."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def sources(root=ROOT):
    work=root/'filmwork'
    spec=work/'unit9-build/spec'
    paths=[root/'render_stamp09.py',root/'batch09.py',root/'run.py',work/'unit9-final/Picture-09-GEN.blend',
           work/'audio/Unit-09.wav',*work.glob('*.py'),*spec.glob('*.json'),
           *(work/'kit').glob('*09.py')]
    dependencies=json.loads((work/'unit9-build/dependencies.json').read_text())
    for name,pin in dependencies.items():
        if digest(work/name)!=pin:
            raise ValueError('Check linked source '+name)
    return dict(files={p.relative_to(root).as_posix():digest(p) for p in sorted(paths)},
                shared=dependencies)

def verify(folder,create=False):
    path=folder/'render-inputs.json'
    settings={k:int(os.environ.get(k,v)) for k,v in [('GLOW',1),('SIZE',100),('SAMPLES',4)]}
    inputs=sources()
    if not path.exists():
        if not create or any(folder.iterdir()):
            raise ValueError('Unidentified frames. Use a new empty render directory.')
        with path.open('x') as out:
            json.dump(dict(inputs=inputs,settings=settings),out,sort_keys=True,indent=2)
    saved=json.loads(path.read_text())
    if saved['inputs']!=inputs or saved['settings']!=settings:
        raise ValueError('Different scene, speech, animation or render settings. Use a fresh cache.')
    return saved['settings']

def interval(path,first,last,record=False):
    receipt=path.with_suffix('.interval.json')
    current=dict(first=first,last=last,sha256=digest(path),
                 render_inputs_sha256=digest(path.parent/'render-inputs.json'))
    if record:
        with receipt.open('x') as out:
            json.dump(current,out,sort_keys=True)
    if not receipt.exists() or json.loads(receipt.read_text())!=current:
        raise ValueError('Wrong or incomplete interval '+path.name)

def reusable(path,first,last):
    """Trust a complete pair only. Retain an interrupted write for diagnosis."""
    receipt=path.with_suffix('.interval.json')
    if path.exists() and receipt.exists():
        interval(path,first,last)
        return True
    for p in (path,receipt):
        if p.exists():
            saved=Path(tempfile.mkdtemp(prefix='incomplete-',dir=path.parent))
            p.rename(saved/p.name)
    return False

def publish(tmp,path,first,last):
    if tmp.parent!=path.parent or path.exists() or path.with_suffix('.interval.json').exists():
        raise ValueError('Use an unused interval path in the cache')
    # Verify both temporary files before the first rename. If interrupted
    # between renames, reusable() preserves the orphan and rebuilds the pair.
    interval(tmp,first,last,record=True)
    tmp.rename(path)
    tmp.with_suffix('.interval.json').rename(path.with_suffix('.interval.json'))
    interval(path,first,last)

def frame_data(p,f,inputs):
    if p.name!=f'{f:05d}.png':
        raise ValueError('Frame number does not match path')
    with p.open('rb') as stream:
        header=stream.read(24)
        if len(header)!=24 or header[:8]!=b'\x89PNG\r\n\x1a\n' or header[12:16]!=b'IHDR':
            raise ValueError('Bad PNG header')
        stream.seek(-12,2)
        if stream.read()!=b'\0\0\0\0IEND\xaeB\x60\x82':
            raise ValueError('Incomplete PNG')
    return dict(frame=f,render_inputs_sha256=inputs,sha256=digest(p))

def record_frame(p,f,inputs):
    row=frame_data(p,f,inputs)
    target=p.with_suffix('.pose.json')
    part=target.with_suffix('.part')
    part.write_text(json.dumps(row,sort_keys=True))
    part.replace(target)

def intact(p,f,inputs):
    try:
        return json.loads(p.with_suffix('.pose.json').read_text())==frame_data(p,f,inputs)
    except (FileNotFoundError, ValueError):
        return False
