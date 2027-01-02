"""Resume full-scene rendering and stream a verified range cache into one film."""
from pathlib import Path
import subprocess as sp,sys,json,hashlib,argparse,os,time,tempfile,concurrent.futures
from edits import sha,atomic
ROOT=Path(__file__).resolve().parent
WIDTH=240
COUNT=11608
SCENE=ROOT/'Chapter-2.blend'

def identity():
    return {p.name:sha(p) for p in (SCENE,ROOT/'project.py',ROOT/'camera/glass.cc',ROOT/'camera/glass.inc',ROOT/'paint.cc',ROOT/'expose.py')}
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
def windows():
    for first in range(1,COUNT+1,WIDTH):yield first,min(first+WIDTH-1,COUNT)

def inspect(folder,a,b,spec):
    path=folder/f'{a:05d}.mp4'
    j=json.loads(path.with_suffix('.json').read_text())
    assert j['scene']==spec and sha(path)==j['sha256'], 'source or file changed'
    assert (a,b)==(j['first'],j['last'])
    assert [x[0] for x in j['frames']]==list(range(a,b+1))
    v=probe(path)[0]
    assert int(v['nb_frames'])==b-a+1 and v['r_frame_rate']=='30/1'
    return j

def queue(folder,count,threads):
    # Use an exclusive lock. Recreate only stale, partial and corrupted jobs.
    import fcntl
    with (folder/'.lock').open('a')as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        spec=identity()
        for pending in list(folder.glob('*.job'))+list(folder.glob('*.running')):
            pending.unlink()
        for a,b in windows():
            try:inspect(folder,a,b,spec)
            except (OSError,ValueError,AssertionError,KeyError,sp.CalledProcessError):
                atomic(folder/f'{a:05d}.job',f'{a} {b}'.encode())
        if not any(folder.glob('*.job')):return
        def run(index):
            with (folder/f'worker.{index}.log').open('w')as fp:
                sp.run(['blender','-b','-t','1','--factory-startup','--disable-autoexec',str(SCENE),
                        '--python-exit-code','1','-P',str(ROOT/'expose.py'),'--',str(folder)],
                       stdout=fp,stderr=sp.STDOUT,check=True,
                       env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','PAINT_THREADS':str(threads)})
        with concurrent.futures.ThreadPoolExecutor(count)as ex:list(ex.map(run,range(count)))

def finish(folder,out,exact=False):
    spec=identity()
    records=[];paths=[]
    for a,b in windows():
        j=inspect(folder,a,b,spec)
        paths.append(f"file '{a:05d}.mp4'")
        records.extend(j['frames'])
    assert len(records)==COUNT
    atomic(folder/'exposures.json',json.dumps({'producer':spec,'frames':records}).encode())
    manifest=folder/'track.ffconcat'
    atomic(manifest,('ffconcat version 1.0\n'+'\n'.join(paths)+'\n').encode())
    audio=ROOT/'sound'/('Chapter2.wav' if exact else 'media/Listening.m4a')
    if not exact:
        if json.loads((ROOT/'sound/gain.json').read_text()):raise ValueError('Use --lossless for edited sound')
    tmp=out.with_name('.assembling-'+out.name)
    sp.run(['ffmpeg','-y','-v','error','-xerror','-nostdin','-f','concat','-safe','1','-i',manifest,
            '-i',audio,'-map','0:v:0','-map','1:a:0','-c:v','copy','-bsf:v',
            'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1',
            '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
            '-c:a','alac' if exact else 'copy','-movie_timescale','48000','-video_track_timescale','15360',
            '-avoid_negative_ts','disabled','-movflags','+faststart',tmp],check=True)
    v,a=probe(tmp)
    assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate'],v['start_pts'],v['duration_ts'])==(1280,720,str(COUNT),'30/1',0,COUNT*512)
    assert all(v[k]=='bt709' for k in ['color_primaries','color_transfer','color_space'])
    assert a['start_pts']==0 and a['duration_ts']==COUNT*1600 and a['time_base']=='1/48000'
    verify=[sys.executable,ROOT/'sound/packet_audio.py','--verify',tmp]
    if exact:verify.append('--exact')
    receipt=json.loads(sp.check_output(verify))
    os.replace(tmp,out)
    report={'video':v,'audio':a,'mix':receipt,'sha256':sha(out),'bytes':out.stat().st_size,
            'evaluations':len(records),'distinct_raw_rgb':len(set(r[1]for r in records)),
            'exact_consecutive_repeats':sum(r[1]==s[1] for r,s in zip(records,records[1:]))}
    atomic(folder/(out.stem+'-proof.json'),json.dumps(report,indent=2).encode())
    print('Verified',out,report['sha256'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--workers',type=int,default=1);p.add_argument('--threads',type=int,default=2)
    p.add_argument('--lossless',action='store_true',help='Use lossless ALAC sound')
    p.add_argument('--finish-only',action='store_true')
    a=p.parse_args()
    if a.out.exists():raise FileExistsError(a.out)
    a.folder.mkdir(exist_ok=True,parents=True)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    if not a.finish_only:queue(a.folder,a.workers,a.threads)
    finish(a.folder,a.out,a.lossless)
