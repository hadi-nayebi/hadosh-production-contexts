"""R3 Unit 4: HISTORY highlight peaks on "history." (independent review Fail 3).

Run: blender -b work/project/opening/Picture-04-R3.blend -t 1 -P apply.py
(saves in place; idempotent; NEVER run on Picture-04-Ravi-v1.blend)

Rendered numbering (keys >=1279 were pulled -8 by C8): HISTORY peak orig1426 =
rendered1418, but "history." orig1431 = rendered1423. C7 hit the inventory's
mislabelled target; SIZE/SPEED/lift land exactly and are untouched here.

Measured HISTORY envelopes in Picture-04-Ravi-v1.blend (rendered frames):
  Indicator underline  B045 | HISTORY       scale 1410 -> 1418, hold 1435, fall 1442, reappear 1737/1751
  Highlight            B045 | history       scale 1401 -> 1418, hold 1429, fall 1442
  Glow colour          Speed grid | history Glow  1407 -> 1418, hold 1431, fall 1442
Fix: shift ONLY the two rise keys (start + peak, handles included) +5f so the
peak/plateau starts exactly on rendered1423 "history.". Rise duration/shape
preserved; plateau-end/fall/exit/reappear keys untouched. Before the delayed
rise, CONSTANT extrapolation holds hidden scale (1e-5) / base glow colour.
"""
import bpy, os

assert os.path.basename(bpy.data.filepath) == 'Picture-04-R3.blend', \
    f'refusing to save over {bpy.data.filepath!r}; run on the R3 copy only'

DELTA = 5.0
WORD = 1423.0  # rendered "history."
# (kind, owner, old rise-start, old peak, untouched key frames that must stay)
ENVELOPES = [
    ('object',   'B045 | HISTORY',       1410.0, 1418.0, [1435.0, 1442.0, 1737.0, 1751.0]),
    ('object',   'B045 | history',       1401.0, 1418.0, [1429.0, 1442.0]),
    ('material', 'Speed grid | history', 1407.0, 1418.0, [1431.0, 1442.0]),
]


def action_of(kind, name):
    idb = bpy.data.objects[name] if kind == 'object' else bpy.data.materials[name].node_tree
    assert idb.animation_data and idb.animation_data.action, (kind, name)
    return idb.animation_data.action


def main():
    # Loud freshness/idempotence check across every touched channel first.
    state = []
    for kind, name, start, peak, keep in ENVELOPES:
        assert peak + DELTA == WORD, (name, peak)
        for fc in action_of(kind, name).fcurves:
            frames = [round(k.co.x, 3) for k in fc.keyframe_points]
            assert all(f in frames for f in keep), \
                f'{name} {fc.data_path}[{fc.array_index}] missing untouched keys {keep} in {frames}'
            if start in frames and peak in frames and WORD not in frames:
                state.append('orig')
            elif start + DELTA in frames and WORD in frames and peak not in frames:
                state.append('done')
            else:
                raise AssertionError(
                    f'{name} {fc.data_path}[{fc.array_index}] unexpected frames {frames}')
    if all(s == 'done' for s in state):
        print('R3 already applied; nothing changed')
        return
    assert all(s == 'orig' for s in state), f'mixed state {state}'

    for kind, name, start, peak, keep in ENVELOPES:
        moved = 0
        for fc in action_of(kind, name).fcurves:
            for k in fc.keyframe_points:
                if round(k.co.x, 3) in (start, peak):
                    k.co.x += DELTA
                    k.handle_left.x += DELTA
                    k.handle_right.x += DELTA
                    moved += 1
            fc.update()
        assert moved == 2 * len(action_of(kind, name).fcurves), (name, moved)
        print(f'R3 {name}: rise {start:.0f}->{peak:.0f} shifted +{DELTA:.0f}f, '
              f'now {start + DELTA:.0f}->{WORD:.0f} (peak on "history.")')


main()
bpy.ops.wm.save_mainfile()
print('R3 done')
