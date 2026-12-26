"""Build the editable fourth unit from the two portable source revisions."""
from pathlib import Path
import bpy,sys,json,hashlib,os
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'kit'))
import join04,print04,render_preset
folder=base/'unit4-build'
start=json.loads((base/'start04.json').read_text())
for name,sha in start['sources'].items():
    assert hashlib.sha256((folder/'source'/name).read_bytes()).hexdigest()==sha
bpy.ops.wm.open_mainfile(filepath=str(folder/'source/Workshop-04-v7.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1)
s.name='04 • A third dimension'
render_preset.apply(s)
s.camera.data.dof.use_dof=True
s.render.threads_mode='AUTO';s.render.filepath='//exports/04/'
s.render.use_sequencer=False;s.render.fps_base=1.
assert all(f.filepath=='<builtin>' or (f.filepath.startswith("//") and Path(bpy.path.abspath(f.filepath)).is_file()) for f in bpy.data.fonts if f.users)
# Both original material banks stay editable. The mixer on v7 has no keys,
# no driver and a permanent factor of zero. Render its printed branch once.
m=s.node_tree.nodes['Mix'];assert m.inputs[0].default_value==0 and not m.inputs[0].is_linked
assert m.inputs[1].links[0].from_node.layer=='ViewLayer'
ad=s.node_tree.animation_data;print("MIX",ad.action if ad else None,[(c.data_path,len(c.keyframe_points),[(k.co.x,k.co.y)for k in c.keyframe_points][:30]) for c in ad.action.fcurves] if ad and ad.action else [],flush=True)
assert not ad or ((not ad.action or len(ad.action.fcurves)==0) and len(ad.drivers)==0)
s.view_layers['Under the prints'].use=False;s.render.use_compositing=False
if '--layout' not in sys.argv:
    import lift04
    lift04.apply(s,folder/'source/Picture-04-Ravi-v5-final.blend')
join04.apply(s,base,start)
join04.contrast(s)
join04.continue_arrows(s,start)
if "--layout" not in sys.argv:join04.clearance(s)
for lib in bpy.data.libraries:
    lib.filepath="//"+os.path.relpath(str(Path(bpy.path.abspath(lib.filepath)).resolve()),str(folder/"source"))
if '--layout' not in sys.argv:
    import interior04
    interior04.apply(s,folder/'assets')
photo=folder/'B040-exposure.png'
print04.apply(s,photo if photo.exists() else None)
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
out=folder/('Layout04.blend' if '--layout' in sys.argv else 'Picture-04-GEN.blend')
assert bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)=={'FINISHED'}
print('UNIT4 BUILD',out,len(s.objects))
