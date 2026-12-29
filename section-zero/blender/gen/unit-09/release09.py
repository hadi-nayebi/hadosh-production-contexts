"""Make a clean private work tree and seal a portable copy after film checks.

Use only on a verified duplicate. Never copy an entire working directory into
an archive. Inputs and temporary results stay separate from review files.
"""
import sys
sys.dont_write_bytecode=True
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import tempfile
import zipfile

from assemble09 import movie
from preflight09 import assets, check, pinned_inputs, read
from render_stamp09 import digest, sources

ROOT=Path(__file__).resolve().parent
SPEC='filmwork/unit9-build/spec/'
AUDIO='filmwork/audio/'
SCENE='filmwork/unit9-final/Picture-09-GEN.blend'
CODES=set("""README.md
assemble09.py
batch09.py
continuity.py
cumulative_audio.py
edit_test.py
filmwork/audio/bridge09.py
filmwork/audio/ingest09.py
filmwork/audio/pickup09.py
filmwork/audio/listen09.py
filmwork/audio/mix09.py
filmwork/audio/remix.py
filmwork/audio/split_session09.py
filmwork/build09.py
filmwork/check09.py
filmwork/kit/arrival09.py
filmwork/kit/atlas09.py
filmwork/kit/calculator09.py
filmwork/kit/clock09.py
filmwork/kit/lectern09.py
filmwork/kit/passage09.py
filmwork/kit/rail09.py
filmwork/kit/space09.py
filmwork/kit/training09.py
filmwork/kit/traveller09.py
filmwork/kit/yacht09.py
filmwork/render09.py
filmwork/unit9-build/dependencies.json
filmwork/unit9-build/spec/camera.json
filmwork/unit9-build/spec/entrance.json
filmwork/unit9-build/spec/examples.json
filmwork/unit9-build/spec/map.json
filmwork/unit9-build/spec/staging.json
preflight09.py
prepare_through08.py
release09.py
render_stamp09.py
review09.py
run.py
test_join.py
verify.py""".split())
MIX={AUDIO+n for n in ('music09.flac','Unit-09.wav','mix09.json')}
GEOMETRY={'exit.json','checks/lettering.json','checks/geometry.json','checks/visual-story.json'}
EVIDENCE={'checks/'+x+'.json' for x in ('assembly','pictures','audio','review')}
FILMS={'unit':'Direction-Unit-09-R3.mp4','bridge':'Direction-08-into-09-R3.mp4',
       'master':'Direction-Units-01-09-R3.mp4','phone':'Direction-Units-01-09-R3-Review.mp4'}
SCHEMA='direction.unit09.private.r3'
if not __debug__:raise RuntimeError('Use Python without -O')


def local(root,key):
    p=root/key
    check(p.resolve()==p.absolute() and p.is_relative_to(root) and p.is_file(),
          'Missing or linked file '+key)
    return p


def clone(origin,folder,keys):
    for key in sorted(keys):
        p=local(origin,key)
        q=folder/key
        check(q.resolve().is_relative_to(folder.resolve()),'Outside working folder')
        q.parent.mkdir(parents=True,exist_ok=True)
        with p.open('rb') as f,q.open('xb') as g:
            shutil.copyfileobj(f,g)
        check(digest(p)==digest(q),'Copy failed '+key)


def take_files(timing):
    check(timing.get('performance')=='measured' and not timing.get('study_only'),
          'Replace the guide or disposable study with the verified performance')
    names={'Unit-09.srt',AUDIO+'Dialogue.wav',AUDIO+'timing.json'}
    names.update(SPEC+k+'.json' for k in ('render','timing','approved'))
    ids=[]
    for cue in timing['cues']:
        key=cue['id']
        check(re.fullmatch(r'B08[3-6](?:\.[1-6])?',key) and key not in ids,'Unexpected cue '+key)
        ids.append(key)
        if key=='B085.1':
            check(not cue['text'] and not cue.get('file'),'Keep the silent discovery')
        else:
            check(cue['text'] and cue['file']=='takes/'+key+'.wav','Wrong take for '+key)
            names.add(AUDIO+cue['file'])
    check(ids==['B083','B083.1','B084','B085','B085.1','B086']+
          ['B086.'+str(i) for i in range(1,7)],'Unexpected speech order')
    return names


def write(path,data):
    with path.open('x',encoding='utf-8') as f:
        json.dump(data,f,indent=2,sort_keys=True)
        f.write('\n')


def stage(original,ingest,work,revision):
    check(re.fullmatch('[a-f0-9]{40}',revision),'Use the verified source revision')
    check(not work.exists() and not work.is_symlink(),'Use a fresh work folder')
    pins=pinned_inputs(ROOT/'filmwork')
    shared={'filmwork/'+n for n in pins}
    takes=take_files(read(local(ingest,SPEC+'timing.json')))
    for p in (original,ingest,ROOT):
        check(not work.resolve().is_relative_to(p.resolve()),'Keep staging separate from inputs')
    work.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work.parent) as temp:
        new=Path(temp)/'working'
        new.mkdir()
        clone(ROOT,new,CODES)
        clone(original,new,shared)
        clone(ingest,new,takes)
        assets(new/'filmwork')
        check(digest(new/(AUDIO+'timing.json'))==digest(new/(SPEC+'timing.json')),'Different clocks')
        (new/'checks').mkdir()
        (new/'filmwork/unit9-final').mkdir()
        write(new/'source09.json',dict(revision=revision,files={p:digest(new/p) for p in CODES}))
        invoke(new,'filmwork/audio/remix.py')
        check(not work.exists(),'Destination appeared during staging')
        new.rename(work)
    print('Staged only current scripts, 41 shared inputs and the measured edit',work)


def invoke(folder,*args):
    sp.run([sys.executable,'-B',*map(str,args)],cwd=folder,check=True,
           env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1'))


def source_set(root):
    snapshot=read(local(root,'source09.json'))
    check(re.fullmatch('[a-f0-9]{40}',snapshot['revision']),'Missing code revision')
    check(snapshot['files']=={k:digest(local(root,k)) for k in CODES},
          'Scripts or specs changed since staging')
    pins=assets(root/'filmwork')
    t=read(local(root,SPEC+'timing.json'))
    return CODES|{'filmwork/'+n for n in pins}|take_files(t)|MIX|GEOMETRY|{SCENE,'source09.json'}


def checked_files(root):
    hashes={}
    for line in local(root,'SHA256SUMS').read_text().splitlines():
        value,key=line.split('  ',1)
        check(re.fullmatch('[a-f0-9]{64}',value) and key not in hashes,'Bad or repeated hash')
        check(key==Path(key).as_posix() and not Path(key).is_absolute() and '..' not in Path(key).parts,
              'Invalid member '+key)
        hashes[key]=value
    actual=set()
    for p in root.rglob('*'):
        check(not p.is_symlink(),'Symlink in archive '+p.name)
        if p.is_dir():continue
        # Running the viewer's Python commands may create local bytecode.
        if p.parent.name=='__pycache__' and p.suffix=='.pyc':
            parent=p.parent.parent
            key=(parent/(p.name.split('.')[0]+'.py')).relative_to(root).as_posix()
            if key in hashes:continue
        check(p.is_file(),'Unexpected entry '+p.name)
        actual.add(p.relative_to(root).as_posix())
    check(actual==set(hashes)|{'SHA256SUMS'},'Missing or unlisted package files')
    for name,expected in hashes.items():
        check(digest(local(root,name))==expected,'Changed '+name)
    return set(hashes)


def summaries(n,assembly,pictures,audio,review,current):
    hashes=assembly['films']
    check(set(hashes)==set(FILMS.values())-{FILMS['phone']},'Need all three assembled movies')
    check(assembly['frames']==n and assembly['settings']['SIZE']==100 and
          assembly['inputs']==current,'Old render or assembly inputs')
    unit,bridge,master=(hashes[FILMS[k]] for k in ('unit','bridge','master'))
    total=22106+n
    check(pictures['unit_sha256']==unit and pictures['bridge_sha256']==bridge and
          pictures['master_sha256']==master==audio['output_sha256']==review['master_sha256'],
          'Review reports reference different movies')
    check(pictures['unit_frames_verified']==n and pictures['prior_frames_verified']==22106 and
          pictures['bridge_identical_suffix'] and pictures['joined_frames_verified']==total==
          audio['frames']==review['frames'] and review['stereo_samples']==total*1600,
          'Frame or sample clock mismatch')
    check(assembly['previous_sha256']==audio['source_sha256'] and
          assembly['lead_sound_sha256']==audio['bridge_sha256'],'Mismatched bridge or previous film')
    check(audio['packet_identity_verified'] and audio['pcm_identity_verified'],'Check the mix')
    counts={'unit':n,'bridge':n+360,'master':total,'phone':total}
    files={**hashes,FILMS['phone']:review['review_sha256']}
    check(len(set(files.values()))==4 and all(re.fullmatch('[a-f0-9]{64}',h) for h in files.values()),
          'Invalid film identities')
    return [dict(role=k,name=name,frames=counts[k],sha256=files[name]) for k,name in FILMS.items()]


def record(root):
    t=read(local(root,SPEC+'timing.json'))
    n=t['frames']
    check(digest(root/(SPEC+'timing.json'))==digest(root/(AUDIO+'timing.json')),'Different clocks')
    scene=digest(local(root,SCENE))
    master=digest(local(root,AUDIO+'Unit-09.wav'))
    mix=read(local(root,AUDIO+'mix09.json'))
    check(mix['mix_sha256']==master and mix['timing_sha256']==digest(root/(SPEC+'timing.json')) and
          mix['dialogue_sha256']==digest(root/(AUDIO+'Dialogue.wav')) and
          mix['music']['excerpt_sha256']==digest(root/(AUDIO+'music09.flac')) and
          mix['frames']==n and mix['samples']==n*1600,'Stale mix report')
    check(read(local(root,'checks/visual-story.json'))['scene_sha256']==scene,'Old scene audit')
    letters=read(local(root,'checks/lettering.json'))
    check(not letters['exceptions'] and letters['tested']==n==
          read(local(root,'checks/geometry.json'))['frames_tested']==read(local(root,'exit.json'))['frames'],
          'Recheck the exported scene')
    reports=[read(local(root,'checks/'+name+'.json')) for name in ('assembly','pictures','audio','review')]
    films=summaries(n,*reports,sources(root))
    return dict(schema=SCHEMA,revision=read(local(root,'source09.json'))['revision'],
                scene_sha256=scene,mix_sha256=master,timing_sha256=digest(root/(SPEC+'timing.json')),
                approved_sha256=digest(root/(SPEC+'approved.json')),films=films)


def validate(root):
    members=checked_files(root)
    check(members==source_set(root)|EVIDENCE|{'checks/receipt.json'},'Unexpected package contents')
    receipt=read(local(root,'checks/receipt.json'))
    check(receipt==record(root),'Stale verification receipt')
    return receipt


def seal(folder,archive):
    files=sorted(p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file())
    with (folder/'SHA256SUMS').open('x',encoding='utf-8',newline='\n') as f:
        for key in files:
            f.write(digest(local(folder,key))+'  '+key+'\n')
    files.append('SHA256SUMS')
    with zipfile.ZipFile(archive,'x',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for key in files:
            z.write(local(folder,key),key)
    return files


def extract(archive,files,folder):
    with zipfile.ZipFile(archive) as z:
        check(z.namelist()==files and len(files)==len(set(files)),'Archive entries changed')
        z.extractall(folder)
    check(checked_files(folder)==set(files)-{'SHA256SUMS'},'Reopen failed')


def package(out,evidence,phone,archive):
    check(archive.suffix=='.zip' and not archive.exists() and not archive.is_symlink(),
          'Use a new ZIP destination')
    check(not archive.resolve().is_relative_to(ROOT),'Keep the archive outside its source')
    archive.parent.mkdir(parents=True,exist_ok=True)
    members=source_set(ROOT)
    with tempfile.TemporaryDirectory(dir=archive.parent) as temp:
        tmp=Path(temp)
        stage=tmp/'stage'
        stage.mkdir()
        clone(ROOT,stage,members)
        for name,directory in [('assembly',out),('pictures',evidence),('audio',evidence),('review',phone)]:
            clone(directory,stage/'checks',{name+'.json'})
        receipt=record(stage)
        write(stage/'checks/receipt.json',receipt)
        films={}
        for row in receipt['films']:
            key=row['role']
            path=local(phone if key=='phone' else out,row['name'])
            check(digest(path)==row['sha256'],'Different movie '+key)
            movie(path,row['frames'])
            films[key]=path
        candidate=tmp/archive.name
        files=seal(stage,candidate)
        copy=tmp/'extracted'
        extract(candidate,files,copy)
        check(validate(copy)==receipt,'Receipt changed inside archive')
        invoke(copy,'filmwork/audio/remix.py')
        invoke(copy,'filmwork/audio/mix09.py','--verify','--film',films['unit'])
        invoke(copy,'run.py','audit')
        invoke(copy,'run.py','handoff')
        invoke(copy,'run.py','edit-test',tmp/'title edit')
        invoke(copy,'run.py','render',tmp/'pictures','1')
        check((tmp/'pictures/00001.png').stat().st_size>1000,'No first frame')
        for path in films.values():
            invoke(copy,'verify.py','--film',path)
        check(validate(copy)==receipt,'Source changed on reopening')
        # Exclusive creation protects any previous delivery, including races.
        with candidate.open('rb') as src,archive.open('xb') as dst:
            shutil.copyfileobj(src,dst)
        check(digest(candidate)==digest(archive),'ZIP copy mismatch')
    print('Private archive',archive.name,archive.stat().st_size,digest(archive))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest='command',required=True)
    a=commands.add_parser('stage')
    for key in ('original','ingest','work'):
        a.add_argument(key,type=Path)
    a.add_argument('--revision',required=True)
    b=commands.add_parser('package')
    for key in ('out','evidence','phone','archive'):
        b.add_argument(key,type=Path)
    args=vars(p.parse_args())
    command=args.pop('command')
    for k,v in args.items():
        if isinstance(v,Path):args[k]=v.absolute()
    (stage if command=='stage' else package)(**args)
