# Re-expose Unit 4 v2 photo B040 the same way opening/exposure.py does (last clear frame before shutter = peak-4),
# with v2 peak read from the scene (viewfinder 'B040' last full frame). Packs into the existing 'B040 | Photograph'.
import sys,os,bpy,hashlib
from pathlib import Path
OP=Path('/home/hatch/workspace/projects/section-zero-blender/unit4-ravi-v2/work/project/opening')
sys.path.insert(0,str(OP))
import fast,focus
s=bpy.context.scene
assert s['unit']==4
vf=bpy.data.objects['B040']
keys=[k.co for fc in vf.animation_data.action.fcurves if fc.data_path=='scale' and fc.array_index==0 for k in fc.keyframe_points]
peak=int(max(k[0] for k in keys if k[1]>0.5))   # 701: last frame viewfinder is full = shutter peak
frame=peak-4
cache=Path(os.environ['CACHE'])/'u4'
dest=Path(os.environ['DEST'])
s.frame_set(frame)
actors=[ob for ob in s.objects if ob.get('lesson')==4 and not ob.get('background') and not ob.get('photo_surface')]
r=fast.Renderer(s,actors,focus.plate(cache/'cam0097.png'))
r.render(str(dest)); r.close()
image=bpy.data.images.load(str(dest),check_existing=False)
image.pack()
mat=bpy.data.materials['B040 | Photograph']
node=mat.node_tree.nodes['Exposure']
old=node.image
image.name='B040 | Full exposure v2'
image.filepath='//photos/B040-exposure-v2.png'
assert image.packed_file.data==dest.read_bytes()
node.image=image
if not old.users: bpy.data.images.remove(old)
mat['capture_frame']=frame
mat['capture_sha256']=hashlib.sha256(image.packed_file.data).hexdigest()
print('EXPOSED',4,'peak',peak,'frame',frame,mat['capture_sha256'],'actors',len(actors))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUTBLEND'],compress=True,copy=True)
print('SAVED',os.environ['OUTBLEND'])
