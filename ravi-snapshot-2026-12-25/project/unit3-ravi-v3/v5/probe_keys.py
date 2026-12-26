import bpy, json
for mn in ('Map | canoe | head honey W4b','Map | hovercraft | head honey W4b'):
    act=bpy.data.materials[mn].node_tree.animation_data.action
    for c in act.fcurves:
        if c.data_path=='nodes["Bounce"].inputs[0].default_value' and c.array_index==0:
            print(mn,'interp keys 2840-2930:')
            for k in c.keyframe_points:
                if 2840<=k.co.x<=2930:
                    print(' %.1f y=%.4f hl=(%.1f,%.4f) hr=(%.1f,%.4f) %s'%(k.co.x,k.co.y,k.handle_left.x,k.handle_left.y,k.handle_right.x,k.handle_right.y,k.interpolation))
            print('eval', {f:round(c.evaluate(f),3) for f in range(2880,2916)})
