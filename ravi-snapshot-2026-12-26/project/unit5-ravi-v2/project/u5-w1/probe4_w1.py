import bpy, sys, json
import numpy as np
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/stability/atomic')
import bpy_tracks as T
sc=bpy.context.scene; fr=T.frames(); out={}
for n in ('Axis pill history','Axis word history'):
    o=bpy.data.objects[n]; tr=T.read_all(o,fr)
    out[n]=dict(loc=tr['location'].round(6).tolist(),scale=tr['scale'].round(7).tolist(),alpha=tr['color'][:,3].round(4).tolist())
json.dump(out,open('/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v2/project/u5-w1/tracks-history.json','w'))
ticks=[o.name for o in sc.objects if o.name.startswith(('Axis size ','Axis speed ','Axis history '))]
print('ticks',len(ticks))
worst=[]
for n in ticks:
    o=bpy.data.objects[n]; tr=T.read_all(o,fr); vis=T.visible(tr)
    for a,b in T.spans(vis):
        seg=tr['location'][a:b+1]
        var=float(np.linalg.norm(seg-seg[len(seg)//2],axis=1).max())
        sx=tr['scale'][a:b+1,0]; 
        worst.append((var,n,int(fr[a]),int(fr[b]),round(float(sx.min()),6),round(float(sx.max()),6)))
worst.sort(reverse=True)
for w in worst[:15]: print('SPAN locvar %.5f %s f%d-%d scaleX %.6f-%.6f'%w)
print('spans total',len(worst))
