"""Run disposable Chapter 1 review tests. No original project file is edited.
Default is planning and rejection tests only. Use --edit hold or --edit all
to time live previews, joined reviews, visibility and exact rollback.
"""
from pathlib import Path
import argparse, json, os, shutil, subprocess, sys, tempfile, time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import ROOT, Production, digest, load, write, valid
from review_cut import run, FILM, REFERENCE
from quick import short
from acceptance import CASES
from visible import measure

def copy(dst):
    p=Production()
    files={'chapter.json','studio.py','engine.py','editor.py','media.py','latency.py',
           'review_cut.py','quick.py','locate.py','inputs/assets.json','inputs/cues.json','inputs/benchmarks.json',
           p.data['mix'],p.data['aac'],'Chapter-1.blend','Chapter-1.source.json'}
    for i,u in p.units.items():
        files.update(p.inventory(i));files.add(u['controls'])
        for label in ['scene','base']:
            if label not in u:continue
            files.add(u[label]);files.add(str(Path(u[label]).with_suffix('.source.json')))
        if u.get('exposure'):files.add('out/'+u['exposure']+'.png')
        for r in p.rules.values():
            if r['unit']==i:assert p.controls(i)[r['key']]==r['default'],'Use unedited inputs'
    if load(ROOT/'Chapter-1.source.json').get('conform'):
        files.update(('out/Chapter-1.mp4', 'out/Chapter-1.mp4.receipt', 'out/Chapter-1.revision'))
    for f in files:
        (dst/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/f,dst/f)
    for tree in ['review-inputs','cache/scenes','cache/photos']:
        shutil.copytree(ROOT/tree,dst/tree,copy_function=shutil.copyfile)
    return {f:digest(dst/f) for f in files}

def check(folder):
    p=Production(folder)
    assert not run(p,plan=True)['requested']
    def controls(key,value):
        rule=p.rules[key]
        path=folder/p.units[rule['unit']]['controls']
        write(path,{**load(path),rule['key']:value})
    from latency import estimate
    cases={}
    for name,count in dict(sign=20,dolly=3,size=72,galleon=38,hold=1,print=14,question=34).items():
        controls(name,CASES[name])
        q=Production(folder)
        full=run(q,plan=True)
        focus=short(q,name,plan=True)
        assert full['controls']==[name] and full['requested']==full['to_render']==count
        assert full['exposure_jobs']==(['B033'] if name=='print' else [])
        assert focus['renders']==(22 if name=='size' else count)
        assert focus['window'][1]-focus['window'][0]==149
        assert len(focus['profile'])==1
        unit,layer,n,threads,state,photo=focus['profile'][0]
        assert unit==q.rules[name]['unit'] and n==focus['renders'] and photo==(name=='print')
        assert threads==(2 if name in ('dolly','sign') else 6) and state in ('generate','relink','ready')
        if name=='hold':
            forecast=estimate(q,name,6)
            assert forecast['preview_work']==focus['profile']
            assert forecast['missing_now']['five_seconds']==1
        cases[name]=[count,focus['renders']]
        controls(name,p.rules[name]['default'])
    controls('size',1.6000000000000003)
    try:run(Production(folder),plan=True)
    except ValueError as e:assert 'precision' in str(e)
    else:raise AssertionError('Sub-precision change in a control file')
    controls('size',p.rules['size']['default'])
    controls('hold',CASES['hold']);controls('galleon',CASES['galleon'])
    combo=run(Production(folder),plan=True)
    assert combo['requested']==39 and combo['encode_intervals']==[[4105,4354],[4355,4604]]
    # A changed background, soundtrack, reference or unbounded camera move must
    # not silently fall through to a cached cut. Damage only our temporary copy.
    rejects=[]
    for f in ['kit/assets/grid.blend', p.data['mix'], 'review-inputs/'+REFERENCE, 'arrow_tips.py',
              'unit4-build/controls.json','review-inputs/picture.framehash']:
        t=folder/f
        if f.endswith('controls.json'):write(t,{**load(t),'camera_pitch':19})
        else:
            with t.open('r+b') as stream:
                b=stream.read(1);stream.seek(0);stream.write(bytes([b[0]^1]))
        try:run(Production(folder),plan=True)
        except ValueError:rejects.append(f)
        else:raise AssertionError(f+' incorrectly reused')
        shutil.copyfile(ROOT/f,t)
    return dict(planned_full_and_quick=cases,adjacent_groups=combo['encode_intervals'],rejected=rejects)

def trial(folder,k,original):
    measurements=[]
    def invoke(*args):
        start=time.monotonic()
        x=subprocess.check_output([sys.executable,'studio.py',*map(str,args)],text=True,cwd=folder)
        split=x.find('{\n')
        assert split>=0
        result=json.loads(x[split:])
        measurements.append(dict(args=args,seconds=round(time.monotonic()-start,3),result=result))
        return result
    invoke('edit',k,CASES[k],'--apply')
    plan=invoke('review-cut','--plan')
    focus=invoke('quick',k,'--plan')
    first=invoke('quick',k)
    assert first['renders']==focus['renders'] and valid(folder/first['file'])
    again=invoke('quick',k)
    assert again['sha256']==first['sha256'] and again['renders']==0
    cut=invoke('review-cut')
    assert cut['decoded']==10150 and cut['audio_packets_and_clock']
    assert cut['rendered']+first['renders']==plan['to_render']
    assert cut['encode_intervals']==plan['encode_intervals']
    visible=measure(Production(folder),k)
    assert visible['passed'],visible
    # Drop one sealed intermediate only in this temporary test project.
    # A completed review should still be usable without rendering.
    removed=next(x for x in (folder/'cache').glob('*/*/*/*.png') if x.name in cut['pose_hashes'])
    removed.unlink()
    repeat=invoke('review-cut')
    assert repeat['sha256']==cut['sha256'] and repeat['rendered']==0 and repeat['previously_verified']
    assert invoke('quick',k)['mode']=='reuse' and not removed.exists()
    invoke('restore')
    assert all(digest(folder/f)==h for f,h in original.items())
    back=invoke('review-cut')
    assert back['identical_baseline'] and back['rendered']==0 and digest(folder/'out/Joined-review.mp4')==FILM
    return dict(case=k,commands=measurements,visible=visible,exact_rollback=True)

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edit',choices=['all',*CASES])
    args=parser.parse_args()
    os.environ.pop('CHAPTER_CACHE',None)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)
        copy(path)
        results={'checks':check(path),'edited':[]}
    for k in CASES if args.edit=='all' else [args.edit] if args.edit else []:
        with tempfile.TemporaryDirectory() as scratch:
            folder=Path(scratch)
            saved=copy(folder)
            results['edited'].append(trial(folder,k,saved))
            print(k,'passed',file=sys.stderr,flush=True)
    print(json.dumps(results,indent=2))

if __name__=='__main__':main()
