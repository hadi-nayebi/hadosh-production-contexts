"""Dry-run atomic edit for Unit 6: tint the 'Boatness' label red for local frames 1500-1520.
Keys the original color at 1499 and 1521 so nothing outside the range changes.
Alpha (fade) keeps its original animation value on every keyed frame."""
import bpy
s = bpy.context.scene
ob = s.objects['Boatness']
A, B = 1500, 1520
orig = {}
for f in (A - 1, *range(A, B + 1), B + 1):
    s.frame_set(f)
    orig[f] = tuple(ob.color)
for f, c in orig.items():
    ob.color = c if f in (A - 1, B + 1) else (1.0, 0.25, 0.25, c[3])
    ob.keyframe_insert('color', frame=f)
for fc in ob.animation_data.action.fcurves:
    if fc.data_path == 'color':
        for k in fc.keyframe_points:
            if A - 1 <= k.co.x <= B:
                k.interpolation = 'CONSTANT'
print('tinted Boatness label for local frames', A, B)
