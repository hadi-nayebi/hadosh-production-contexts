# REDO2-U3-GEN-C5-PHOTO-CHECK

Redo of the one REV-REDO-U3-GEN-C5-PHOTO-CHECK must-fix, scope exactly as
the reviewer wrote it. No film redraw, no Blender session.

## Cause

`blend_binding_problems` in `unit3-build/check_photo_reexpose.py` guarded
the GEN-header SHA (non-empty string, refused by name) but not the
manifest side: manifest `blend_sha256` and record `blend_sha256_before`
both missing / both empty / both int `7` / both the same list compare
equal, so the unproven binding PASSed vacuously (`before.log`: reviewer
probe 6/10, the 4 vacuous PASSes).

## Fix (only `unit3-build/check_photo_reexpose.py`; pre-edit copy beside)

- Manifest `blend_sha256` must be a non-empty string, else
  `FAIL: manifest carries no blend_sha256 (%r); the blend binding is
  unproven` — before any equality is judged.
- Each record SHA compared (`blend_sha256_before`,
  `blend_sha256_after`) must likewise be a non-empty string, else
  `FAIL: <record> carries no blend_sha256_before/after (%r); ...` by
  name; a non-empty string that differs keeps the previous mismatch
  message. GEN-header guard unchanged. No spelling list, no hex/length
  rule beyond the reviewer's non-empty-string scope.
- Selftest gains the known-bads: both-before-missing / -empty / -int /
  -list, plus record-empty-before / record-empty-after.
- The check script is not in `draft/u3/c05/manifest.json` inputs
  (verified: 0 matches), so no chunk re-draw or re-pin is owed.

## Proof (re-run right before code-done; logs beside)

From PROJ `python3 unit3-build/check_photo_reexpose.py --manifest work/u3-photo-reexpose/manifest.json --gen unit3-build/dump-gen-c05/gen --ref unit3-build/dump-gen-c05/v6`
— derived command at the code-done state: PASS, 12 pins 0.0000 px
(`derived-rerun.log`).

From PROJ `python3 unit3-build/check_photo_reexpose.py --selftest`
— SELFTEST PASS 33 cases (`selftest.log`), including the 6 new
vacuous-equality / record-guard cases.

From PROJ `python3 work/redo2-u3-gen-c5-photo-check/probe.py`
— PROBE ALL PASS, 45 cases on live shapes (prior 36 + both-before
missing/empty/int7/list/bool/dict + record before/after guard cases;
in-memory plants only) plus the ops known-bad catalogue:
`assert_all_fail` PASS, 67 mutants killed, 19 surviving allowed
equivalent with reasons in the probe, 13 shapes not applicable
(`probe.log`).

From PROJ `python3 work/rev-redo-u3-gen-c5-photo-check/probe.py`
— reviewer's own probe now ALL PASS 10/10 (`reviewer-probe.log`;
before the fix 6/10, `before.log`).

Heavy commands ran under `render-slot/cpulock --job
REDO2-U3-GEN-C5-PHOTO-CHECK`.

## Named limits

- Non-empty string is the whole guard (reviewer scope): a wrong but
  non-empty SHA still FAILs by the equality mismatch; record kind /
  image / spec / capture remain `kit/photo_apply.py check`, already
  PASS beside the draft.
- A hand-written record with the two correct SHAs passes — accident
  guard family, as before.
