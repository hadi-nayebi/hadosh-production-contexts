"""Identify the source of reusable Unit 9 frames and encoded intervals."""
import hashlib
import json
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parent

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def sources(root=ROOT):
    work=root/'filmwork'
    spec=work/'unit9-build/spec'
    paths=[root/'batch09.py',root/'run.py',work/'unit9-final/Picture-09-GEN.blend',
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
