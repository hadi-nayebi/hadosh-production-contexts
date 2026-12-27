"""C1 (U4-04, U4-25): tray name tags shrink out / grow back, leaders draw on.

blender -b Picture-04.blend -t 1 -P apply.py   (saves in place, idempotent)

Before: ten tray tags fade out F3-19 (object-colour alpha + dissolve-plate
compositor blend), park invisibly at F21 (Word scale 1e-5, location jump),
fade back in beside their tips in four groups F564/579/594/609 (+14 each),
fine leaders (Filament) fading with them. Cutter has no tray presence; it
first appears in the 609 return group, so 10 tags shrink and 11 grow.

After (kit treatment, cf. Unit 3 tags / kit exits.py + motion.py):
- Word scale: full at F3 -> 1e-5 at F16 (14 frames inclusive, Bezier
  auto-clamped, shrink into the Word origin at the tray position);
  parking at F21 unchanged (invisible location jump kept);
  3% dot (0.03 x return scale) at group start -> return scale at start+14,
  in place at the tip position. Label style/size unchanged (return scale
  read from the scene, 0.774).
- Fine leader empty (origin at the filament's base end) scale:
  1e-5 before, 0.03 at group start -> 1.0 at start+14: leader draws on.
- Carrack's tray Leader thread (the only tray leader) shrinks with its tag.
- All colour-alpha fade keys deleted (alpha = 1), hide keys replaced with
  matching visibility on originals AND Clear-plate copies, 'dissolves'
  props deleted, and the compositor Mix socket keys deleted (factor 0):
  every dissolve span in Unit 4 belonged to C1, so no fade mechanism
  remains. visible_shadow keys left as approved.
"""
import bpy, json, sys

HIDDEN = 1e-5
DOT = 0.03            # kit motion.DOT
SHRINK = (3, 16)      # full -> hidden, 14 frames inclusive
GROUPS = {            # vessel -> return group start (end = start + 14)
    'canoe': 564, 'coracle': 564, 'runabout': 564,
    'kayak': 579, 'carrack': 579, 'longship': 579,
    'galleon': 594, 'hovercraft': 594, 'yacht': 594,
    'cutter': 609, 'trireme': 609,
}
TRAY = [n for n in GROUPS if n != 'cutter']   # cutter was never in the tray

# ---------------------------------------------------------------- snapshot
def owners():
    for o in bpy.data.objects: yield 'object', o.name, o
    for m in bpy.data.materials:
        yield 'material', m.name, m
        if m.node_tree: yield 'material_nodes', m.name, m.node_tree
    for w in bpy.data.worlds:
        yield 'world', w.name, w
        if w.node_tree: yield 'world_nodes', w.name, w.node_tree
    for s in bpy.data.scenes:
        yield 'scene', s.name, s
        if s.node_tree: yield 'compositor', s.name, s.node_tree
    for c in bpy.data.cameras: yield 'camera_data', c.name, c
    for l in bpy.data.lights: yield 'light_data', l.name, l
    for k in bpy.data.shape_keys: yield 'shape_keys', k.name, k
    for g in bpy.data.node_groups: yield 'node_group', g.name, g

def snapshot():
    snap = {}
    for kind, name, idb in owners():
        ad = getattr(idb, 'animation_data', None)
        if not ad or not ad.action: continue
        for fc in ad.action.fcurves:
            snap[(kind, name, fc.data_path, fc.array_index)] = tuple(
                (round(k.co.x, 3), round(k.co.y, 6), k.interpolation)
                for k in fc.keyframe_points)
    return snap

BEFORE = snapshot()
TOUCHED = set()       # (kind, name, path) the diff is allowed to show

def touch(obj, path):
    TOUCHED.add(('object', obj.name, path))

# ---------------------------------------------------------------- helpers
def curves(obj, path):
    ad = obj.animation_data
    if not ad or not ad.action: return []
    return [c for c in ad.action.fcurves if c.data_path == path]

def ensure_action(obj):
    if not obj.animation_data: obj.animation_data_create()
    if not obj.animation_data.action:
        obj.animation_data.action = bpy.data.actions.new(obj.name + 'Action')
    return obj.animation_data.action

def set_keys(obj, path, keys, interp='BEZIER'):
    """Replace the whole curve set for path with keys=[(frame, value), ...]
    (same value on every array index already present, else index 3 for
    colour / 0..2 for scale / 0 otherwise)."""
    act = ensure_action(obj)
    old = curves(obj, path)
    idx = sorted({c.array_index for c in old}) or \
        ([3] if path == 'color' else [0, 1, 2] if path == 'scale' else [0])
    for c in old: act.fcurves.remove(c)
    for i in idx:
        fc = act.fcurves.new(path, index=i)
        for f, v in keys:
            kp = fc.keyframe_points.insert(f, v)
            kp.interpolation = interp
            if interp == 'BEZIER':
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc.update()
    touch(obj, path)

def delete_curve(obj, path):
    ad = obj.animation_data
    if ad and ad.action:
        for c in curves(obj, path):
            ad.action.fcurves.remove(c)
            touch(obj, path)

def scale_at(obj, frame):
    cs = curves(obj, 'scale')
    return cs[0].evaluate(frame) if cs else obj.scale[0]

# ---------------------------------------------------------------- tags
report = {}
for name, start in sorted(GROUPS.items(), key=lambda kv: (kv[1], kv[0])):
    end = start + 14
    word = bpy.data.objects['Word | ' + name]
    leader = bpy.data.objects['B039 | Fine leader ' + name]
    tray_full = scale_at(word, 1)
    return_full = scale_at(word, 700)
    assert return_full > 0.1, (name, return_full)
    if name in TRAY:
        assert abs(tray_full - 1.0) < 1e-6, (name, tray_full)
    # no unexpected scale keys beyond the return (stale-key audit)
    for c in curves(word, 'scale'):
        late = [k.co.x for k in c.keyframe_points if k.co.x > end]
        assert not late, (name, 'word scale keys past return', late)

    keys = []
    if name in TRAY:
        keys += [(1, tray_full), (SHRINK[0], tray_full), (SHRINK[1], HIDDEN)]
    keys += [(21, HIDDEN), (start - 1, HIDDEN),
             (start, DOT * return_full), (end, return_full)]
    set_keys(word, 'scale', keys)

    # leader draws on from its base-end origin, with its tag
    leader_full = scale_at(leader, 700)
    assert abs(leader_full - 1.0) < 1e-6, (name, leader_full)
    set_keys(leader, 'scale',
             [(start - 1, HIDDEN), (start, DOT), (end, 1.0)])

    # children: tag parts (original + Clear copy) and filaments (ditto)
    if name in TRAY:
        hide_word = [(SHRINK[1], 0.0), (SHRINK[1] + 1, 1.0),
                     (start - 1, 1.0), (start, 0.0)]
    else:
        hide_word = [(start - 1, 1.0), (start, 0.0)]
    hide_leader = [(start - 1, 1.0), (start, 0.0)]
    for child, hide in [(c, hide_word) for c in word.children] + \
                       [(c, hide_leader) for c in leader.children]:
        # alpha fade keys: audit they are only the C1 windows, then delete
        for c in curves(child, 'color'):
            for k in c.keyframe_points:
                assert (3 <= k.co.x <= 19) or (start <= k.co.x <= end), \
                    (child.name, 'unexpected colour key', k.co.x)
        delete_curve(child, 'color')
        child.color[3] = 1.0
        for path in ('hide_render', 'hide_viewport'):
            if curves(child, path):      # replace only curves that exist
                set_keys(child, path, hide, interp='CONSTANT')
        if 'dissolves' in child:
            del child['dissolves']
    report[name] = dict(group=start, end=end, tray=name in TRAY,
                        return_scale=return_full)

# carrack tray leader thread shrinks with the carrack tag, never returns
thread_empty = bpy.data.objects['Leader | carrack']
set_keys(thread_empty, 'scale', [(SHRINK[0], 1.0), (SHRINK[1], HIDDEN)])
for child in thread_empty.children:
    for c in curves(child, 'color'):
        for k in c.keyframe_points:
            assert 3 <= k.co.x <= 19, (child.name, k.co.x)
    delete_curve(child, 'color')
    child.color[3] = 1.0
    for path in ('hide_render', 'hide_viewport'):
        if curves(child, path):
            set_keys(child, path, [(SHRINK[1], 0.0), (SHRINK[1] + 1, 1.0)],
                     interp='CONSTANT')
    if 'dissolves' in child:
        del child['dissolves']

# compositor dissolve blend: every span was C1's; remove keys, factor 0
sc = bpy.context.scene
if sc.node_tree:
    mix = sc.node_tree.nodes.get('Mix')
    if mix:
        mix.inputs[0].default_value = 0.0
    ad = sc.node_tree.animation_data
    if ad and ad.action:
        for fc in list(ad.action.fcurves):
            if fc.data_path == 'nodes["Mix"].inputs[0].default_value':
                TOUCHED.add(('compositor', sc.name, fc.data_path))
                ad.action.fcurves.remove(fc)

# no dissolve actors may remain anywhere (stale metadata audit)
left = [o.name for o in bpy.data.objects if o.get('dissolves')]
assert not left, ('dissolves props remain', left)

# ---------------------------------------------------------------- verify
AFTER = snapshot()
changed = []
for key in sorted(set(BEFORE) | set(AFTER)):
    if BEFORE.get(key) != AFTER.get(key):
        changed.append(key)
        assert (key[0], key[1], key[2]) in TOUCHED, ('untouched change', key)

def sample(obj, path, frames):
    cs = curves(obj, path)
    return [round(cs[0].evaluate(f), 6) if cs else None for f in frames]

proof = {}
for name, start in GROUPS.items():
    end = start + 14
    word = bpy.data.objects['Word | ' + name]
    leader = bpy.data.objects['B039 | Fine leader ' + name]
    shrink = sample(word, 'scale', range(SHRINK[0], SHRINK[1] + 1)) \
        if name in TRAY else None
    grow = sample(word, 'scale', range(start, end + 1))
    draw = sample(leader, 'scale', range(start, end + 1))
    if shrink:
        assert all(a >= b for a, b in zip(shrink, shrink[1:])), (name, shrink)
        assert shrink[0] == 1.0 and abs(shrink[-1] - HIDDEN) < 1e-9 and max(shrink) <= 1.0
    assert all(a <= b for a, b in zip(grow, grow[1:])), (name, grow)
    assert abs(grow[0] - DOT * report[name]['return_scale']) < 1e-6
    assert abs(grow[-1] - report[name]['return_scale']) < 1e-6
    assert max(grow) <= report[name]['return_scale'] + 2e-6   # no overshoot
    assert all(a <= b for a, b in zip(draw, draw[1:])) and abs(draw[0] - DOT) < 1e-9 \
        and draw[-1] == 1.0 and max(draw) <= 1.0
    # parked / past-the-end evaluation (stale keys would show here)
    assert abs(scale_at(word, start - 1) - HIDDEN) < 1e-9
    assert abs(scale_at(word, 1908) - report[name]['return_scale']) < 1e-6
    assert abs(scale_at(leader, start - 1) - HIDDEN) < 1e-9
    assert abs(scale_at(leader, 1908) - 1.0) < 1e-6
    # location still during shrink and grow (no exit drift, grow in place)
    for path_i in range(3):
        loc = [c for c in curves(word, 'location') if c.array_index == path_i][0]
        if name in TRAY:
            assert abs(loc.evaluate(SHRINK[0]) - loc.evaluate(SHRINK[1])) < 1e-9
        assert abs(loc.evaluate(start) - loc.evaluate(end)) < 1e-9
    proof[name] = dict(shrink=shrink, grow=grow, leader_draw=draw)
    # children: alpha gone (=1), hide matches visibility
    for child in list(word.children) + list(leader.children):
        assert not curves(child, 'color'), child.name
        assert child.color[3] == 1.0
        hr = curves(child, 'hide_render')[0]
        assert hr.evaluate(start) == 0.0 and hr.evaluate(1908) == 0.0
        assert hr.evaluate(start - 1) == 1.0
        if name in TRAY and child in list(word.children):
            assert hr.evaluate(SHRINK[1]) == 0.0
            assert hr.evaluate(SHRINK[1] + 1) == 1.0

print('C1_REPORT', json.dumps(report, sort_keys=True))
print('C1_PROOF', json.dumps(proof, sort_keys=True))
print('C1_CHANGED_CURVES', len(changed))
for key in changed:
    print('C1_CHANGED', key, 'before', BEFORE.get(key), 'after', AFTER.get(key))
bpy.ops.wm.save_mainfile()
print('C1_SAVED', bpy.data.filepath)
