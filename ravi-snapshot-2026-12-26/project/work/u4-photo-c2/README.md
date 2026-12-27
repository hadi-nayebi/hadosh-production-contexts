# U4-PHOTO-C2 prep: B040 photograph re-exposure for the whole-unit build

Prep only: no Blender run, live spec untouched (spec sha in proof.log).
Redo of the shortcut verdict in REV-U4-PHOTO-C2.md: final apply path
workable, pixel proof calibrated, steps exact and runnable.
Evidence: from PROJ `python3 work/u4-photo-c2/proof.py` (log proof.log) and
from PROJ `python3 work/u4-photo-c2/pixel_check.py --selftest`
(log pixel-selftest.log).

## Facts (all printed in proof.log / pixel-selftest.log)

- Print surface `Photo | Full frame` / material `B040 | Photograph` drawn
  f708-791 on the 1962 frames build basis (retimed print f699-782);
  viewfinder B040 f692-701, Flash f696-707.
- Capture f697 (retimed f688): derived, not a constant — last frame before
  shutter blades enter (coverage 0.0 at f696 and f697, 0.0556 at f698,
  1.0 at f701, clear again f705). Derived identically on the v3 dump and
  on the GEN C2 dump (frames 651 to 1328, bound to the C2 blend sha).
- Retime map derived from the real retime report pauses [[119, -9],
  [1290, -3]] through kit/retime_scene.py's own order_from_pauses:
  697 to 688, 708 to 699, 750 to 741, 791 to 782; 1962 to 1950 frames.
- `work/u4-photo-reexpose/` does not exist yet: no exposure is applied to
  any current Unit 4 blend, and the C2 blend has no photo-apply record, so
  the packed v3 picture is unproven there (check FAILs by name — correct).
- The existing U5 exposure (`work/u5-photo-reexpose/`, same capture f697,
  draft [512, 288] / final [1280, 720], image hashes match its manifest) is
  bound to a superseded C1 blend sha and is refused as stale for the
  current C1, C2 and retimed C2 blends alike. It must NOT be copied into
  `work/u4-photo-reexpose/`; re-expose from the whole-unit blend.
- Print placement warning: on the current GEN C2 dump the derived print
  quad at f750 is outside the still frame (TL 99.5, 419.5 in a [512, 288]
  still; proof.log `u4_gen_quad_off_frame`), so the pixel step below
  refuses by name there. The whole-unit build must place the print in
  frame before the pixel step can pass; never work around the refusal.

## Pixel proof (calibrated, shading-invariant)

`pixel_check.py` warps the print quad to the exposure size and judges
per-channel Pearson correlation (ZNCC, invariant to affine shading),
never mean-abs-diff: PASS iff corr_vs_exposure >= 0.70 and
corr_vs_exposure >= corr_vs_old + 0.10. Calibration on the real applied
Unit 3 print (draft/u3/c05/f_3010.png, quad derived from its dump,
f3010): corr 0.865 vs exposure, -0.072 vs the wrong-picture candidate,
at most 0.603 for flipped-quad orientations. Reviewer synthetic probe
(correct print blurred + darkened vs similar old picture): corr 0.993
vs 0.771 PASS; old-showing reverse 0.773 vs 0.993 FAIL; degenerate
old-equals-exposure FAIL. Quad corners are derived by
`quad_from_dump.py` from the evaluated dump + extraction surface record
(orientation TL=(-x,+y), TR=(+x,+y), BR=(+x,-y), BL=(-x,-y), asserted
against the mesh UVs at extraction), never invented.

## Exact application steps (whole-unit build, in this order)

Names are part of the steps; the whole-unit build uses exactly these:
whole blend `unit4-build/Picture-04-GEN-whole.blend`, pristine copy
`unit4-build/Picture-04-GEN-whole-preapply.blend`, retimed draft
`unit4-build/Picture-04-GEN-whole-retimed.blend`, final blend
`unit4-build/Picture-04-GEN-whole-final.blend`, retimed final
`unit4-build/Picture-04-GEN-whole-final-retimed.blend`, dump prefix
`unit4-build/dump-gen-whole/gen`.

Order matters: expose and apply on the 1962 basis whole-unit blend BEFORE
retiming. The manifest binds the pristine pre-apply blend sha and capture
f697; on an applied or retimed blend apply refuses stale (proven in
proof.log), which is why the pristine copy is kept for the final apply.

1. Build the whole-unit GEN blend (1962 basis) under the name above and
   dump it to the dump prefix above (evaluated dump whose sha256_before
   equals the blend sha; the re-expose script refuses otherwise).
2. Keep the pristine pre-apply copy (byte-identical, never overwritten):
   from PROJ `bash -c 'test ! -e unit4-build/Picture-04-GEN-whole-preapply.blend && cp unit4-build/Picture-04-GEN-whole.blend unit4-build/Picture-04-GEN-whole-preapply.blend && cmp unit4-build/Picture-04-GEN-whole.blend unit4-build/Picture-04-GEN-whole-preapply.blend'`
3. Re-expose (Blender, never saves; rig hidden in memory, sign proof,
   draft+final images, manifest.json):
   from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P work/u4-photo-c2/photo_reexpose_u4_whole.py -- --dump-prefix unit4-build/dump-gen-whole/gen --out-dir work/u4-photo-reexpose'`
4. Extract the old packed picture + surface record from the pristine copy
   (Blender, never saves; refuses if already applied or outputs exist):
   from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole-preapply.blend --factory-startup -t 2 --python-exit-code 1 -P work/u4-photo-c2/extract_old_packed.py -- --spec unit4-build/spec/photo.json'`
   Writes `work/u4-photo-reexpose/old-packed.png` and `old-packed.json`.
5. Apply draft exposure (saves the whole blend in place, packs image,
   writes its photo-apply record):
   from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P kit/photo_apply.py -- apply --spec unit4-build/spec/photo.json --kind draft'`
6. Verify the draft (all mandatory, all must pass before retime):
   - from PROJ `python3 kit/photo_apply.py check --spec unit4-build/spec/photo.json --kind draft --blend unit4-build/Picture-04-GEN-whole.blend`
   - Hash existence + chain (closes the kit hole below):
     from PROJ `python3 work/u4-photo-c2/hash_check.py --spec unit4-build/spec/photo.json --kind draft --blend unit4-build/Picture-04-GEN-whole.blend --pristine-blend unit4-build/Picture-04-GEN-whole-preapply.blend`
   - Draft still at f750 (print settled, inside f708-791), then derived
     quad + pixel check:
     from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=40; s.cycles.samples=1" -o work/u4-photo-reexpose/still-basis-#### -F PNG -f 750'`
     from PROJ `bash -c 'set -e; QUAD=$(python3 work/u4-photo-c2/quad_from_dump.py --dump-prefix unit4-build/dump-gen-whole/gen --surface-record work/u4-photo-reexpose/old-packed.json --frame 750 --still work/u4-photo-reexpose/still-basis-0750.png | sed -n "s/^quad //p"); python3 work/u4-photo-c2/pixel_check.py work/u4-photo-reexpose/still-basis-0750.png work/u4-photo-reexpose/B040-exposure-draft.png work/u4-photo-reexpose/old-packed.png --quad "$QUAD"'`
7. Retime the applied blend to the 1950 frames draft blend, then the
   mandatory retimed chain + pixel repeat (not optional). Do NOT run
   photo_apply check on the retimed blend: it is expected to FAIL there
   (blend_sha256_after is the pre-retime blend); hash_check is the
   retimed judgement. The retimed still is f741 (hash_check prints the
   mapped frame); its quad is derived from the basis dump at f750
   because retiming only renumbers.
   - from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole.blend --factory-startup -t 2 --python-exit-code 1 -P kit/retime_scene.py -- --pauses "[[119, -9], [1290, -3]]" --expect 1950 --out unit4-build/Picture-04-GEN-whole-retimed.blend'`
   - from PROJ `python3 work/u4-photo-c2/hash_check.py --spec unit4-build/spec/photo.json --kind draft --blend unit4-build/Picture-04-GEN-whole.blend --pristine-blend unit4-build/Picture-04-GEN-whole-preapply.blend --retimed-blend unit4-build/Picture-04-GEN-whole-retimed.blend --retime-report unit4-build/Picture-04-GEN-whole-retimed.retime.json --still-frame-basis 750`
   - from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole-retimed.blend --factory-startup -t 2 --python-exit-code 1 --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=40; s.cycles.samples=1" -o work/u4-photo-reexpose/still-retimed-#### -F PNG -f 741'`
   - from PROJ `bash -c 'set -e; QUAD=$(python3 work/u4-photo-c2/quad_from_dump.py --dump-prefix unit4-build/dump-gen-whole/gen --surface-record work/u4-photo-reexpose/old-packed.json --frame 750 --still work/u4-photo-reexpose/still-retimed-0741.png | sed -n "s/^quad //p"); python3 work/u4-photo-c2/pixel_check.py work/u4-photo-reexpose/still-retimed-0741.png work/u4-photo-reexpose/B040-exposure-draft.png work/u4-photo-reexpose/old-packed.png --quad "$QUAD"'`
8. Final queue only: apply the final exposure to a fresh copy of the
   pristine blend (same manifest; its sha is the manifest blend sha, so
   apply accepts), verify, retime, verify again. Never apply final to
   the draft-applied or retimed blend.
   - from PROJ `bash -c 'test ! -e unit4-build/Picture-04-GEN-whole-final.blend && cp unit4-build/Picture-04-GEN-whole-preapply.blend unit4-build/Picture-04-GEN-whole-final.blend && cmp unit4-build/Picture-04-GEN-whole-preapply.blend unit4-build/Picture-04-GEN-whole-final.blend'`
   - from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole-final.blend --factory-startup -t 2 --python-exit-code 1 -P kit/photo_apply.py -- apply --spec unit4-build/spec/photo.json --kind final'`
   - from PROJ `python3 kit/photo_apply.py check --spec unit4-build/spec/photo.json --kind final --blend unit4-build/Picture-04-GEN-whole-final.blend`
   - from PROJ `python3 work/u4-photo-c2/hash_check.py --spec unit4-build/spec/photo.json --kind final --blend unit4-build/Picture-04-GEN-whole-final.blend --pristine-blend unit4-build/Picture-04-GEN-whole-preapply.blend`
   - from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole-final.blend --factory-startup -t 2 --python-exit-code 1 -o work/u4-photo-reexpose/still-final-#### -F PNG -f 750'`
   - from PROJ `bash -c 'set -e; QUAD=$(python3 work/u4-photo-c2/quad_from_dump.py --dump-prefix unit4-build/dump-gen-whole/gen --surface-record work/u4-photo-reexpose/old-packed.json --frame 750 --still work/u4-photo-reexpose/still-final-0750.png | sed -n "s/^quad //p"); python3 work/u4-photo-c2/pixel_check.py work/u4-photo-reexpose/still-final-0750.png work/u4-photo-reexpose/B040-exposure-final.png work/u4-photo-reexpose/old-packed.png --quad "$QUAD"'`
   - from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole-final.blend --factory-startup -t 2 --python-exit-code 1 -P kit/retime_scene.py -- --pauses "[[119, -9], [1290, -3]]" --expect 1950 --out unit4-build/Picture-04-GEN-whole-final-retimed.blend'`
   - from PROJ `python3 work/u4-photo-c2/hash_check.py --spec unit4-build/spec/photo.json --kind final --blend unit4-build/Picture-04-GEN-whole-final.blend --pristine-blend unit4-build/Picture-04-GEN-whole-preapply.blend --retimed-blend unit4-build/Picture-04-GEN-whole-final-retimed.blend --retime-report unit4-build/Picture-04-GEN-whole-final-retimed.retime.json --still-frame-basis 750`
   - from PROJ `bash -c 'flock -w 1800 render-slot/blender.lock ~/workspace/tools/blender-4.3.2/blender -b unit4-build/Picture-04-GEN-whole-final-retimed.blend --factory-startup -t 2 --python-exit-code 1 -o work/u4-photo-reexpose/still-final-retimed-#### -F PNG -f 741'`
   - from PROJ `bash -c 'set -e; QUAD=$(python3 work/u4-photo-c2/quad_from_dump.py --dump-prefix unit4-build/dump-gen-whole/gen --surface-record work/u4-photo-reexpose/old-packed.json --frame 750 --still work/u4-photo-reexpose/still-final-retimed-0741.png | sed -n "s/^quad //p"); python3 work/u4-photo-c2/pixel_check.py work/u4-photo-reexpose/still-final-retimed-0741.png work/u4-photo-reexpose/B040-exposure-final.png work/u4-photo-reexpose/old-packed.png --quad "$QUAD"'`

If the pristine copy is missing or its sha no longer equals the manifest
blend_sha256 (hash_check refuses by name), STOP: do not apply the stale
manifest to any blend. Re-expose from the final blend and redo the
extraction/apply/verify steps against the new manifest.

## Known-bads probed (all refused/failed by name, proof.log + pixel log)

Missing apply record (live C2 state), wrong kind, capture f698, capture
bool, final resolution in draft slot, stale blend/spec sha, old_image
naming the exposure, wrong material, extra/missing record keys, stale
U5 exposure against every current blend, final apply on applied/retimed
sha, quad off-frame / record sha mismatch / frame outside dump / surface
missing, hash chain with absent manifest / absent image / absent
old-packed / retime src mismatch / dropped still frame, pixel flipped
quad / old-showing / degenerate old / missing old / constant old.

## Hole found (named, procedurally closed by hash_check.py)

`kit/photo_apply.py check` passes a synthetic good record while
`work/u4-photo-reexpose/` is absent: manifest/image existence and hashes
are judged only if the files exist. Until the kit check refuses missing
files by name (owner U4-PHOTO-APPLY-CHECK-FIX, scheduled between units),
the hash_check.py steps above are mandatory, not optional. Also the apply
record's job field is hard-coded `U3-PHOTO-APPLY` in kit/photo_apply.py;
judge the record by its bindings, not that field.

## Readiness

Ready for the whole-unit build: re-expose + extraction scripts prepared
and compile-checked, capture/presence/staleness/chain/pixel behaviour
proven in plain Python on existing blends, dumps and the real Unit 3
applied draft still. Remaining at build time: the Blender sessions
above (blender.lock admission), print placed in frame (quad refusal
above), still pixel checks. No spec change needed.
