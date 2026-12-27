# Re-expose Unit 3 v3 photo B033 the same way opening/exposure.py does (peak-4).
# with v2 peak read from the scene (viewfinder 'B040' last full frame). Packs into the existing 'B033 | Photograph'.
import sys,os,bpy,hashlib
from pathlib import Path
OP=Path('/home/hatch/workspace/projects/section-zero-blender/unit3-ravi-v3/work/project/opening')
sys.path.insert(0,str(OP))
import fast,focus
s=bpy.context.scene
assert s['unit']==3
vf=bpy.data.objects['B033']
keys=[k.co for fc in vf.animation_data.action.fcurves if fc.data_path=='scale' and fc.array_index==0 for k in fc.keyframe_points]
peak=int(max(k[0] for k in keys if k[1]>0.5))   # 701: last frame viewfinder is full = shutter peak
frame=peak-4
cache=Path(os.environ['CACHE'])/'u3'
dest=Path(os.environ['DEST'])
s.frame_set(frame)
actors=[ob for ob in s.objects if ob.get('lesson')==3 and not ob.get('background') and not ob.get('photo_surface')]
r=fast.Renderer(s,actors,cache/'cam1385.png')
r.render(str(dest)); r.close()
image=bpy.data.images.load(str(dest),check_existing=False)
image.pack()
mat=bpy.data.materials['B033 | Photograph']
node=mat.node_tree.nodes['Exposure']
old=node.image; print('OLDSHA',hashlib.sha256(old.packed_file.data).hexdigest() if old.packed_file else None)
image.name='B033 | Full exposure v2'
image.filepath='//photos/B033-exposure-v2.png'
assert image.packed_file.data==dest.read_bytes()
node.image=image
if not old.users: bpy.data.images.remove(old)
mat['capture_frame']=frame
mat['capture_sha256']=hashlib.sha256(image.packed_file.data).hexdigest()
print('EXPOSED',3,'peak',peak,'frame',frame,mat['capture_sha256'],'actors',len(actors))
bpy.context.preferences.filepaths.save_version=0
if os.environ.get('OUTBLEND'):
    bpy.ops.wm.save_as_mainfile(filepath=os.environ['OUTBLEND'],compress=True,copy=True)
    print('SAVED',os.environ['OUTBLEND'])
