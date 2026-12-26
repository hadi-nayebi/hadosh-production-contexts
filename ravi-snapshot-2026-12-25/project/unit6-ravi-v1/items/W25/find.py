import bpy
F=1247
bpy.context.scene.frame_set(F)
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    n=o.name.lower()
    if any(k in n for k in ('houseboat','liner','cruise','arc 3','use 3','voyage','shaft','head','pin','nucleus')):
        c=tuple(round(x,3) for x in o.color)
        ad=o.animation_data
        nk=len(ad.action.fcurves[0].keyframe_points) if ad and ad.action and ad.action.fcurves else 0
        print(o.name,'|',o.type,'col',c,'loc',tuple(round(x,2) for x in o.matrix_world.translation),'flat',o.get('flat'),'keys',nk, 'paths',sorted({fc.data_path for fc in ad.action.fcurves}) if ad and ad.action else None)
