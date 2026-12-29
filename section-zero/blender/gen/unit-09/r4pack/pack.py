"""Create two private R4 archives from the exact audited source, selected render intervals and assembled movies.

Example from the production root, with R3 master inputs in prod/:
    python3 -B r4pack/pack.py r4/scene --prepare
    python3 -B r4pack/pack.py r4/scene r4/cache r4/out --revision COMMIT
"""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tempfile
import zipfile
sys.dont_write_bytecode=True
from verify import (R, ROLES, SUPPLEMENT, REPORTS, SCENE, R3_REV, cache_files, canonical,
                    checked, hashes, native, need, read, receipt, safe, sha, verify, rgb_digest)
SOURCE_ZIP='f9a4fdbee589961823e8c28209b70fa5b2966d5b9c68ce4a127fd2f62afe3d0e'
POSES=[1,631,901,1361,1659,2420,2700]

def output(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf-8') as fp:
        json.dump(data,fp,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)
        fp.write('\n')

def copyfile(src,dst):
    need(src.resolve()==src.absolute() and src.is_file(),'Missing or linked source '+str(src))
    dst.parent.mkdir(parents=True,exist_ok=True)
    with src.open('rb') as f,dst.open('xb') as g:
        shutil.copyfileobj(f,g,1024*1024)
    need(sha(src)==sha(dst),'Copy interrupted '+dst.name)

def copyset(root,dest,keys):
    for name in sorted(keys):
        copyfile(safe(root,name),dest/name)

def call(root,*command,env=None):
    process=sp.run([sys.executable,'-B',*map(str,command)],cwd=root,
                   env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',
                            **(env or {})),stdout=sp.PIPE,stderr=sp.STDOUT)
    if process.returncode:
        sys.stderr.buffer.write(process.stdout[-5000:])
        raise RuntimeError('Verification failed '+str(command))
    print('PASS',*command[:2],flush=True)

def production_keys(scene,reference,extras):
    need(sha(reference)==SOURCE_ZIP,'Use the private R3 source archive')
    with zipfile.ZipFile(reference) as z:
        manifest=json.loads(z.read('source09.json'))
    need(manifest['revision']==R3_REV,'R3 parent revision')
    # Replace superseded R3 release entry points. Keep the original scene generator and shared
    # helper modules under their original names because native build and cache checks hash them.
    authored=set(manifest['files'])-{'release09.py','verify.py','README.md','review09.py'}
    for key in extras:
        need(re.fullmatch('[A-Za-z0-9_-]+[.]py',key) and key not in SUPPLEMENT,'Unexpected extra helper')
        authored.add(key)
    required=native(scene)|authored|REPORTS|{SCENE}
    # Only approved files can be copied. Detect a new module instead of silently dropping it.
    for p in (scene/'filmwork').rglob('*'):
        if p.is_file() and p.suffix in ('.py','.blend','.json','.wav','.flac','.ttf'):
            need(p.relative_to(scene).as_posix() in required,'Review new input '+str(p))
    return authored,required

def rebuild(scene,keys,working,threads):
    root=working/'cold'
    copyset(scene,root,keys)
    env=dict(THREADS=str(threads),SIZE='100',GLOW='1',SAMPLES='4')
    print('Checking the actual scene and a fresh source build at poses',POSES,flush=True)
    call(root,'run.py','audit',env=env)
    call(root,'run.py','handoff',env=env)
    call(root,'run.py','edit-test',working/'edit',env=env)
    call(root,'run.py','render',working/'saved',*POSES,env=env)
    (root/SCENE).rename(working/'outside.blend')
    call(root,'run.py','build',env=env)
    call(root,'run.py','audit',env=env)
    call(root,'run.py','render',working/'rebuilt',*POSES,env=env)
    matches={}
    for i in POSES:
        name=f'{i:05d}.png'
        a,b=[rgb_digest(working/t/name) for t in ('saved','rebuilt')]
        need(a==b,'Rebuilt RGB differs at '+str(i))
        matches[str(i)]=a
    return dict(scene_sha256=sha(working/'outside.blend'),rgb_sha256=matches,settings=dict(SIZE=100,GLOW=1,SAMPLES=4),
                checks=['packed-mix','linked-assets','exported-exit','reversible-title','fresh-build-without-old-scene'],
                blender=sp.check_output([os.getenv('BLENDER','blender'),'--version'],text=True).splitlines()[0])

def obtain_proof(scene,keys,proofs,threads):
    before=canonical(hashes(scene,keys))
    proofs.mkdir(exist_ok=True,parents=True)
    key='proof-'+before+'.json'
    record=proofs/key
    if not record.exists():
        with tempfile.TemporaryDirectory(dir=proofs) as tmp:
            report=rebuild(scene,keys,Path(tmp),threads)
            need(before==canonical(hashes(scene,keys)),'Source changed while checking')
            report['source_set_sha256']=before
            output(record,report)
    proof=read(proofs,key)
    need(proof['source_set_sha256']==before and proof['scene_sha256']==sha(scene/SCENE) and
         set(proof['rgb_sha256'])==set(map(str,POSES)) and proof['blender'].startswith('Blender 4.3.2'),
         'Different clean build proof')
    print('Verified fresh source proof',key,flush=True)
    return proof

def seal(root,archive,extraction):
    files={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
    values=hashes(root,files)
    with (root/'SHA256SUMS').open('x',encoding='utf-8',newline='\n') as fp:
        for name,h in values.items():
            fp.write(h+'  '+name+'\n')
    files.add('SHA256SUMS')
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
        for k in sorted(files):
            # Stable member dates avoid host-dependent timestamp changes.
            info=zipfile.ZipInfo(k,date_time=(1980,1,1,0,0,0))
            info.external_attr=0o100644<<16
            info.compress_type=zipfile.ZIP_STORED if k.endswith('.mp4') else zipfile.ZIP_DEFLATED
            with safe(root,k).open('rb') as source,z.open(info,'w') as member:
                shutil.copyfileobj(source,member,1024*1024)
    with zipfile.ZipFile(archive) as z:
        need(z.namelist()==sorted(files),'Archive member order or contents changed')
        z.extractall(extraction)
    need(checked(extraction)==values,'Archive does not match input set')

def package(scene,cache,out,reference,helper,revision,folder,proofs,threads,extras,prepare):
    authored,keys=production_keys(scene,reference,extras)
    proof=obtain_proof(scene,keys,proofs,threads)
    if prepare:
        return
    need(cache and out and revision and re.fullmatch('[0-9a-f]{40}',revision) and revision!=R3_REV,
         'Provide cache, movie output and the verified new Unit 9 commit using --revision')
    names=['Direction-Unit-09-R4-Blender.zip','Direction-Unit-09-R4-Cache.zip','Direction-Unit-09-R4-Manifest.json']
    folder.mkdir(parents=True,exist_ok=True)
    for original in (scene,cache,out):
        need(not folder.is_relative_to(original),'Destination must stay outside source and footage')
    need(all(not (folder/n).exists() and not (folder/n).is_symlink() for n in names),'Choose a fresh destination')
    assembly=read(out,'assembly.json')
    need(sha(helper)==assembly['assembler_sha256'],'Assembly script differs from the version used')
    need(assembly['inputs']==read(cache,'render-inputs.json')['inputs'],'Stale render cache')
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        work=Path(tmp)
        stage=work/'stage'
        clean=work/'extracted scene'
        reels=work/'extracted cache'
        copyset(scene,stage,keys)
        copyset(R,stage,SUPPLEMENT-{'assemble_r4.py'})
        copyfile(helper,stage/'assemble_r4.py')
        copyfile(safe(out,'assembly.json'),stage/'checks/assembly.json')
        copyfile(safe(cache,'render-inputs.json'),stage/'checks/render-inputs.json')
        output(stage/'checks/intervals.json',assembly['reels'])
        output(stage/'checks/rebuild.json',proof)
        sizes={k:safe(out,k).stat().st_size for k in assembly['films']}
        output(stage/'source09.json',dict(revision=revision,base_revision=R3_REV,files=hashes(stage,authored),
                                          supplement=hashes(stage,SUPPLEMENT),film_bytes=sizes))
        record=receipt(stage)
        output(stage/'checks/receipt.json',record)
        movies=[safe(out,row['name']) for row in record['films']]
        cache_keys=cache_files(stage,cache)
        copyset(cache,work/'selected',cache_keys)
        seal(work/'selected',work/names[1],reels)
        seal(stage,work/names[0],clean)
        # Use the extracted code and inputs. If a dependency was only in the working directory this fails.
        call(clean,'verify.py','--cache',reels,*[word for p in movies for word in ('--film',p)])
        call(clean,'filmwork/audio/remix.py')
        call(clean,'filmwork/audio/mix09.py','--verify','--film',out/ROLES['unit'][0])
        call(clean,'run.py','audit',env=dict(THREADS=str(threads)))
        need(verify(clean)==record,'Archive changed on opening')
        need(canonical(hashes(scene,keys))==proof['source_set_sha256'],'Working source changed during release')
        need(hashes(out,assembly['films'])==assembly['films'],'Movies changed during release')
        need(sha(out/'assembly.json')==sha(stage/'checks/assembly.json'),'Movie receipts changed')
        manifest={**record,'packages':[dict(name=name,sha256=sha(work/name),bytes=(work/name).stat().st_size)
                                       for name in names[:2]],'next_score_sample':26427462,'fps':30,
                  'camera_controls':'filmwork/unit9-build/spec/camera.json',
                  'timing':'filmwork/unit9-build/spec/timing.json','exit':'exit.json',
                  'unit_9_start_joined_frame_1based':22107,'unit_10_start_joined_frame_1based':24807,
                  'lead_in_preview_only_frames':150,'rebuild_pose_frames':POSES}
        output(work/names[2],manifest)
        for name in names:
            copyfile(work/name,folder/name)
            print(name,(folder/name).stat().st_size,sha(folder/name),flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    path=lambda v:Path(v).resolve()
    p.add_argument('scene',type=path)
    p.add_argument('cache',type=path,nargs='?')
    p.add_argument('out',type=path,nargs='?')
    p.add_argument('--reference',type=path,default=path('prod/Direction-Unit-09-R3-Blender.zip'))
    p.add_argument('--helper',type=path,default=path('r4tools/assemble_r4.py'))
    p.add_argument('--revision')
    p.add_argument('--folder',type=path)
    p.add_argument('--proofs',type=path,default=R/'proofs')
    p.add_argument('--threads',type=int,default=3)
    p.add_argument('--extra',dest='extras',action='append',default=[])
    p.add_argument('--prepare',action='store_true',help='Check native scene, exercise edit and prove cold replay before the render finishes')
    a=vars(p.parse_args())
    if a['folder'] is None:
        a['folder']=a['scene'].parent
    package(**a)

if __name__=='__main__':
    main()
