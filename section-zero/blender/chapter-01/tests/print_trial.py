"""Compare an incremental B033 edit to an independent clean build. Each uses a new workspace."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess,sys,time
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from acceptance import copy_sources
from timeline import Production, digest, load,valid,write
from media import audio_hash

def trial(d,reference):
    assert digest(reference)=='11c31b75918a285315274615b7e9898f8055de135bbbbc2e50f5b8f64aa9586d'
    expected=load(reference)['3']['pose_to_rgb24_sha256']
    os.environ.pop('CHAPTER_CACHE',None)
    inc=d/'incremental';fresh=d/'independent'
    copy_sources(inc);copy_sources(fresh)
    record={}
    def run(root,*command):
        subprocess.run([sys.executable,'studio.py',*command],cwd=root,check=True,stdout=sys.stderr)
    def view(root,name,count):
        start=time.monotonic()
        timing=root/'out/times.jsonl'
        n=len(timing.read_text().splitlines()) if timing.exists() else 0
        run(root,'preview','print')
        wall=time.monotonic()-start
        rows=[json.loads(line) for line in timing.read_text().splitlines()[n:]]
        plan,=[r for r in rows if r['stage']=='render-plan']
        assert plan['to_render']==count
        assert sum(r['count'] for r in rows if r['stage']=='render')==count
        p=Production(root)
        a,b=p.lookup('print')[0]['review']
        paths=list(p.tasks(3,p.controls(3),p.local(3,a,b)))
        rgb={}
        for _,pose,path in paths:
            assert valid(path)
            with Image.open(path) as frame:rgb[pose]=hashlib.sha256(frame.convert('RGB').tobytes()).hexdigest()
        movie=p.out/f'Preview-{a:05}-{b:05}.mp4'
        data=dict(sha256=digest(movie),aac=audio_hash(movie).decode(),rgb=rgb)
        record[name]=dict(wall=round(wall,3),plan=plan,output=data)
        write(d/'results.json',record)
        return data
    base=view(inc,'original',30)
    assert all(expected[str(f)]==h for f,h in base['rgb'].items())
    assert view(inc,'warm',0)==base
    run(inc,'edit','print','0.1','--apply')
    edit=view(inc,'edit',14)
    assert [f for f,h in edit['rgb'].items() if h!=base['rgb'][f]]==list(range(2981,3047,5))
    assert edit['aac']==base['aac'] and edit['sha256']!=base['sha256']
    run(fresh,'edit','print','0.1','--apply')
    assert view(fresh,'independent',30)==edit
    run(inc,'restore')
    assert view(inc,'restored',0)==base
    run(inc,'scenes','--unit','3')
    print('PASS print exposures, 30 R5 poses, 14 edited poses, clean replay, audio, exact rollback')
if __name__=='__main__':
    if not __debug__:sys.exit('Assertions required')
    par=argparse.ArgumentParser()
    par.add_argument('destination',type=Path)
    par.add_argument('--reference',type=Path,required=True)
    args=par.parse_args()
    trial(args.destination.resolve(),args.reference.resolve())
