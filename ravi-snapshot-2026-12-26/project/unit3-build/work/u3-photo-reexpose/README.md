# U3-PHOTO-REEXPOSE — code done Dec 26, 2026 ~00:15 EST; render step pending slot

G2 (unit3-build/SCREENSHOT-TRACE.md): B033 print image is the packed old-renderer
exposure (cam1385 plate, old boat positions). Re-expose from GEN.

## Facts measured from the v6 dump (dump-gen/v6, depsgraph)
- Flash drawn 2965-2976; capture frame = 2976-4 = **2972** (old exposure.py peak-4).
- B033 | Photograph drawn 2977-3046, world object, loc f3000 (-1.9053, 0.2589, 0.8227).
- 12 `Map pin | *` objects; pin world locs at f2972 read from dump (check script re-reads).

## Code (this job)
- `unit3-build/photo_reexpose.py` — Blender-side. Asserts print parent=None, pins drawn
  and finite at capture frame, hides print/viewfinder/Flash/photo_surface in memory only,
  kit Cycles preset final 1280x720 + draft 512x288 samples 1, writes PNGs + manifest.json
  (blend SHA, frame, camera matrix/lens/sensor, pin world locs, image SHAs). Never saves.
- `unit3-build/check_photo_reexpose.py` — plain-Python proof: capture frame re-derived
  from v6 Flash span; manifest pins vs GEN-dump pins projected <= 2 px; image/blend SHA
  binding; refuses missing frame/pin/NaN/empty evidence by name.
  `--selftest` PASS Dec 26: honest pass; shifted pins (10.9 px), NaN, empty, wrong frame,
  swapped image, camera-parented print all fail/refuse. Against today's GEN c01 dump
  (frames 1-842) it REFUSES: capture frame 2972 outside range — honest, not a pass.

## Render step (NOT run — C1 compare/draft owns the slot; never delay C1)
After C1 delivery, on the GEN blend that evaluates f2972 (C5 chunk blend; the c01
blend is chunk-scoped 1-842 and the script refuses if pins are not drawn there):

    flock -w 1200 render-slot/blender.lock timeout 1200 \
      ~/workspace/tools/blender-4.3.2/blender -b <GEN-C5.blend> --factory-startup -t 2 \
      --python-exit-code 1 -P unit3-build/photo_reexpose.py -- \
      --out-dir work/u3-photo-reexpose
    python3 unit3-build/check_photo_reexpose.py \
      --manifest work/u3-photo-reexpose/manifest.json \
      --gen <GEN dump prefix covering f2972> --ref unit3-build/dump-gen/v6
    # known-bad: same manifest with --gen unit3-build/dump-gen/v6 must FAIL
    # (old positions); if it passes, map-true-xy did not move pins and G2 is moot — say so.

## Apply step (after C1 compare pin; before C5 draft)
Not done here: editing spec/ or assets/u3_props.blend now could invalidate the C1
compare pin inputs / linked library under the saved c01 scene.
1. Pack `B033-exposure-final.png` into the `B033 | Photograph` material Exposure node
   (props library), draft image for draft builds; record capture_frame/capture_sha256
   on the material as old exposure.py did.
2. Spec entry naming the source, e.g. in spec/assets.json:
   `"photo_exposure": {"job": "U3-PHOTO-REEXPOSE", "blend_sha256": <manifest>,
   "capture_frame": 2972, "camera": <manifest camera>, "image_sha256": <manifest final>}`
   then re-pin any compare that traces assets.json.
