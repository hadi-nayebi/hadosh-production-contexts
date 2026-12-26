"""Resumable Cycles draft. Never use a still from a different scene by filename alone."""
import bpy,os,sys,pathlib,time,json,hashlib,struct
base=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(base/'kit'))
import eval_state
unit,a,b,step=map(int,sys.argv[sys.argv.index('--')+1:][:4])
dst=base/'frames'/('%02d'%unit)
dst.mkdir(exist_ok=True,parents=True)
sc=bpy.context.scene;r=sc.render;c=sc.cycles
r.use_persistent_data=True;r.threads_mode='FIXED';r.threads=int(os.getenv('THREADS','8'));r.use_sequencer=False
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';r.image_settings.compression=20
r.resolution_percentage=int(os.getenv('SIZE','75'));c.samples=int(os.getenv('SAMPLES','4'))
c.use_denoising=False;r.use_border=False
assert r.engine=='CYCLES' and r.resolution_x==1280 and r.resolution_y==720
assert not [l.name for l in bpy.data.libraries if l.is_missing]
assert not [o.name for o in sc.objects if o.is_missing]
scene_sha=hashlib.sha256(pathlib.Path(bpy.data.filepath).read_bytes()).hexdigest()
cache=dst/'identities.json'
identities=json.loads(cache.read_text()) if cache.exists() else {}
time_dependent=c.use_animated_seed or any(n.type=='INPUT_SCENE_TIME' for g in bpy.data.node_groups for n in g.nodes)
def verify(p):
    if not p.is_file():return False
    data=p.read_bytes()
    return len(data)>200 and data[-8:-4]==b'IEND' and struct.unpack('>II',data[16:24])==(1280*r.resolution_percentage//100,720*r.resolution_percentage//100)
def save():
    q=cache.with_suffix('.part')
    q.write_text(json.dumps(identities,sort_keys=True,indent=1))
    os.replace(q,cache)
prev={}; nt=0;t=time.monotonic()
print('DRAFT',scene_sha,unit,a,b,step,r.resolution_percentage,c.samples,time_dependent,flush=True)
for f in range(a,b+1,step):
    dest=dst/('%05d.png'%f)
    sc.frame_set(f)
    sig=eval_state.frame_signature(sc,f,set_frame=False) if not time_dependent else str(f)
    key=f'{scene_sha}:{r.resolution_percentage}:{c.samples}:{sig}'
    if verify(dest):
        assert identities.get(str(f))==key,('Existing frame was made from another scene. Archive it or confirm its origin.',f)
    elif key in prev:
        os.link(prev[key],dest)
    else:
        r.filepath=str(dst/'writing.png')
        bpy.ops.render.render(write_still=True)
        assert verify(pathlib.Path(r.filepath))
        identities[str(f)]=key
        save()
        os.replace(r.filepath,dest)
        nt+=1
    prev[key]=dest
    if str(f) not in identities:
        identities[str(f)]=key
        save()
    print('POSE',f,nt,round(time.monotonic()-t,2),flush=True)
print('DRAFT done',unit,nt,round(time.monotonic()-t,2))
