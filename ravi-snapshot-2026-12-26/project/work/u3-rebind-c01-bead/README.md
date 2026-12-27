# U3-REBIND-C01-BEAD — c01 rebuilt/re-dumped/re-pinned/redrawn/re-recorded on the bead fix

Dec 26 2026. Skills: worker_build, section_zero_unit_upgrade.
Cause: bead fix (U3-BEAD-ON-ARROW, reviewed right way) changed u3_props.blend,
arrows.json, intended-differences.json, compare_gen_u3.py; c01 manifest + pin stale
(before.log: pin script/arrows/intended stale, manifest u3_props stale, rest fresh).

Done, in order (Blender under render-slot/blender.lock, heavy plain-Python under cpulock):
1. Dry run c01 PASS (dry-c01.log).
2. Rebuilt `unit3-build/Picture-03-GEN-c01.blend` from spec `--range 1-842`
   (build-c01.log rc 0; arrow children [] in this range; composition bad 22 =
   known B033/Flash camera-children class, information only).
   Blend SHA 223247883094… (was 08698d12057a…).
3. Re-dumped `unit3-build/dump-gen` gen 1-842 (dump-c01.log: keys 1582,
   channels 1238, not_evaluated 0).
4. Every-frame compare + re-pin via `draft/pin_compare.py … --chunk c01 --write`
   (pin-c01.log: honest PASS frames [1, 842], 5 inputs).
5. Redrew draft step3/40%/samples1 through draft/render_chunk.sh
   (draft-c01.log: 281 frames, draft-frames PASS; slot-busy retries rc 3 while
   the c02 rebind held Blender, then drew).
6. Recorded every-frame-compare PASS (fails 0, frames 1-842, camera worst
   0.0278 px) and unit-gate PASS (G0/G8/G9/G10/G11/FONT) with no caller command
   for the required check (record-c01.log).

Proof: from PROJ `python3 work/u3-rebind-c01-bead/verify.py` -> ALL OK
(verify.log): 281 frames f_0001..f_0841; manifest fresh incl. u3_props
a81f68da; pin fresh script+5 inputs, pinned_by this job; all three film checks
PASS bound to current manifest+blend; dump header binds rebuilt blend;
bead rim/core drawn 0 frames in 1-842 (story order: bead first drawn f3926);
delivered C5 files frozen (b31cc73c/e3131006/bd0e7da9 unchanged);
hostile mutated pin input and pre-fix library hash in manifest copies both
read stale by name. No manifest/pin hand-edited.

Limits: delivery/joined assembly is DAILY-U3-C6 after all five rebinds;
composition bad 22 stands as the known camera-children class, compare is the
film judge. Queue time: cpulock/blender.lock waits beside sibling rebinds
dominated elapsed time (est 15 min work, ~35 min wall).
