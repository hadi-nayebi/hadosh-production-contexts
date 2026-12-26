"""Capture and bind the clean B040 photograph at 697 in the generated Unit 4.

Run from the production root:
bash filmwork/blenderjob unit4-build/Picture-04-GEN.blend -P expose04.py
No extra render is needed when the saved scene already contains this exposure.
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import bpy

base = Path(__file__).resolve().parent
sys.path.insert(0,str(base/'kit'))
import print04

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def capture(sc, dst):
    r,c = sc.render,sc.cycles
    assert r.engine=='CYCLES' and (r.resolution_x,r.resolution_y)==(1280,720)
    assert not any(lib.is_missing for lib in bpy.data.libraries)
    assert not any(ob.is_missing for ob in sc.objects)
    assert not dst.exists()
    before = sc.frame_current
    sc.frame_set(print04.FRAME)
    # The shutter blades are still outside the image. Remove the finder, its
    # enamel badge and the blades from ray visibility for this one exposure.
    overrides = [(r,dict(threads_mode='FIXED',threads=8,use_sequencer=False,
                          resolution_percentage=100,filepath=str(dst),use_border=False)),
                 (c,dict(samples=8,use_adaptive_sampling=False,use_denoising=False)),
                 (r.image_settings,dict(file_format='PNG',color_mode='RGB',color_depth='8'))]
    overrides += [(layer,dict(samples=0)) for layer in sc.view_layers if layer.use]
    overrides += [(sc.objects[n],dict(visible_camera=False, visible_shadow=False))
                  for n in (*print04.FINDER,*print04.BLADES,*print04.PAPER)]
    if sc.use_nodes and sc.node_tree:
        overrides += [(n,dict(mute=True)) for n in sc.node_tree.nodes if n.type=='OUTPUT_FILE']
    original = [(obj,{k:getattr(obj,k) for k in values}) for obj,values in overrides]
    try:
        for obj,values in overrides:
            for k,v in values.items(): setattr(obj,k,v)
        bpy.context.view_layer.update()
        assert all(not sc.objects[n].visible_camera for n in (*print04.FINDER,*print04.BLADES))
        assert sc.frame_current == print04.FRAME
        assert bpy.ops.render.render(write_still=True)=={'FINISHED'}
        assert dst.is_file() and dst.read_bytes()[-8:-4]==b'IEND'
    finally:
        for obj,values in original:
            for k,v in values.items(): setattr(obj,k,v)
        sc.frame_set(before)


def main():
    scene_path = Path(bpy.data.filepath).resolve()
    assert scene_path.name=='Picture-04-GEN.blend' and scene_path.parent==base/'unit4-build'
    out = scene_path.with_name('B040-exposure.png')
    tmp = scene_path.with_name('B040-exposure.part.png')
    receipt = out.with_suffix('.json')
    sc = bpy.context.scene
    assert sc.get('B040 shutter frame') == print04.FRAME, 'Run print04.apply before saving the unit'
    if sc.get('unit4_exposure'):
        print('B040 already packed',print04.verify(sc,exposure=out),digest(out),flush=True)
        return
    source_sha = digest(scene_path)
    if out.exists() or receipt.exists():
        proof = json.loads(receipt.read_text())
        assert proof['input_scene_sha256']==source_sha and proof['frame']==print04.FRAME
        assert proof['png_sha256']==digest(out if out.exists() else tmp)
    else:
        proof = print04.verify(sc)
        proof.update(input_scene_sha256=source_sha,samples=8,size=[1280,720])
        capture(sc,tmp)
        proof.update(png_sha256=digest(tmp))
        receipt.write_text(json.dumps(proof,indent=2)+'\n')
    if not out.exists(): os.replace(tmp,out)
    print04.bind(sc,out)
    print04.verify(sc,dense=False,exposure=out)
    sc.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    assert digest(scene_path)==source_sha
    assert bpy.ops.wm.save_as_mainfile(filepath=str(scene_path),compress=True,
                                       relative_remap=True)=={'FINISHED'}
    bpy.ops.wm.open_mainfile(filepath=str(scene_path),load_ui=False,use_scripts=False)
    result = print04.verify(bpy.context.scene,dense=False,exposure=out)
    print('B040 verified after reload',result,digest(out),flush=True)

if __name__=='__main__':
    main()
