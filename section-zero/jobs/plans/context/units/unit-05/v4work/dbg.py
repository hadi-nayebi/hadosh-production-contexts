import bpy,json,sys
exec(open('scene_u05_v4.py').read().split("for shot in SHOTS:")[0])
sc,co=setup(SHOTS[0]); print('CAM',co.location, sc.camera.name, [o.name for o in bpy.data.objects][:5])
