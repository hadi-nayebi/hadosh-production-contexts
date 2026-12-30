"""Tracked, resumable ranges of the same continuous picture stream."""
import bpy,sys,json,os,time,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from project import Projector,encoder,write
def sha(path):
    with path.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def valid(path,stamp):
    try:
        meta=json.loads(path.with_suffix('.json').read_text())
        return meta['input']==stamp and sha(path)==meta['sha256']
    except (OSError,ValueError,KeyError):
        return False

def run():
    folder=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    root=Path(__file__).resolve().parent
    scene=Path(bpy.data.filepath)
    identity={p.name:sha(p) for p in (scene,root/'project.py',root/'camera/glass.cc',root/'camera/glass.inc',root/'paint.cc',root/'expose.py')}
    started=time.monotonic()
    projector=Projector()
    print('Startup',time.monotonic()-started,identity,flush=True)
    for job in sorted(folder.glob('*.job')):
        try:
            working=job.with_suffix('.running')
            os.rename(job,working)
        except FileNotFoundError:
            continue
        start,end=map(int,working.read_text().split())
        key=hashlib.sha256(json.dumps([identity,start,end],sort_keys=True).encode()).hexdigest()
        dest=folder/f'{start:05d}.mp4'
        if valid(dest,key):
            working.rename(job.with_suffix('.done'))
            continue
        tmp=dest.with_suffix('.building.mp4')
        writer=encoder(tmp)
        began=time.monotonic()
        records=[]
        try:
            for f in range(start,end+1):
                tic=time.monotonic()
                frame=projector.raster(f)
                dt=time.monotonic()-tic
                writer.stdin.write(frame)
                records.append([f,hashlib.sha256(frame).hexdigest(),round(dt,6)])
                if f==start or f%60==0:print('Picture',f,'wall',round(time.monotonic()-began,3),flush=True)
            writer.stdin.close()
            if writer.wait():raise RuntimeError('encoding failed')
            proof=dict(first=start,last=end,input=key,sha256=sha(tmp),scene=identity,frames=records,seconds=round(time.monotonic()-began,5))
            os.replace(tmp,dest)
            write(dest.with_suffix('.json'),json.dumps(proof).encode())
            working.rename(job.with_suffix('.done'))
            print('Saved',dest.name,proof['seconds'],flush=True)
        finally:
            if writer.poll() is None:
                writer.kill()
                writer.wait()
    print('Completed in',time.monotonic()-started,flush=True)

if __name__=='__main__':run()
