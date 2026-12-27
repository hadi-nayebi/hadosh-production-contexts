"""Arrow standard at the source for the Units 5/6 generators (Hadi, Dec 23, 2026 14:26).

The generators size every shaft and head in screen pixels at the tip (pix = depth/F), which
cancels perspective. This hook runs INSIDE the generator, right after the per-frame tracks are
baked, so every rebuild comes out at the film standard: doubled heads, world-constant thickness
shared per group (clamped), readable floors/ceilings, shaded (not flat) tube + cone.

All maths is in kit/arrows.py (upgrade_baked_arrow, baked_groups, group_ref_depth,
CameraTrack). This file only decides WHICH objects form one arrow and which arrows share a
thickness reference. This is the ONE copy of that grouping: arrows-and-gaps/tools/apply_arrows.py
('baked') imports apply() from here (Dec 23, 2026). apply() also separates overlapping heads
per family (kit separate_baked_heads), so generator rebuilds and converted scenes match.
"""
import os
import sys

KIT = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
if KIT not in sys.path:
    sys.path.insert(0, KIT)
import arrows  # noqa: E402

# Outline objects that must follow an arrow (Unit 5 mean arrow).
EXTRA = {'Mean': (['Mean • tip edge'], ['Mean • shaft edge'])}


def family(key):
    """Arrows shown together share one world thickness reference."""
    if key.startswith('House'):
        return 'house'
    if 'ean' in key or key.startswith('Step'):
        return 'mean'
    return 'boats'


def apply(scene=None, perspective=None, separate=True):
    import bpy
    scene = scene or bpy.context.scene
    persp = arrows.PERSPECTIVE if perspective is None else perspective
    groups = arrows.baked_groups([o.name for o in bpy.data.objects])
    if not groups:
        return {}
    track = arrows.CameraTrack(scene)
    fams = {}
    for k, (h, _sh) in groups.items():
        fams.setdefault(family(k), []).append(bpy.data.objects[h])
    refs = {fam: arrows.group_ref_depth(hs, track) for fam, hs in fams.items()}
    log = {}
    for k, (h, shafts) in sorted(groups.items()):
        fam = family(k)
        ref = refs['boats'] if fam == 'mean' and 'boats' in refs else refs[fam]
        eh, es = EXTRA.get(k, ([], []))
        log[k] = arrows.upgrade_baked_arrow(
            bpy.data.objects[h], [bpy.data.objects[s] for s in shafts],
            perspective=persp, track=track, ref_depth=ref,
            extra_heads=[bpy.data.objects[n] for n in eh if n in bpy.data.objects],
            extra_shafts=[bpy.data.objects[n] for n in es if n in bpy.data.objects])
    if separate:
        # overlapping heads (review Dec 23): per family, the smaller head gives way about its tip
        log['_separated'] = {fam: arrows.separate_baked_heads(hs, track) for fam, hs in fams.items()}
    scene['arrow_standard'] = 'kit/arrows.py via generator hook, %d arrows' % len(groups)
    print('ARROW STANDARD', len(groups), 'arrows', flush=True)
    return log
