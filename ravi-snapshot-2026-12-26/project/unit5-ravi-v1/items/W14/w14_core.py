"""W14 / U5-14: HOUSEBOAT tag = same mechanism as W12's SPEEDBOAT tag (W12 tag_grow.grow_tag_in_place, same params).
Only difference: the landing P=466 is earlier than the old fade-full frame (484), and the old curves have the tag hidden
(scale 0, alpha 0) at 466. tag_grow takes the 'full' state from the baked curves at P, so we first copy the tag's static
full state (scale + colour at F484; location/rotation are constant 457-484) onto frames 458-466. tag_grow then rewrites
every one of those frames (dot 458 -> 100 % at 466 -> 3 hops, contacts 466/475/481/485; guard key 486)."""
import sys, bpy
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/items/W12')
import tag_grow
N = ['Tag | houseboat • porcelain', 'Tag | houseboat • lettering', 'Tag | houseboat • leader']
P, FULL_SRC, FIRST_HIDDEN = 466, 484, 457

def apply():
    O = bpy.data.objects
    pl, tx, ld = [O[n] for n in N]
    for ob in (pl, tx, ld):
        sc = [tag_grow._fc(ob, 'scale', i).evaluate(FULL_SRC) for i in range(3)]
        co = [tag_grow._fc(ob, 'color', i).evaluate(FULL_SRC) for i in range(4)]
        # pin the original hidden state at F457 first, so frames before it keep extrapolating the original values
        for path, n in (('location', 3), ('scale', 3), ('color', 4), ('rotation_quaternion', 4)):
            if any(fc.data_path == path for fc in ob.animation_data.action.fcurves):
                tag_grow._key(ob, path, FIRST_HIDDEN, [tag_grow._fc(ob, path, i).evaluate(FIRST_HIDDEN) for i in range(n)])
        for f in range(P - 8, P + 1):
            tag_grow._key(ob, 'scale', f, sc); tag_grow._key(ob, 'color', f, co)
        for fc in ob.animation_data.action.fcurves: fc.update()
    pr = tag_grow.grow_tag_in_place(pl, tx, ld, P=P, first_visible=FIRST_HIDDEN)
    pr['tag'] = 'houseboat'; pr['full_state_from_frame'] = FULL_SRC
    return pr
