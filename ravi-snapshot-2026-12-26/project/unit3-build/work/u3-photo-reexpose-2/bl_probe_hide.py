"""U3-PHOTO-REEXPOSE-2 Blender probe (no render, never saves, factory scene).
Proves M2 in real Blender: keyed CONSTANT hide_render (kit.asset_place.add_presence)
overwrites a manual hide on frame_set; photo_reexpose.hide_rig mutes it in memory and
the evaluated hide_render holds after the final frame jump; a shared action's non-rig
user keeps its keys; grandchildren are collected structurally.
Run: blender -b --factory-startup --python-exit-code 1 -P bl_probe_hide.py
"""
import os, sys
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
U3 = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(U3), 'kit'))
sys.path.insert(0, U3)
import asset_place  # noqa: E402
import photo_reexpose as pr  # noqa: E402

results = []


def ok(name, cond, detail=''):
    results.append((name, bool(cond)))
    print(('PASS ' if cond else 'FAIL ') + name, detail)


sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, 100
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob)


def new(name, parent=None):
    ob = bpy.data.objects.new(name, None)
    sc.collection.objects.link(ob)
    ob.parent = parent
    return ob


cam = new('Cam')
flash = new('Flash', cam)
blade = new('Shutter blade', flash)
grand = new('Blade grandchild', blade)
b033 = new('B033', cam)
corner = new('Viewfinder corner', b033)
photo = new('B033 | Photograph')
paper = new('Photo | paper', photo)
other = new('Unrelated card')
# GEN presence: visible 40-60 (keyed CONSTANT hide_render)
for ob in (flash, blade, grand, b033, corner, photo, paper):
    asset_place.add_presence(ob, [(1, 1), (40, 0), (61, 1)])
# shared action: non-rig object uses the blade's action
asset_place.add_presence(other, [(1, 1), (40, 0), (61, 1)])
other.animation_data.action = blade.animation_data.action
F = 50

# known-bad: the round-1 manual hide is overwritten on re-evaluation
sc.frame_set(F)
blade.hide_render = True
sc.frame_set(F)
dg = bpy.context.evaluated_depsgraph_get()
ok('round1-manual-hide-overwritten', blade.evaluated_get(dg).hide_render is False,
   '(keyed visible wins after frame_set: the reason for M2)')
# round-1 "already hidden" test: at a keyed-hidden frame the original already reads hidden
sc.frame_set(70)
ok('round1-already-hidden-false-refusal', photo.hide_render is True,
   '(keyed hidden at 70: round-1 would refuse a correct blend)')

rig, vis, muted, dg = pr.hide_rig(sc, F, roots=('Flash', 'B033', 'B033 | Photograph'))
ok('rig-structural-includes-grandchild', 'Blade grandchild' in rig, sorted(rig))
ok('rig-excludes-unrelated', 'Unrelated card' not in rig and 'Cam' not in rig)
ok('all-rig-hidden-eval', all(v['hide_render_eval'] for v in vis.values()), vis)
sc.frame_set(F)
dg = bpy.context.evaluated_depsgraph_get()
ok('still-hidden-after-another-jump', all(o.evaluated_get(dg).hide_render for o in rig.values()))
ok('shared-action-user-keeps-keys', other.evaluated_get(dg).hide_render is False,
   '(non-rig user of the shared action still visible at 50)')
sc.frame_set(70)
dg = bpy.context.evaluated_depsgraph_get()
ok('shared-action-user-still-keyed', other.evaluated_get(dg).hide_render is True)
ok('muted-recorded', set(n for n in muted) >= {'Flash', 'Shutter blade', 'B033'}, muted)
ok('never-saved', not bpy.data.is_dirty or bpy.data.filepath == '')

# known-bad: an NLA strip keying hide_render refuses by name
sc2_ob = new('NLA child', flash)
act = bpy.data.actions.new('nla_hide')
fc = act.fcurves.new('hide_render')
fc.keyframe_points.insert(1, 0)
sc2_ob.animation_data_create()
tr = sc2_ob.animation_data.nla_tracks.new()
tr.strips.new('s', 1, act)
try:
    pr.hide_rig(sc, F, roots=('Flash',))
    ok('nla-hide-render-refuses', False)
except SystemExit as e:
    ok('nla-hide-render-refuses', 'NLA' in str(e), str(e))

bad = [n for n, c in results if not c]
print('BL-PROBE', 'PASS' if not bad else 'FAIL %s' % bad, len(results), 'checks')
sys.exit(1 if bad else 0)
