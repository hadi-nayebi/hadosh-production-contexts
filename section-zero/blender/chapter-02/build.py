"""blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P build.py"""
import bpy,os,sys,time,json,argparse
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import studio, camera, arrows, light, sound, edits

def build(cfg, path):
    edits.validate(cfg)
    start=time.perf_counter()
    def log(msg):
        print('BUILD %.2fs'%(time.perf_counter()-start),msg,flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name=cfg['title']
    s.frame_start=1;s.frame_end=cfg['frames'];s.render.fps=cfg['fps']
    s.render.resolution_x=cfg['width'];s.render.resolution_y=cfg['height'];s.render.resolution_percentage=100
    def group(n):
        c=bpy.data.collections.get(n)
        if c is None:
            c=bpy.data.collections.new(n)
            s.collection.children.link(c)
        return c
    camera.build(s,edits=cfg.get('rail',[]))
    log('optics')
    art,registry=studio.load(s)
    log('drawings')
    meshes=arrows.profile(cfg['profile']['width'],art,registry)
    arrows.derived(cfg['profile']['width'],art,registry)
    arrows.build(group('Bearings'),meshes,cfg)
    log('bearings')
    studio.build(s,art,cfg,group)
    edits.sphere(s,cfg.get('retract'))
    log('performance')
    light.build(s,group('Origin grid'))
    sound.build(s,blend_path=str(path),markers=cfg['markers'])
    s.frame_set(1)
    assert len(bpy.data.scenes)==len(bpy.data.cameras)==1
    for lib in list(bpy.data.libraries):
        print("LIB", lib.name,lib.users,len(lib.users_id))
        if not lib.users_id:bpy.data.libraries.remove(lib)
    assert not bpy.data.libraries
    log('controls')
    temp=path.with_name('.building-'+path.name)
    bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=False)
    os.replace(temp,path)
    log('saved %s objects %s bytes'%(len(s.objects),path.stat().st_size))

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--settings',type=Path,default=ROOT/'chapter.json')
    cli.add_argument('--out',type=Path,default=ROOT/'Chapter-2.blend')
    args=cli.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if args.out.exists():
        raise FileExistsError('Preserve existing Blender edits. Supply --out with a fresh filename.')
    build(json.loads(args.settings.read_text()),args.out.resolve())
