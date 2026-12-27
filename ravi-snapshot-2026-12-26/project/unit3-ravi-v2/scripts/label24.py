"""Label-size test (Hadi 04:30): scale Unit 3 word tags, vessel words, axis word and readout digits by 1.5 (16 px -> 24 px caps) via delta_scale, so the animated grow/flight scale is untouched."""
import bpy, sys
F = 1.5
out = sys.argv[sys.argv.index('--')+1]
roots = [o for o in bpy.data.objects if o.name.startswith(('Tag | ', 'Word | ')) and o.name != 'Tag | 01']
roots += [bpy.data.objects[n] for n in ('Ink | smaller', 'B035 | Speedboat coordinates', 'B021 | Galleon pair', 'B021 | first coordinate') if n in bpy.data.objects]
for o in roots:
    o.delta_scale = tuple(v*F for v in o.delta_scale); print('SCALED', o.name, 'parent', o.parent.name if o.parent else None)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
