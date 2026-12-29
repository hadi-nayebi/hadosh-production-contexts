"""Read-only checks plus temporary copies. Run after extracting the private inputs."""
from pathlib import Path
import csv, json, shutil, sys, tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import Production, ROOT, load, write, valid, seal, digest
from studio import lookup, control_change
from engine import scene_id, pending
from latency import compare

def check():
    trial = dict(stage='preview', window='(7040, 7189)', renders=0, media_work=[])
    # A previously encoded file, a fresh mux, a re-encode and legacy observations
    # must never inform the same forecast. Failed attempts are excluded.
    rows = [dict(trial, seconds=x) for x in (30, 6, 5, 4, 3, 2, 1)]
    rows.extend([dict(trial, seconds=20, media_work=['encode-3','mux']),
                 dict(trial, seconds=7, media_work=['mux']),
                 dict(trial, seconds=99, status=1),
                 dict(stage='preview',window=trial['window'],renders=0,seconds=10)])
    groups = {item['group'][3]: item for item in compare(rows)}
    assert set(groups)=={'reuse','encode-3,mux','mux','unclassified'}
    warm=groups['reuse']
    assert (warm['observations'], warm['previous_estimate_s'], warm['measured_s'],
            warm['error_percent'], warm['next_estimate_s']) == (7,4,1,-75.0,3)
    job=dict(stage='joined-review',mode='print',renders=14,seconds=10)
    groups=compare([dict(job,profile=[[3,'picture',14,t,scene,photo]]) for t,scene,photo in
                    [(3,'ready',False),(8,'ready',False),(8,'generate',False),(8,'generate',True)]])
    assert len(groups)==4
    p=Production()
    if (ROOT/'inputs/spoken.json').exists():
        line=lookup(p,'choose the numbers')[0]
        assert line['joined']==2806 and line['speech_window'][1]<2932
        edit=line['edit_focus']['size']
        assert edit['joined_window']==(3214,3363) and edit['command']=='python3 studio.py quick size'
    for value in (True,False,None,float('nan'),float('inf'),'0.1'):
        try:control_change(p,3,{'hold_shift':value},'capture',False)
        except ValueError as e:assert 'finite' in str(e)
        else:raise AssertionError('Invalid capture accepted')
    for unit,k,x in [(1,'sign_lift',1e-9),(2,'size',1.6000000000000003),(4,'arc_top',294.00000000000006)]:
        try:control_change(p,unit,{k:x},'test',False)
        except ValueError as e:assert 'precision' in str(e)
        else:raise AssertionError('Sub-precision change scheduled work')
    assert p.length==10150 and p.spf*p.length==16240000
    assert p.offset=={1:0,2:1356,3:4104,4:8188}
    for f in range(1,p.length+1):
        u,n=p.at(f)
        assert n+p.offset[u]==f
        m,rest=divmod(f-1,1800)
        assert p.frame(f'{m}:{rest//30}:{rest%30}')==f
    assert lookup(p,'05:25:13')['local']==1576 and lookup(p,'1576',4)['joined']==9764
    assert lookup(p,'B016')[0]['value']==1.60
    for query,when,expected in [('dolly',1381,['out/02.blend','out/02-base.blend']),
                                ('size',3289,['out/02.blend']),
                                ('print',7115,['out/03.blend','out/B033.png'])]:
        assert lookup(p,query)[0]['dependencies']==expected
        assert lookup(p,str(when))['controls'][0]['dependencies']==expected
    assert any(x['cue']=='B016' and x['local']==1450 for x in p.cues)
    with (ROOT/'inputs/Flight-index.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==20
    assert [int(x['Joined contact']) for x in rows if x['Source']=='CRT']==[4159,8234,9791]
    for row in rows:
        for key in ('cue','takeoff','apex','contact'):
            assert p.offset[int(row['Unit'])]+int(row['Unit '+key])==int(row['Joined '+key])
        assert p.frame(row['Contact MM:SS:FF'])==int(row['Joined contact'])
    assert [len(list(p.tasks(i,p.controls(i)))) for i in p.units]==[1356,1446,1587,1337]
    assert (p.schedule(3,p.controls(3))[2963],p.schedule(4,p.controls(4))[696])==(2961,696)
    cases={'sign':(.05,'picture',20,986,1005),'dolly':(.535,'picture',3,1379,1384),
           'size':(1.75,'strip',72,2932,3811),'galleon':(48.,'picture',38,4285,4322),
           'print':(.1,'picture',14,7085,7154),'hold':(.1,'picture',1,4507,4507),
           'question':(286.,'picture',34,9757,9790)}
    for name,(value,layer,count,a,b) in cases.items():
        r=p.rules[name];i=r['unit']; before=p.controls(i); after={**before,r['key']:value}
        change=p.change(i,before,after)
        assert change['exposure']==(name=='print') and list(change['layers'])==[layer]
        x=change['layers'][layer]
        assert (x['pose_count'],x['joined'])==(count,[[a,b]]), (name,x)
        if name=='hold':
            assert p.schedule(i,after)[400:405]==[401,401,403,401,401]
            assert p.schedule(i,before)[400:405]==[401]*5
        if i==2:
            old=p.controls
            p.controls=lambda n:after
            v=scene_id(p,2,True)
            p.controls=old
            assert (scene_id(p,2,True)==v)==(name=='size')
        print(name,count,layer,a,b,flush=True)
    with tempfile.TemporaryDirectory() as d:
        root=Path(d)
        # Copy only registered inputs so hidden dependencies cannot fill gaps.
        files={'chapter.json','inputs/assets.json','inputs/cues.json'}
        for i,u in p.units.items():
            files.update(p.inventory(i));files.add(u['controls'])
        for f in files:
            (root/f).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/f,root/f)
        def changed():
            q=Production(root)
            return [i for i in p.units if q.signature(i)!=p.signature(i)]
        assert not changed()
        encoder=root/'kit/encode.py'
        with encoder.open('ab') as f:f.write(b'\n# disposable encoding tweak')
        assert not changed()
        for i in (3,4):
            assert Production(root).exposure_key(i,p.controls(i))==p.exposure_key(i,p.controls(i))
        shutil.copyfile(ROOT/'kit/encode.py',encoder)
        for file,users in [('arrow_tips.py',[3,4]), ('kit/assets/grid.blend',[3,4]),('kit/workshop_set.blend',[1,2,3,4]),
                           ('unit1-build/spec/anim.json',[1]),('unit3-build/assets/u3_props.blend',[3,4])]:
            # Digest test only. A real shared property edit is a separate render trial.
            target=root/file
            with target.open('ab') as f:f.write(b'probe')
            probe=Production(root)
            assert changed()==users,file
            if file=='arrow_tips.py':
                for j in (3,4):
                    assert probe.exposure_key(j,p.controls(j))!=p.exposure_key(j,p.controls(j))
            shutil.copyfile(ROOT/file,target)
            assert not changed()
        p.cache=root/'cache'
        first,second=list(p.tasks(1,p.controls(1),[1,2]))
        a=first[-1];b=second[-1];a.parent.mkdir(exist_ok=True,parents=True)
        b.parent.mkdir(exist_ok=True,parents=True)
        a.write_bytes(b'valid');seal(a);assert valid(a)
        assert len(pending(p,[1],(1,2))[1][(1,'picture')])==1
        # A partially completed worker must report only sealed results even
        # if a process returns success despite one missing picture.
        from unittest.mock import patch
        from engine import blender
        import io, contextlib
        q=Production(root)
        for code in (-9,0):
            with patch('engine.subprocess.run') as run,contextlib.redirect_stdout(io.StringIO()):
                run.return_value.returncode=code
                try:blender(q,'render',1,tasks=[(1,str(a)),(2,str(b))],layer='picture',threads=2)
                except RuntimeError as e:assert 'Verified 1 of 2' in str(e)
                else:raise AssertionError('Partial batch accepted')
            row=json.loads((q.out/'times.jsonl').read_text().splitlines()[-1])
            assert row['status']!=0 and row['count']==1 and row['frames']==[[1,1]] and row['remaining']==1
        a.write_bytes(b'stale');assert not valid(a)
        b.write_bytes(b'');assert not valid(b)
        assert len(pending(p,[1],(1,2))[1][(1,'picture')])==2
    print('PASS clocks, 20 flights, 7 local edits, photo consumers, asset scopes, stale and interrupted work')
if __name__=='__main__':
    if not __debug__:sys.exit('Assertions required')
    check()
