"""Explicit warm R5 edit audit only. No inputs from this test go into a clean build.

Run in an independently generated copy with just the B033 edit applied. Supply a
verified workshop replay tree and independent reference folder. Report H.264 spill.
"""
from pathlib import Path
import sys,json,argparse,time,tempfile,hashlib,subprocess
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import media
from timeline import Production, ROOT, digest, load, write, runs, valid
from acceptance import span_hashes
from engine import execute

def main(replay,ref,out):
    p=Production()
    assert p.controls(3)['print_shift']==.1
    assert all(p.controls(v['unit'])[v['key']]==v['default'] for k,v in p.rules.items() if k!='print')
    assert digest(ref/'poses.json')=='11c31b75918a285315274615b7e9898f8055de135bbbbc2e50f5b8f64aa9586d'
    assert digest(ref/'picture.framehash')=='c84d5e378bffa00dcab4a9659230855e36c706f724e5cf1e68d3b2d6033849c4'
    source=replay/'replay-r5/Direction-Units-01-04-R5.mp4'
    master=replay/'audio-work/Opening-picture.mp4'
    third=replay/'filmwork/export/Picture-03-R5.mp4'
    fourth=replay/'filmwork/export/Picture-04-R5.mp4'
    assert digest(master)=='6249acffca28676146dcecf9e402e4ecb482b58f81ac42fbc0bac1ad7406e80f'
    assert digest(third)=='b08e75a62a305921fa5b43e63fcaf00ff3e4ea1829f4416f4d9236aeca49c5d7'
    assert digest(ref/'verify_picture.py')=='bcc65ad39813478416654fcc463bc840907c39fdaa0bdd6f7b1575e930a44797'
    if digest(source)!='3b863ffd991ef39dfe863a0d825605bc072f6cb4d57d6c60b28cb0b831397647':
        assert digest(ref/'baseline.json')=='9ac86a1edffd2bc372d6c8979ed80f9224eb1fab3405681c30be69aa7c3580f9'
        subprocess.run([sys.executable,'-I',str(ref/'verify_picture.py'),str(source)],check=True)
    out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    plan=execute(p,[3],(7080,7329))
    hashes=load(ref/'poses.json')['3']['pose_to_rgb24_sha256']
    affected=[]
    for _,pose,path in p.tasks(3,p.controls(3),range(2976,3226)):
        assert valid(path)
        with Image.open(path) as frame:h=hashlib.sha256(frame.convert('RGB').tobytes()).hexdigest()
        if h!=hashes[str(pose)]:affected.append(pose)
    assert affected==list(range(2981,3047,5)),affected
    fresh=media.segment(p,3,2976,3225)
    assert plan['requested']==50
    movie=out/'Audit-only.mp4'
    with tempfile.TemporaryDirectory(dir=out) as d:
        a=Path(d)/'a.mp4'; b=Path(d)/'b.mp4'
        for path,offset,n in [(a,0,2975),(b,3225,859)]:
            media.ff('-ss',f'{offset/30:.9f}','-i',third,'-map','0:v:0','-frames:v',n,'-an','-c:v','copy',*media.MUX,path)
        media.merge(p,[master,a,fresh,b,fourth],[4104,2975,250,859,1962],movie,p.root/p.data['aac'],full=True)
    t=time.monotonic()-start
    assert media.audio_hash(source)==media.audio_hash(movie) and media.audio_clock(source)==media.audio_clock(movie)
    locked=media.vcl(source); edited=media.vcl(movie)
    coded=[k for k,(a,b) in enumerate(zip(locked,edited,strict=True),1) if a!=b]
    assert coded and min(coded)>=7080 and max(coded)<=7329 and len(edited)==10150
    ref_hash=[l.rsplit(b',',1)[1].strip() for l in (ref/'picture.framehash').read_bytes().splitlines() if not l.startswith(b'#')]
    changed=[k for k,(a,b) in enumerate(zip(ref_hash,span_hashes(movie),strict=True),1) if a!=b]
    assert changed and min(changed)>=7080 and max(changed)<=7329 and any(7085<=v<=7154 for v in changed)
    report=dict(scope='Explicit warm edit proof. R5 supplies only unchanged outer intervals. No clean full-film claim.',
                seconds_before_compare=round(t,3),total_seconds=round(time.monotonic()-start,3),
                generated_unit3_poses=50,changed_poses=affected,affected_frames=[7085,7154],codec_range=[7080,7329],
                changed_coded=runs(coded),decoded_frames=10150,changed_decoded=runs(changed),decoded_count=len(changed),
                same_aac_and_clock=True,sha256=digest(movie),source=digest(source))
    write(out/'report.json',report)
    print(json.dumps(report))
if __name__=='__main__':
    if not __debug__:sys.exit('Assertions required')
    par=argparse.ArgumentParser()
    for name in ['replay','reference','output']:par.add_argument(name,type=Path)
    args=par.parse_args()
    main(args.replay.resolve(),args.reference.resolve(),args.output.resolve())
