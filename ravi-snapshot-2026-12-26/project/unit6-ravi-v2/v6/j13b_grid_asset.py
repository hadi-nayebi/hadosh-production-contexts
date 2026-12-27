"""FA-J13 final form (Hadi 23:06): Unit 6's grid is two occurrences of the ONE kit/grid_asset.py
master grid, both parented to Hub|common, replacing the 10,766-object j13 bake.
Narration reasons: fleet occurrence on f1-1348 (fleet arrows from the common origin are the subject,
words about the three shared axes, until "Look at the houseboat" f1349); no grid f1349-1629 (the step
from the boatness tip opens no space); house occurrence on f1630-2346 ("take a copy back to the common
origin", house fan from the same hub to the end). Old #14/#17 already removed by j13.
Size L=0.04044 (median fleet tip length); half width from the f401 camera distance for a 1.5 px line.
Camera distances are read from the camera fcurve in-scene (no frame_set)."""
import bpy, sys, time, math, json
sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit')
import grid_asset as ga
t0=time.time(); OUT=sys.argv[sys.argv.index('--')+1]
sc=bpy.context.scene; hub=bpy.data.objects['Hub | common']; HP=tuple(hub.location)
cam=sc.camera; act=cam.animation_data.action
fc={(c.data_path,c.array_index):c for c in act.fcurves}
def cam_at(f): return tuple(fc[('location',i)].evaluate(f) for i in range(3))
def dist(f): return math.dist(cam_at(f),HP)
FPX=cam.data.lens/cam.data.sensor_width*sc.render.resolution_x
L=0.04044
hw=ga.half_width_for(0.75,dist(401),FPX,L)
gone=ga.remove_baked('Common grid'); gone2=ga.remove_baked('Origin grid')
asset=ga.build_asset(hw,'computer'); parts=ga.build_parts(hw,'computer')
occs=[ga.Occurrence('common fleet','common',HP,L,appear=-35,leave=1390,open_len=36,exit_len=42,
        pulses=(558,),half_width_n=hw,reason='fleet arrows from the common origin are the subject f1-1348; words about the three shared axes until Look at the houseboat f1349'),
      ga.Occurrence('common house','common',HP,L,appear=1594,leave=2391,open_len=36,exit_len=45,
        half_width_n=hw,reason='take a copy back to the common origin f1630; house fan from the common hub to the end f2346')]
for o in occs:
    o.choose_dashes(dist,FPX,range(max(1,o.appear),min(sc.frame_end,o.leave)+1),ref_frame=401 if o.appear<0 else 1915)
    ga.place(o,hub,asset)
fails=ga.check_occurrences(occs,parts,{'common':HP},range(1,sc.frame_end+1))
rep=dict(removed=[gone,gone2],half_width_n=hw,cam_dist={f:round(dist(f),4) for f in (1,401,1348,1630,1915,2346)},
         min_px={o.name:ga.Occurrence.min_px_report(o,dist,FPX,range(1,sc.frame_end+1))[:5] for o in occs},
         dash_worst={o.name:round(o.dash_report(dist,FPX,range(max(1,o.appear),min(sc.frame_end,o.leave)+1)),3) for o in occs},
         check_fails=fails[:5],objects=len(bpy.data.objects))
bpy.ops.outliner.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT,compress=True,copy=False)
print('J13B DONE',json.dumps(rep),'secs',round(time.time()-t0,1))
