"""Run a clean production acceptance test. Never writes to the source project.

Usage: python3 tests/acceptance.py EMPTY_NEW_DIRECTORY --reference /path/to/extracted-reference
Allow space for a full pose cache, the encoded units, edit revisions and evidence.
No reference file is passed to a generation command.
"""
import argparse, json, os, shutil, sys, time, subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import ROOT, Production, runs, digest, write, load
from media import audio_hash, audio_clock, vcl
CASES={'sign':.05,'dolly':.535,'size':1.75,'galleon':48.,'print':.1,'hold':.1,'question':286.}

def copy_sources(destination):
    if destination.exists() or destination.is_relative_to(ROOT):raise ValueError('Choose a new directory outside the source')
    destination.mkdir(parents=True)
    p=Production()
    files={'chapter.json','studio.py','engine.py','editor.py','media.py','latency.py','locate.py',
           'inputs/assets.json','inputs/cues.json','inputs/Flight-index.csv',p.data['mix'],p.data['aac']}
    for i,u in p.units.items():files.update(p.inventory(i));files.add(u['controls'])
    for name in sorted(files):
        target=destination/name
        target.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(ROOT/name,target)
        if digest(ROOT/name)!=digest(target):raise ValueError('Copy failure '+name)
    assert not any(destination.glob('**/*.mp4')) and not (destination/'cache').exists()
    return files

def span_hashes(path):
    data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-threads','4','-i',str(path),
          '-map','0:v:0','-an','-fps_mode','passthrough','-pix_fmt','yuv420p','-threads','2',
          '-f','framehash','-hash','sha256','-'])
    frames=[r.rsplit(b',',1)[-1].strip() for r in data.splitlines() if not r.startswith(b'#')]
    assert len(frames)==10150
    return frames

def test(d,ref,copy_only):
    files=copy_sources(d)
    if copy_only:return print('Prepared',len(files),'authored inputs and engine files')
    os.environ['CHAPTER_CACHE']=str(d/'cache')
    times=d/'out/times.jsonl'
    movie=d/'out/Chapter-1.mp4'
    events=[]
    def run(*args):
        index=len(times.read_text().splitlines()) if times.exists() else 0
        t=time.monotonic()
        with (d/'acceptance.log').open('a') as f:
            cmd=[sys.executable,'studio.py',*map(str,args)]
            r=subprocess.run(cmd,cwd=d,stdout=f,stderr=subprocess.STDOUT)
        rows=[json.loads(s) for s in times.read_text().splitlines()[index:]] if times.exists() else []
        result={'command':' '.join(cmd[1:]),'seconds':round(time.monotonic()-t,3),'exit':r.returncode,
                'rendered':sum(e['count'] for e in rows if e['stage']=='render'),
                'exposures':[e['unit'] for e in rows if e.get('exposure')],
                'frames':[(e['unit'],e['layer'],e['frames']) for e in rows if e['stage']=='render']}
        print(result,flush=True);events.append(result);write(d/'acceptance.json',events)
        if r.returncode:raise RuntimeError(f'Check {d}/acceptance.log')
        return result
    cold=run('build')
    assert cold['rendered']==5726 and cold['exposures']==[3,4]
    run('verify','--reference',ref)
    warm=run('build')
    assert not warm['rendered'] and not warm['exposures']
    p=Production(d)
    baseline=digest(movie)
    pictures=span_hashes(movie)
    video=vcl(movie)
    audio=audio_hash(movie);clock=audio_clock(movie)
    for name,value in CASES.items():
        r=p.rules[name];i=r['unit'];c=p.controls(i)
        plan=p.change(i,c,{**c,r['key']:value})
        layer,=plan['layers']
        predicted=plan['layers'][layer]
        src=d/p.units[i]['controls'];original=digest(src)
        run('edit',name,value,'--apply')
        preview=run('preview',name)
        build=run('build')
        rendered=preview['frames']+build['frames']
        assert all((u,l)==(i,layer) for u,l,frames in rendered)
        observed=[f for u,l,frames in rendered for a,b in frames for f in range(a,b+1)]
        assert runs(observed)==predicted['poses'] and len(observed)==predicted['pose_count']
        assert preview['exposures']+build['exposures']==([i] if plan['exposure'] else [])
        run('verify')
        assert audio_hash(movie)==audio and audio_clock(movie)==clock
        for label,old,new in [('coded',video,vcl(movie)),('decoded',pictures,span_hashes(movie))]:
            changed=[j for j,(x,y) in enumerate(zip(old,new,strict=True),1) if x!=y]
            assert changed and all(p.at(j)[0]==i for j in changed)
            if label=='decoded':assert any(a<=j<=b for j in changed for a,b in predicted['joined'])
            build[label+'_intervals']=runs(changed)
        write(d/'acceptance.json',events)
        run('restore');assert digest(src)==original
        back=run('build')
        assert not back['rendered'] and not back['exposures'] and digest(movie)==baseline
        run('verify','--reference',ref)

if __name__=='__main__':
    if not __debug__:sys.exit('Assertions required')
    par=argparse.ArgumentParser()
    par.add_argument('destination',type=Path)
    par.add_argument('--reference',type=Path)
    par.add_argument('--copy-only',action='store_true')
    args=par.parse_args()
    if not args.copy_only and not args.reference:par.error('--reference is required for acceptance')
    test(args.destination.resolve(),args.reference.resolve(strict=True) if args.reference else None,args.copy_only)
