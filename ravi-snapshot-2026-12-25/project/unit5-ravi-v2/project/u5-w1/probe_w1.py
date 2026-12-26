import bpy, sys, os, json
import numpy as np
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic')
import bpy_tracks as T
sc = bpy.context.scene
print('SCENE frames', sc.frame_start, sc.frame_end, 'objects', len(sc.objects), 'cam', sc.camera.name if sc.camera else None)
fr = T.frames()
NAMES = ['Axis pill size','Axis pill speed'] + [f'Axis size + {n}' for n in range(5,14)] + [f'Axis speed + {n}' for n in range(6,13)]
for name in NAMES:
    o = bpy.data.objects.get(name)
    if o is None: print(name, 'MISSING'); continue
    tr = T.read_all(o, fr); vis = T.visible(tr)
    spans = [(int(fr[a]), int(fr[b])) for a,b in T.spans(vis)]
    maskvis = (tr['color'][:,3] >= 0.06) & (tr['scale'].min(1) > 1e-9)
    mspans = [(int(fr[a]), int(fr[b])) for a,b in T.spans(maskvis)]
    body = o.data.body if o.type=='FONT' else ''
    print(f"{name!r} type={o.type} parent={o.parent.name if o.parent else None} body={body!r} vis={spans} maskvis={mspans}")
    for f in (720,748,800,862,880,920,967):
        i=f-fr[0]
        if vis[i]:
            print(f"   f{f} loc={np.round(tr['location'][i],4).tolist()} scale={np.round(tr['scale'][i],5).tolist()} alpha={tr['color'][i,3]:.3f}")
print('--- axis-related objects ---')
for o in sc.objects:
    if o.name.startswith(('Axis','Datum')) and 'grid' not in o.name.lower():
        print(repr(o.name), o.type, 'parent', o.parent.name if o.parent else None)
for name in ('Axis size + 0','Axis size + 1','Axis speed + 0','Axis speed + 1','Axis word size','Axis word speed'):
    o=bpy.data.objects.get(name)
    if not o: print(name,'MISSING'); continue
    tr=T.read_all(o,fr); vis=T.visible(tr)
    print(name,'vis',[(int(fr[a]),int(fr[b])) for a,b in T.spans(vis)])
    for f in (748,800,862,920):
        i=f-fr[0]; print(f"   f{f} loc={np.round(tr['location'][i],4).tolist()} scale={np.round(tr['scale'][i],5).tolist()} alpha={tr['color'][i,3]:.3f}")
cam = sc.camera
ctr = T.read_all(cam, fr)
for a,b in ((700,1000),(748,862),(871,967),(2972,3236)):
    seg = ctr['location'][a-fr[0]:b-fr[0]+1]
    print(f'CAM f{a}-{b} move_from_start_max={np.linalg.norm(seg-seg[0],axis=1).max():.4f} pos_a={np.round(seg[0],4).tolist()} pos_b={np.round(seg[-1],4).tolist()}')
# camera f3150 matrix check vs json
sc.frame_set(3150)
mw = cam.matrix_world.copy()
print('CAM3150 loc', [round(v,7) for v in mw.translation], 'quat', [round(v,7) for v in mw.to_quaternion()])
path = json.load(open('/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/camera-lookback-v7fixed.json'))
print('JSON type', type(path), list(path)[:5] if isinstance(path,dict) else len(path))
print(json.dumps(path if not isinstance(path,(dict,list)) else (path.get('3150') or path.get(3150) or str(path)[:500]))[:500])
