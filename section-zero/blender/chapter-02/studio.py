"""Read only drawing assets. All objects, controls and relationships are built here."""
from pathlib import Path
import gzip,json
import bpy
from animate import channel,visible
ROOT=Path(__file__).resolve().parent/'art'

def read(key):
    with gzip.open(ROOT/(key+'.json.gz'),'rt',encoding='utf-8') as f:
        return json.load(f)

def load(scene):
    with bpy.data.libraries.load(str(ROOT/'grid.blend'),link=False) as (a,t):
        t.collections=['GridAsset']
        t.materials=['GridAsset | emission','GridZ | ruler']
        t.node_groups=['GridAsset | screen width','SZ Screen Dash']
    with bpy.data.libraries.load(str(ROOT/'Studio.blend'),link=False) as (a,t):
        assert not a.objects and not a.scenes and not a.actions and not a.cameras
        t.meshes=a.meshes
        t.curves=a.curves
        t.materials=a.materials
        t.worlds=a.worlds
    scene.world=t.worlds[0]
    studio={d.name:d for d in t.meshes+t.curves}
    registry=read('registry')
    for k,d in studio.items():
        for m in registry[k]['materials']:
            d.materials.append(bpy.data.materials[m] if m else None)
        if 'palette' in registry[k]:
            d.polygons.foreach_set('material_index',registry[k]['palette'])
    return studio,registry

def build(scene,studio,controls,group):
    stage,look,phrases=map(read,['stage','look','phrases'])
    camera=scene.camera
    adapter=bpy.data.objects.new('Optical register',None)
    adapter.parent=camera
    adapter.scale=(1.023,)*3
    group('Controls').objects.link(adapter)
    def resolve(v):
        if not isinstance(v,dict):return v
        kind,n=v['resource'],v['name']
        if n=='@camera':return camera
        return {'Object':bpy.data.objects,'Material':bpy.data.materials,'Collection':bpy.data.collections}[kind][n]
    def animate(owner,channels):
        for name,ref in channels.items():
            path,idx=name.rsplit('#',1)
            channel(owner,path,int(idx),phrases[ref])
    def drive(owner,drivers):
        for path,idx,kind,expr,variables in drivers:
            try:
                f=owner.driver_add(path,idx)
            except (TypeError,RuntimeError):
                f=owner.driver_add(path)
            d=f.driver;d.type=kind
            for label,typ,targets in variables:
                v=d.variables.new();v.name=label;v.type=typ
                for target,(what,n,dp,trans,space,rotation) in zip(v.targets,targets):
                    if typ=='SINGLE_PROP':target.id_type=what
                    target.id=camera.data if what=='CAMERA' else camera if n=='@camera' else bpy.data.objects[n]
                    if typ=='SINGLE_PROP':target.data_path=dp
                    elif typ=='TRANSFORMS':
                        target.transform_type=trans;target.transform_space=space;target.rotation_mode=rotation
            if kind=='SCRIPTED':d.expression=expr
    def attach(d,action):
        if action:
            animate(d,action['animation'])
            drive(d,action['drivers'])
    for n,a in stage.items():
        o=bpy.data.objects.new(n,studio.get(a['asset']))
        assert o.name==n,n
        group(a['layer']).objects.link(o)
        for k,v in a['bind'].items():setattr(o,k,v)
        for k,v in a['props'].items():o[k]=v
        if a['kind']=='EMPTY':
            o.empty_display_size=.002
        else:
            visible(o,a['windows'])
        if 'ink' in a:
            o.material_slots[0].link='OBJECT'
            o.material_slots[0].material=bpy.data.materials[a['ink']]
        if a['asset']:o['design']=a['asset']
    for n,a in stage.items():
        o=bpy.data.objects[n]
        if a["parent"]:o.parent=camera if a['parent']=='@camera' else bpy.data.objects[a['parent']]
        for setup in a['constraints']:
            c=o.constraints.new(setup['kind'])
            for k,v in setup.items():
                if k!='kind':setattr(c,k,resolve(v))
        for setup in a['geometry']:
            m=o.modifiers.new(setup['name'],'NODES')
            m.node_group=bpy.data.node_groups[setup['group']]
            for k,v in setup['sockets'].items():
                v=resolve(v)
                if k=='Socket_7' and m.name=='Grid screen width':v*=controls.get('grid_width',1.)
                m[k]=v
        animate(o,a['motion'])
        drive(o,a['drivers'])
    for n,d in look['materials'].items():attach(bpy.data.materials[n].node_tree,d)
    for k,(data,keys) in look['data'].items():
        attach(studio[k],data)
        attach(studio[k].shape_keys,keys)
    attach(scene.world.node_tree,look['world'])
    tune(controls)

def tune(controls):
    edit=controls['caption']
    # The 80 mm typographic plane follows focal length. Its pitch is exactly
    # 36 mm * (80/35) / 1280 per displayed pixel independent of lens.
    for idx,delta in enumerate(edit['offset_px']):
        if delta:
            obj=bpy.data.objects['Lettering | Destination']
            a,b=edit['start'],edit['end']
            channel(obj,'delta_location',idx,[(a-1,0,0),(a,delta*.08*36/35/1280,0),(b+1,0,0)])
