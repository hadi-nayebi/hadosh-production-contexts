"""Typed changes in shot time, plus content-verified on-demand frame storage."""
import hashlib,json,os,gzip,time,math,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parent
read=lambda path:json.loads((ROOT/path).read_text())
def sha(path):
    with open(path,'rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def compact(spans):
    out=[]
    for a,b in sorted(spans):
        if not out or a>out[-1][1]+1:out.append([a,b])
        else:out[-1][1]=max(out[-1][1],b)
    return out

def validate(cfg):
    numeric=[cfg['profile']['width'],cfg.get('grid_width',1.),cfg.get('copy_scale',1.)]
    if not all(math.isfinite(x) and x>0 for x in numeric):raise ValueError('Invalid size')
    cap=cfg['caption'];offset=cap['offset_px']
    if len(offset)!=2 or not all(math.isfinite(x) for x in offset):raise ValueError('Invalid caption offset')
    if not 4152<=cap['start']<=cap['end']<=4447:raise ValueError('Outside the Destination cue')
    if 'hold' in cfg:
        a,b=cfg['hold']
        if not 1<=a<b<=11608 or not isinstance(a,int) or not isinstance(b,int):raise ValueError('Invalid exposure interval')
    if not 0<=cfg.get('retract',.6)<=1:raise ValueError('Retraction outside 0–1')
    if set(cfg)-set(read('chapter.json'))-{'rail','copy_scale','hold','retract','grid_width'}:
        raise ValueError('Unregistered control')

def sphere(scene,value):
    if value is None:return
    atlas=scene.objects['ATLAS • Concept sphere']
    curve=atlas.animation_data.action.fcurves.find('["Retract shafts"]')
    pt=next(p for p in curve.keyframe_points if p.co.x==8621)
    y=pt.co.y
    left,right=pt.handle_left.y,pt.handle_right.y
    pt.co.y=value
    pt.handle_left.y=left+value-y
    pt.handle_right.y=right+value-y
    curve.update()

def update(scene,cfg):
    """Use only on an unedited baseline loaded from disk."""
    import bpy, camera, arrows, motion, studio
    validate(cfg)
    changes={}
    if cfg['profile']['width']!=1:
        registry=studio.read('registry')
        art={k:bpy.data.meshes[k] for k,v in registry.items() if v['kind']=='MESH' and k in bpy.data.meshes}
        registry={k:v for k,v in registry.items() if k in art}
        width=cfg['profile']['width']
        arrows.profile(width,art,registry)
        arrows.derived(width,art,registry)
    if cfg.get('copy_scale',1.)!=1.:
        # Rebuild just the destination bearing whose transport interpolation changed.
        name='concept.house'
        model=motion.tracks(copy_scale=cfg['copy_scale'])[name]
        parts={'tip':scene.objects['arrow/'+name+'/head'],'rod':scene.objects['arrow/'+name+'/shaft']}
        data={k:o.data for k,o in parts.items()}
        # Replace only the controls. Keep identity, draw order, constraints
        # and all attached artwork on the original pair of objects.
        staging=bpy.data.collections.new('Retiming')
        arrows.draw(name,model.keys,staging,data)
        for dst,src in zip(parts.values(),list(staging.objects)):
            dst.animation_data.action=src.animation_data.action
            for path in ('scale','location','rotation_quaternion','color','hide_render','hide_viewport'):
                setattr(dst,path,getattr(src,path))
            bpy.data.objects.remove(src,do_unlink=True)
        bpy.data.collections.remove(staging)
    if cfg.get('grid_width',1.)!=1.:
        for o in scene.objects:
            m=o.modifiers.get('Grid screen width')
            if m:
                m['Socket_7']*=cfg['grid_width']
                o.update_tag()
    if cfg.get('rail'):changes=camera.apply(scene.camera,cfg['rail'])
    if not cfg['markers']:scene.timeline_markers.clear()
    studio.tune(cfg)
    sphere(scene,cfg.get('retract'))
    scene.frame_set(1)
    return changes

def plan(cfg,rail_support=None):
    validate(cfg)
    ranges={}
    if cfg['profile']['width']!=1:ranges['profile']=[[1,11608]]
    if cfg.get('grid_width',1.)!=1.:
        with gzip.open(ROOT/'art/stage.json.gz')as f:items=json.load(f)
        ranges['grid_width']=compact([w for desc in items.values() for m in desc['geometry']
                                      if m['name']=='Grid screen width' for w in desc['windows']])
    if cfg.get('retract') is not None:ranges['retract']=[[8544,8785]]
    if cfg.get('copy_scale',1.)!=1.:ranges['copy_scale']=[[4459,4700]]
    if any(cfg['caption']['offset_px']):ranges['caption']=[[cfg['caption']['start'],cfg['caption']['end']]]
    if 'hold' in cfg:ranges['hold']=[[cfg['hold'][0]+1,cfg['hold'][1]]]
    if cfg.get('rail'):ranges['rail']=compact(list(rail_support.values())) if rail_support else [[1,11608]]
    return ranges

def exposure(cfg,f):
    # An explicit, fixed-duration hold is evaluated in the renderer only.
    # It freezes all picture dependencies, without changing PCM or chapter time.
    a,b=cfg.get('hold',(0,0))
    return a if a<=f<=b else f

def picture_source():
    files=[ROOT/n for n in ['animate.py','arrows.py','build.py','studio.py','light.py','project.py','paint.cc','edits.py',
                             'camera/__init__.py','camera/edit.py','camera/path.py','camera/rail.json','camera/glass.cc','camera/glass.inc',
                             'motion/__init__.py','normal.py','families.py','families.json','context_maps.py']]
    files+=list((ROOT/'art').glob('*'))+[p for p in (ROOT/'motion').glob('*.json') if p.name not in {'exit_target.json','pilot_checks.json'}]
    return digest({str(p.relative_to(ROOT)):sha(p) for p in files if p.is_file()})

def atomic(path,raw,interrupt=False):
    tmp=path.with_name('.'+path.name+'.'+str(os.getpid())+'.pending')
    with tmp.open('wb') as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    if interrupt:raise InterruptedError('Interrupted before promotion')
    os.replace(tmp,path)

class Cache:
    def __init__(self,root,baseline):
        self.root=Path(root)
        self.root.mkdir(parents=True,exist_ok=True)
        self.baseline=baseline
        self.hits=self.renders=0
    def key(self,cfg,plan,f):
        t=exposure(cfg,f)
        scoped={n:cfg[n] for n,s in plan.items() if n!='hold' and any(a<=t<=b for a,b in s)}
        return digest((self.baseline,t,scoped))
    def obtain(self,cfg,plan,f,raster,*,fault=False):
        from project import png
        key=self.key(cfg,plan,f)
        path=self.root/(key+'.png')
        meta=path.with_suffix('.receipt')
        if meta.exists() and path.exists():
            record=json.loads(meta.read_text())
            if record.get('key')==key and record.get('png')==sha(path):
                self.hits+=1
                return record
        rgb=raster(exposure(cfg,f))
        self.renders+=1
        data=png(rgb)
        record=dict(key=key,picture=f,source=exposure(cfg,f),png=hashlib.sha256(data).hexdigest(),
                    rgb=hashlib.sha256(rgb).hexdigest())
        atomic(path,data,fault)
        atomic(meta,json.dumps(record).encode())
        return record
