import bpy, sys
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/origin-grid/prep'); sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import u5geom as g, origin_grid as og
s=bpy.context.scene
for f in range(2885,3000,10):
    s.frame_set(f); cf=og._cam_frame(s.camera,s); p=g.W(g.O); pr=og._project(p,cf)
    print('CO',f,[round(x,1) for x in pr] if pr else None,'edge',round(og.edge_on_angle(p,g.AX[2],cf[0]),1),'px/L', round(g.median_len(g.O)/(pr[2]/cf[4]),1) if pr else None)
