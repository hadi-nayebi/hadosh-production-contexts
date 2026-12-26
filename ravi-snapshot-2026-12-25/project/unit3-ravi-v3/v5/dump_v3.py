"""Read-only: dump v3 (pre-pulse) key co/handles for the two head Bounce curves, frames 2880-2920."""
import bpy, sys, json
OUT = sys.argv[sys.argv.index('--')+1]
D = {}
for mn in ('Map | canoe | head honey W4b', 'Map | hovercraft | head honey W4b'):
    act = bpy.data.materials[mn].node_tree.animation_data.action
    for c in act.fcurves:
        if c.data_path == 'nodes["Bounce"].inputs[0].default_value' and c.array_index < 3:
            D['%s|%d' % (mn, c.array_index)] = {int(round(k.co.x)): [list(k.co), list(k.handle_left), list(k.handle_right)]
                for k in c.keyframe_points if 2880 <= k.co.x <= 2920}
json.dump(D, open(OUT, 'w'))
print('DUMPED', {k: sorted(v) for k, v in D.items()})
