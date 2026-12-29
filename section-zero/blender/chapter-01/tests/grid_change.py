"""One genuine shared edit with isolated reference checks. Run from the chapter directory.

Only a temporary clone is modified. Supply --reference /path/to/companion/poses.json.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from timeline import Production,ROOT,digest,valid,load

def test(ref):
    assert digest(ref)=='11c31b75918a285315274615b7e9898f8055de135bbbbc2e50f5b8f64aa9586d'
    checks=load(ref)
    source=Production()
    with tempfile.TemporaryDirectory(prefix='shared-') as tmp:
        d=Path(tmp)
        paths={'chapter.json','studio.py','engine.py','editor.py','media.py','inputs/assets.json',
               'inputs/cues.json',source.data['mix'],source.data['aac']}
        for i,u in source.units.items():paths.update(source.inventory(i));paths.add(u['controls'])
        for f in sorted(paths):
            dest=d/f;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/f,dest)
        os.environ['CHAPTER_CACHE']=str(d/'cache')
        g=d/'kit/assets/grid.blend'; original=g.read_bytes()
        signature=lambda:[Production(d).signature(i) for i in source.units]
        initial=signature()
        assert all(s==source.signature(i) for i,s in enumerate(initial,1))
        result={'consumers':[],'tests':[]}
        def render(label):
            p=Production(d)
            for i,f in [(3,2961),(4,696)]:
                t=time.monotonic()
                cmd=[sys.executable,'studio.py','--threads','2','pictures','--unit',str(i),'--range',str(f),str(f)]
                subprocess.run(cmd,cwd=d,check=True,stdout=sys.stderr)
                path=p.pose(i,p.controls(i),'picture',f)
                assert valid(path)
                with Image.open(path) as image:
                    value=hashlib.sha256(image.convert('RGB').tobytes()).hexdigest()
                exact=value==checks[str(i)]['pose_to_rgb24_sha256'][str(f)]
                result['tests'].append(dict(phase=label,unit=i,pose=f,rgb=value,R5=exact,seconds=round(time.monotonic()-t,3)))
                assert exact==(label!='modified'),result
        render('clean')
        code="""import bpy
m=bpy.data.meshes['GridAsset | lines']
a=m.attributes['wtarget']
assert len(a.data)>0
for v in a.data:v.value*=4
bpy.context.preferences.filepaths.save_version=0
assert bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)=={'FINISHED'}"""
        subprocess.run(['blender','-b','--factory-startup','--disable-autoexec','-t','2',str(g),'--python-exit-code','1',
                        '--python-expr',code],cwd=d,check=True,stdout=sys.stderr)
        assert g.read_bytes()!=original
        result['consumers']=[i for i,(x,y) in enumerate(zip(initial,signature()),1) if x!=y]
        assert result['consumers']==[3,4]
        render('modified')
        g.write_bytes(original)
        assert signature()==initial
        render('restored')
        for i in [3,4]:
            subprocess.run([sys.executable,'studio.py','scenes','--unit',str(i)],cwd=d,check=True,stdout=sys.stderr)
        return result
if __name__=='__main__':
    if not __debug__:sys.exit('Enable assertions')
    par=argparse.ArgumentParser();par.add_argument('--reference',type=Path,required=True)
    print(json.dumps(test(par.parse_args().reference),indent=2))
