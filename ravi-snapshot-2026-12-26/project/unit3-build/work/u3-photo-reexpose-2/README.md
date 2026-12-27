# U3-PHOTO-REEXPOSE-2 (redo of U3-PHOTO-REEXPOSE; REV-U3-PHOTO-REEXPOSE 2 must-fix)

M1 capture frame + rig: `check_photo_reexpose.derive_capture_frame` reads the v6 shutter-blade
motion (blades = children of Flash, dump/dump-v6.json parent graph; quad = evaluated mesh bbox
dump/geom-v6.json; camera matrix/lens/sensor from dump-gen/v6). Coverage of the view per frame
of Flash's drawn span: 2965 0, 2966 0, 2967 .056, 2968 .44, 2969 .83, 2970 1.0, 2971 .89,
2972 .61, 2973 .28, 2974-2976 0. Capture = last frame before the blades enter = 2966 (the
shutter-firing instant; the unobstructed view the audience last saw). photo_reexpose.py imports
that one function; --capture-frame must equal it. Rig = roots Flash/B033/B033 | Photograph +
children_recursive (v6: 15 objects incl. 01 | enamel, Ink | 01, Tag | 01 that the round-1 name
list missed). Manifest records rig_visibility (evaluated hide_render per member); the check
refuses any visible/unrecorded member, a rig missing a structural v6 member present in GEN, and
the stale 2972.

M2 keyed hide_render: hide_rig() gives each keyed rig object a private in-memory action copy with
hide_render fcurves muted (shared action never muted for a non-rig user), mutes hide_render
drivers, refuses NLA hide_render keys, hides, final frame_set, asserts evaluated hide_render.
Round-1 "already hidden" test removed.

Proof: selftest.log (18 cases PASS, v6 dump as GEN stand-in, incl. stale-2972-blades-visible,
rig-from-name-list); bl-probe.log (real Blender 4.3.2 factory scene, kit add_presence keys,
11 checks PASS incl. round-1 manual hide overwritten, shared action user unaffected, NLA refuses).

Render/apply (unchanged plan, waits for the C5 GEN blend and a free slot after C1):
  flock -w 1200 render-slot/blender.lock timeout 1200 ~/workspace/tools/blender-4.3.2/blender -b \
    <C5 GEN.blend> --factory-startup -t 2 --python-exit-code 1 -P unit3-build/photo_reexpose.py -- \
    --out-dir work/u3-photo-reexpose
  python3 unit3-build/check_photo_reexpose.py --manifest work/u3-photo-reexpose/manifest.json \
    --gen <dump covering 2966> --ref unit3-build/dump-gen/v6
Limits: horizontal sensor fit assumed (script refuses VERTICAL); coverage raster 4 px cells;
judged only on v6 reference + synthetic Blender scene, not yet on a GEN blend containing f2966
(none exists: c01 covers 1-842).
