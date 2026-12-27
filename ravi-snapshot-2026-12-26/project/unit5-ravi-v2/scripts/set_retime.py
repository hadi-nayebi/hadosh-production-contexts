# compose: v1 map (orig numbering) + v2 pause (given in v1 numbering 2842 -> orig 2832)
import bpy, json, sys
sc=bpy.context.scene
out=sys.argv[sys.argv.index('--')+1]
prop=dict(orig_frames=3075, pauses=[[821,6],[1439,4],[2832,10]])
sc['retime']=json.dumps(prop); print('SET_RETIME',prop, sc.frame_end)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
