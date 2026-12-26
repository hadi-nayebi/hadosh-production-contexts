# Unit 4 v2 pauses (items 22-23), applied to the v1-retimed scene (1928 f) -> 1962 f.
# Item 23: +6 f hold after frame 760 (photo held still; "too." ends ~745, next take starts 769).
# Item 22: +28 f inside the trial-arrow swing: keys 1661-1685 stretch x(52/24), keys after 1685
#          shift +28, so the swing keeps moving through the longer question pause (no freeze).
# scene['retime'] is composed in ORIGINAL numbering for the backdrop mapper:
#   old pauses + [769, +6] + [1685, +28]  (769/1685 = original frames shown at v1 frames 760/1685)
# blender -b IN.blend -P u4_pauses.py -- OUT.blend
import bpy, sys, json
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
assert sc.frame_end == 1928, sc.frame_end
def shift(f):
    d = 6 if f > 760 else 0
    if f > 1685: d += 28
    elif f > 1661: d += (f - 1661) * 28 / 24
    return f + d
nkeys = 0
for act in bpy.data.actions:
    if act.library: act.make_local()
    for c in act.fcurves:
        for k in c.keyframe_points:
            for h in (k,):
                h.co.x = shift(h.co.x); h.handle_left.x = shift(h.handle_left.x); h.handle_right.x = shift(h.handle_right.x)
            nkeys += 1
        c.update()
for m in sc.timeline_markers: m.frame = round(shift(m.frame))
for o in sc.objects:
    for prop in ('arrival_frame', 'launch_frame'):
        if prop in o: o[prop] = round(shift(int(o[prop])))
    if 'contact_frames' in o: o['contact_frames'] = [round(shift(int(f))) for f in o['contact_frames']]
if sc.sequence_editor:
    for st in sc.sequence_editor.sequences_all:
        st.frame_start = shift(st.frame_start)
sc.frame_end = 1962
retime = {"orig_frames": 1908, "pauses": [[318, 10], [655, -27], [760, 8], [769, 6], [1160, 9],
                                          [1272, -9], [1272, -8], [1514, 17], [1685, 28], [1785, 20]]}
sc['retime'] = json.dumps(retime)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
print('PAUSES keys', nkeys, 'frame_end', sc.frame_end, 'markers', [(m.name, m.frame) for m in sc.timeline_markers])
print('RETIME', sc['retime'])
