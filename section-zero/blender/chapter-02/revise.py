"""Export a typed revision of this release. Reuse only verified pictures from this exact single-scene render."""
import argparse,sys,time,os,subprocess as sp,json,tempfile,shutil
from pathlib import Path
import edits,export
from compare import clock
ROOT=Path(__file__).resolve().parent

def pack(p,options):
    return sp.run(p,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','PAINT_THREADS':str(options.threads)},check=True)
def frames(path):
    data=sp.check_output(['ffmpeg','-v','error','-i',path,'-map','0:v:0','-c:v','copy','-f','framehash','-hash','sha256','-'],text=True)
    return [line.split(',')[-1].strip() for line in data.splitlines() if not line.startswith('#')]
def execute(a):
    start=time.monotonic()
    root=a.cache.resolve()
    root.mkdir(exist_ok=True,parents=True)
    output=a.out.resolve()
    if output.exists() or output.suffix.lower()!='.mp4':raise ValueError('Supply a fresh mp4 destination')
    output.parent.mkdir(parents=True,exist_ok=True)
    lock=edits.read('release.json')
    ledger=edits.read('proof/exposures.json')
    review=edits.read('proof/'+('Direction-Chapter-02-Concept-Space-R2-proof.json'))
    if edits.sha(a.film)!=review['sha256']:raise ValueError('Use the exact matching Chapter 2 viewing film.')
    if edits.sha(ROOT/'Chapter-2.blend')!=lock['scene'] or edits.picture_source()!=lock['picture']:raise ValueError('Base revision changed')
    for name,sha in ledger['producer'].items():
        if name!='Chapter-2.blend' and export.identity()[name]!=sha:raise ValueError('Renderer changed')
    delta=json.loads(a.change.read_text())
    cfg=edits.read('chapter.json')
    cfg.update(delta)
    plan=edits.plan(cfg)
    if cfg.get('rail'):
        # The actual curve handles determine support. Obtain the validated interval in Blender.
        args=['blender','-b','-t','1','--factory-startup','--disable-autoexec',ROOT/'Chapter-2.blend','--python-exit-code','1','-P',ROOT/'preview.py','--','--change',a.change,'--plan']
        result=sp.check_output(args,text=True)
        plan=json.loads(next(line[9:] for line in result.splitlines() if line.startswith('FORECAST ')))
    if set(delta)-{'rail','profile','caption','grid_width','hold','copy_scale','markers','retract'}:raise ValueError('Unexpected change')
    spans=[(l,r) for v in plan.values() for l,r in v]
    windows=[(l,r)for l,r in export.windows() if any(x<=r and y>=l for x,y in spans)]
    print('Support',plan,'Encoding',windows,flush=True)
    if a.plan:return
    receipt={'scene':lock['scene'],'baseline':review['sha256'],'settings':delta,'forecast':plan,'encoding':windows,'raw_changed':[],'windows':[]}
    # The original stream was generated in independent GOPs on this clock.
    # Do not import arbitrary or old footage. Copy only verified unchanged packets.
    with tempfile.TemporaryDirectory(dir=root)as tmp:
        d=Path(tmp)
        pack(['ffmpeg','-v','error','-i',a.film,'-map','0:v','-c','copy','-f','segment','-segment_frames',','.join(map(str,range(240,11608,240))),
              '-reset_timestamps','1','-segment_format','mp4','-segment_format_options','movie_timescale=48000:video_track_timescale=15360','-avoid_negative_ts','disabled',d/'%03d.mp4'],a)
        video=[]
        for i,(l,r) in enumerate(export.windows()):
            path=d/f'{i:03d}.mp4'
            if (l,r)in windows:
                dest=d/'png'
                pack(['blender','-b','-t','1','--factory-startup','--disable-autoexec',ROOT/'Chapter-2.blend','--python-exit-code','1','-P',ROOT/'preview.py','--',
                      '--change',a.change,'--range',str(l),str(r),'--cache',root/'pictures','--out',dest],a)
                result=json.loads((dest/'receipt.json').read_text())
                assert result['revision']==delta and result['forecast']==plan
                for key,v in result['frames'].items():
                    f=int(key)
                    if ledger['frames'][f-1][1]!=v['rgb']:
                        assert any(x<=f<=y for x,y in spans),('Outside support',f)
                        receipt['raw_changed'].append(f)
                receipt['windows'].append([l,r,result['renders'],result['hits'],result['seconds']])
                pack(['ffmpeg','-y','-v','error','-filter_threads','1','-threads','1','-framerate','30','-start_number',str(l),'-i',dest/'%05d.png',
                      '-vf','format=rgb24,scale=1280:720:out_color_matrix=bt709:flags=lanczos,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
                      '-color_trc','bt709','-c:v','libx264','-threads','1','-crf','18','-preset','fast','-video_track_timescale','15360','-movie_timescale','48000',path],a)
                shutil.rmtree(dest)
            video.append("file '%03d.mp4'"%i)
        manifest=d/'video.ffconcat'
        manifest.write_text('ffconcat version 1.0\n'+'\n'.join(video)+'\n')
        target=output.with_name('.'+str(os.getpid())+'-'+output.name)
        audio=ROOT/'sound/Chapter2.wav' if a.lossless else a.film
        if not a.lossless and edits.read('sound/gain.json'):raise ValueError('Use --lossless for modified sound')
        pack(['ffmpeg','-v','error','-f','concat','-safe','1','-i',manifest,'-i',audio,'-map','0:v:0','-map','1:a:0','-c:v','copy','-bsf:v',
              'h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
              '-c:a','alac' if a.lossless else 'copy','-movie_timescale','48000','-video_track_timescale','15360','-avoid_negative_ts','disabled','-movflags','+faststart',target],a)
        assert clock(target)['checked_pts']==11608
        test=[sys.executable,ROOT/'sound/packet_audio.py','--verify',target]
        if a.lossless:test.append('--exact')
        receipt['sound']=json.loads(sp.check_output(test))
        if not a.lossless:assert receipt['sound']==review['mix']
        old,new=frames(a.film),frames(target)
        assert len(old)==len(new)==11608
        # Compare packets in decoding order. All encoding windows are closed at their ends.
        diff=[n for n,(x,y)in enumerate(zip(old,new),1)if x!=y]
        assert all(any(x<=n<=y for x,y in windows)for n in diff),('Unexpected video packet change',diff[:5])
        receipt.update(changed_packet_count=len(diff),sha256=edits.sha(target),seconds=round(time.monotonic()-start,4))
        os.replace(target,output)
        edits.atomic(output.with_suffix('.json'),json.dumps(receipt,indent=1).encode())
        print('Verified',output,receipt['seconds'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['film','change','out','cache']:p.add_argument(n,type=Path)
    p.add_argument('--threads',type=int,default=2)
    p.add_argument('--lossless',action='store_true')
    p.add_argument('--plan',action='store_true')
    execute(p.parse_args())
