"""Blender process boundary. Only verified planning data may request a pose."""
import sys, os, json, math, time, importlib
from pathlib import Path
import bpy
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT),str(ROOT/'kit')]
from timeline import Production, load, write, seal, digest
job=load(sys.argv[sys.argv.index('--')+1])
book=Production(job['root'])
if '.'.join(map(str,bpy.app.version))!=book.data['toolchain']['blender']:
    raise RuntimeError('Wrong Blender version for this render profile')
bpy.context.preferences.filepaths.save_version=0

def check_assets(s):
    missing=[obj.name for obj in s.objects if obj.is_missing or getattr(obj.data,'is_missing',False)]
    if missing:raise ValueError('Missing scene objects '+str(missing[:4]))
    for block in list(bpy.data.libraries)+list(bpy.data.fonts)+list(bpy.data.images)+list(bpy.data.sounds):
        if not block.users or not block.filepath or block.filepath=='<builtin>' or getattr(block,'packed_file',None):continue
        file=Path(bpy.path.abspath(block.filepath,library=block.library)).resolve()
        if not file.is_relative_to(book.root) or not file.is_file() or block.is_missing:
            raise ValueError('Missing or external reference '+str(file))
def save(path):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name('.'+path.stem+'.part.blend')
    for block in (*bpy.data.libraries,*bpy.data.sounds,*bpy.data.fonts,*bpy.data.images):
        if block.library or not block.filepath or block.filepath=='<builtin>' or getattr(block,'packed_file',None):continue
        absolute=Path(bpy.path.abspath(block.filepath)).resolve()
        if absolute.is_file():block.filepath='//'+os.path.relpath(absolute,path.parent)
    if bpy.ops.wm.save_as_mainfile(filepath=str(tmp),compress=True,relative_remap=False)!= {'FINISHED'}:
        raise RuntimeError('Blender save failed')
    os.replace(tmp,path)
def make(i,u):
    controls=book.controls(i)
    path=book.root/job['path']
    path.parent.mkdir(parents=True,exist_ok=True)
    if u['operations']=='opening':
        import opening
        scene=opening.generate(i,base=job['base'],controls=controls)
    else:
        module=importlib.import_module(u['operations'])
        exposure=Path(job['exposure']) if job.get('exposure') else None
        scene=module.generate(path,controls=controls,exposure=exposure)
        scene=bpy.context.scene if scene is None else scene
    if scene!=bpy.context.scene or scene.frame_end!=u['frames'] or scene.frame_start!=1 or not scene.camera:
        raise RuntimeError('Generation produced a different scene or clock')
    scene['Chapter unit']=i
    scene['Chapter inputs']=job['signature']
    for r in book.rules.values():
        if r['unit']==i and not (job['base'] and set(r['influence'])=={'strip'}):
            name=r['key']
            scene['Edit • '+name]=controls[name]
            scene.id_properties_ui('Edit • '+name).update(min=r['min'],max=r['max'],description=r['name'])
    scene['Chapter controls']=json.dumps(controls,sort_keys=True)
    scene.frame_set(1)
    check_assets(scene)
    save(path)
    print('GENERATED',i,path.name,len(scene.objects),flush=True)
def render(i,u):
    s=bpy.context.scene
    check_assets(s)
    if s.get('Chapter inputs')!=job['signature']:raise RuntimeError('Stale scene')
    r=s.render
    r.use_sequencer=False
    r.use_border=False
    r.use_crop_to_border=False
    r.image_settings.file_format='PNG'
    r.image_settings.color_depth='8'
    r.image_settings.color_mode='RGBA'
    r.resolution_percentage=100
    r.threads_mode='FIXED'
    r.threads=job['threads']
    r.use_persistent_data=False
    r.use_overwrite=True
    r.use_placeholder=False
    if job['layer']=='strip':
        import size_r5
        size_r5.border(s)
        wh=(832,72)
    elif u['profile']=='map':
        r.resolution_percentage=75
        r.image_settings.color_mode='RGB'
        r.image_settings.compression=30
        s.cycles.samples=4
        s.cycles.use_denoising=False
        wh=(960,540)
    else:
        wh=tuple(book.data['dimensions'])
        if u['profile'].startswith('gen'):
            import render_preset
            render_preset.apply(s,threads=job['threads'])
    for f,file in job['tasks']:
        t=time.monotonic()
        path=Path(file)
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix('.part.png')
        s.frame_set(f)
        r.filepath=str(tmp)
        if bpy.ops.render.render(write_still=True)!={'FINISHED'}:raise RuntimeError(f'Render failed at {f}')
        with open(tmp,'rb') as stream:
            header=stream.read(24)
            if (int.from_bytes(header[16:20],'big'),int.from_bytes(header[20:24],'big'))!=wh:
                raise ValueError('Invalid render resolution')
            stream.seek(-8,2)
            if stream.read(4)!=b'IEND': raise ValueError('Interrupted pose')
        os.replace(tmp,path)
        seal(path)
        print('POSE',i,job['layer'],f,round(time.monotonic()-t,4),flush=True)
def verify_scene(i,u):
    sc=bpy.context.scene
    check_assets(sc)
    if sc['Chapter inputs']!=job['signature'] or sc.frame_end!=u['frames'] or sc.frame_start!=1:
        raise RuntimeError('Scene revision or clock mismatch')
    if not sc.camera or sc.render.fps/sc.render.fps_base!=book.fps:raise RuntimeError('Invalid camera or FPS')
    points={1,u['frames']}
    for rule in book.rules.values():
        if rule['unit']==i:points.update(rule['check'])
    for f in sorted(points):
        sc.frame_set(f)
        if not all(math.isfinite(c) for row in sc.camera.matrix_world for c in row):raise ValueError('Invalid camera')
    print('REOPENED',i,len(sc.objects),sorted(points),flush=True)
def capture(i,u):
    s=bpy.context.scene
    old=json.loads(s['Chapter controls'])
    if s.get('Chapter unit')!=i or old!=book.controls(i):raise ValueError('File is based on another revision')
    values={k:s.get('Edit • '+k,old[k]) for k in old}
    write(job['dest'],dict(unit=i,source=old,values=values))
if job['mode'] in ('master','verify_master'):
    import editor
    if job['mode']=='master':
        editor.create(book,job)
        save(book.root/'Chapter-1.blend')
    else:
        editor.check(book,job)
else:
    i=job['unit']
    {'scene':make,'render':render,'check':verify_scene,'capture':capture}[job['mode']](i,book.units[i])
