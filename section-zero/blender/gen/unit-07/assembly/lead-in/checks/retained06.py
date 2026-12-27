"""Compare every pre-reveal pose with the earlier R7 scene, plus the R6 holds."""
from pathlib import Path
import bpy, hashlib, json, numpy as np

ROOT=Path(__file__).resolve().parent
sc=bpy.context.scene
for layer in sc.view_layers[0].layer_collection.children:
    layer.exclude=False
for item in sc.objects:
    for mod in item.modifiers:
        if mod.type=='NODES':
            mod.show_viewport=False
def compare(revision):
    reference=np.load(ROOT/f'retained-{revision}.npz',allow_pickle=False)
    frames=reference['frames']
    if revision=='R6':
        assert np.array_equal(frames,[*range(1,56,5),*range(411,976,5),*range(1341,1896),*range(1896,2021,5)])
    else:
        assert revision=='R7' and np.array_equal(frames,np.arange(1,2086))
    # Only the late house grid has a new descriptive name. Its rendered
    # visibility, position, opacity and orientation are compared unchanged.
    old='Origin grid | Floor area and age'
    alias={old:'Origin grid | Era and size'}
    names=[alias.get(k,k) for k in reference['names']]
    assert set(names)=={obj.name for obj in sc.objects if obj.type!='EMPTY'}
    models=[sc.objects[n] for n in names]
    expected=reference['data']
    assert expected.shape==(len(frames),len(models),25)
    maximum=np.zeros(25)
    for f,target in zip(frames,expected):
        sc.frame_set(int(f))
        actual=np.zeros_like(target)
        for i,obj in enumerate(models):
            if obj.hide_render:continue
            a=actual[i]
            a[0]=1
            a[1:17]=np.array(obj.matrix_world).ravel()
            a[17:21]=obj.color
            a[21]=obj.get('grid_alpha',0)
            a[22]=obj.get('z_weight',0)
            if obj.type=='CAMERA':
                a[21:24]=[obj.data.lens,obj.data.shift_x,obj.data.shift_y]
        diff=np.abs(target-actual)
        maximum=np.maximum(maximum,diff.max(axis=0))
        if not np.all(diff<1e-6):
            idx,field=np.unravel_index(np.argmax(diff),diff.shape)
            raise AssertionError((revision,int(f),models[idx].name,field,float(diff[idx,field])))
    return dict(reference_scene_sha256=str(reference['source']),
        pose_count=len(frames),retained_frames=1300 if revision=='R6' else len(frames),
        objects=len(models),renamed=alias,
        maximum_absolute_delta=dict(visibility=maximum[0],world_transform=maximum[1:17].max(),
                                     color=maximum[17:21].max(),grid_and_lens=maximum[21:24].max()))
doc={'test_scene_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
     'R6':compare('R6'),'R7':compare('R7')}
(ROOT/'retained-scene.json').write_text(json.dumps(doc,indent=2)+'\n')
print('Retained material verified',doc)
