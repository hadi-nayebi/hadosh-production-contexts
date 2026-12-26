import sys, json
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep')
import bpy
from mathutils import Vector
import grid_prep as gp, u5geom as g
og=gp.og; sc=bpy.context.scene
out=dict(frame_end=sc.frame_end)
L=g.median_len(g.O); O=g.W(g.O)
def proj_frame(f):
    sc.frame_set(f); cf=og._cam_frame(sc.camera,sc)
    o=og._project(O,cf); r=dict(f=f,origin=o)
    for n,a in zip('xyz',g.AX): r[n]=og._project(O+a*L,cf)
    r['floor']=gp.onscreen_floor(sc); return r
out['L']=L; out['frames']=[proj_frame(f) for f in (3150,3186,3250,3300,3330)]
fl=[]
for f in range(3186,3331,3):
    sc.frame_set(f); fl.append((f,round(gp.onscreen_floor(sc),5)))
out['floor_series']=fl
json.dump(out,open(sys.argv[-1],'w'),indent=1,default=str); print('PROBE U5 OK')
