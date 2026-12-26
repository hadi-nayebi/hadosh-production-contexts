import bpy, sys, json
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic')
import bpy_tracks as T
sc=bpy.context.scene; fr=T.frames()
names=['Axis pill size','Axis pill speed','Axis word size','Axis word speed','Axis word history',
 'Axis size + 0','Axis size + 1','Axis size + 5','Axis size + 13','Axis size + 17','Axis size - 5',
 'Axis speed + 0','Axis speed + 1','Axis speed + 6','Axis speed + 12','Axis speed + 13',
 'Axis history + 0','Axis history + 1','Pin | speedboat','Pin | houseboat']
out={}
for n in names:
    o=bpy.data.objects.get(n)
    if not o: print(n,'MISSING'); continue
    tr=T.read_all(o,fr)
    bb=np.array(o.bound_box[:]); dims=(bb.max(0)-bb.min(0)).tolist()
    out[n]=dict(type=o.type,dims=dims,loc=tr['location'].round(6).tolist(),
      scale=tr['scale'].round(7).tolist(),alpha=tr['color'][:,3].round(4).tolist(),
      quat=tr['rotation_quaternion'].round(6).tolist())
    print(n,o.type,'dims',[round(d,3) for d in dims])
cam=sc.camera; ctr=T.read_all(cam,fr)
out['__cam__']=dict(loc=ctr['location'].round(6).tolist(),quat=ctr['rotation_quaternion'].round(6).tolist(),
  lens=cam.data.lens,sensor=cam.data.sensor_width,shift=[cam.data.shift_x,cam.data.shift_y])
print('cam lens',cam.data.lens,'sensor',cam.data.sensor_width,'shift',cam.data.shift_x,cam.data.shift_y)
print('render',sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage)
# camera f3150 vs json path
sc.frame_set(3150); mw=cam.matrix_world.copy()
path=json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/camera-lookback-v7fixed.json'))
p=path['path']['3150']; print('path3150',json.dumps(p)[:400])
print('scene3150 loc',[round(v,7) for v in mw.translation],'quat',[round(v,7) for v in mw.to_quaternion()])
json.dump(out,open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/u5-w1/tracks.json','w'))
# what other objects share pill/tick name stems, and any 'Axis rod/line' objects
for o in sc.objects:
    if any(k in o.name for k in ('pill','Pill')) or (o.name.startswith('Axis') and '+' not in o.name and '-' not in o.name and '−' not in o.name):
        print('OBJ',repr(o.name),o.type)
