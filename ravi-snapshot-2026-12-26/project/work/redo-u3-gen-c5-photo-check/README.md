# REDO-U3-GEN-C5-PHOTO-CHECK

Redo of the one REV-U3-GEN-C5 must-fix, scope exactly as the reviewer wrote
it. No film redraw, no Blender session.

## Cause

`unit3-build/check_photo_reexpose.py` required manifest `blend_sha256` ==
GEN dump header `sha256_before`. The exposure is rendered from the
pre-apply blend (`4d37ea4b…`), `kit/photo_apply.py apply` rewrites the
blend, and the builder correctly re-dumped from the applied blend
(`1704572d…`) so dump header, compare pin and draft manifest bind it. The
derived check therefore PASSed pre-apply and FAILed at the code-done
state (`before.log`: 12 pins 0.0000 px, then `FAIL: manifest blend_sha256
!= GEN dump source sha256`, rc 1) — a correct chunk held by its own
check on any later re-run.

## Fix (only `unit3-build/check_photo_reexpose.py`; pre-edit copy beside)

New `blend_binding_problems(manifest, gen_header, apply_record='discover')`,
called from `judge()`:

- Pre-apply: manifest blend == GEN dump SHA directly, as before.
- Applied (the two differ): accepted only through the photo-apply record
  `kit/photo_apply.py` writes beside the GEN dump's source blend
  (`<source>.photo-apply.json`, discovered from the dump header `source`;
  a dict may be given for plants, `None` = explicitly no record):
  manifest `blend_sha256` == record `blend_sha256_before` AND GEN dump
  `sha256_before` == record `blend_sha256_after`.
- Wrong before, wrong after, swapped, missing/malformed/non-object
  record, undiscoverable record, and a GEN header carrying no
  `sha256_before` (all sealed dump headers carry one; without it the
  binding is unproven) each FAIL by name. No spelling list: the two SHA
  equalities are the whole mechanism.
- The check script is not in `draft/u3/c05/manifest.json` inputs
  (verified: no `check_photo_reexpose` in the manifest, blend
  `1704572d…`), so no chunk re-draw or re-pin is owed.

## Proof (re-run right before code-done; logs beside)

From PROJ `python3 unit3-build/check_photo_reexpose.py --manifest work/u3-photo-reexpose/manifest.json --gen unit3-build/dump-gen-c05/gen --ref unit3-build/dump-gen-c05/v6`
— the U3-GEN-C5 derived command at the code-done state: PASS, 12 pins
0.0000 px (`derived-rerun.log`). Before the fix the same command FAILed
(`before.log`).

From PROJ `python3 unit3-build/check_photo_reexpose.py --selftest`
— SELFTEST PASS 27 cases (`selftest.log`), including 9 new applied-binding
cases: honest record PASS; wrong-before, wrong-after,
swapped-before-after, no-record, missing-after, non-object record,
bool-before and undiscoverable record FAIL by name.

From PROJ `python3 work/redo-u3-gen-c5-photo-check/probe.py`
— PROBE ALL PASS, 36 cases on live shapes (live manifest/header/record,
in-memory plants only) plus the ops known-bad catalogue on the binding
helper: `assert_all_fail` PASS, 67 mutants killed, 19 surviving allowed
equivalent with reasons in the probe (source-path mutants are unread when
the record is given and the discovery path is probed directly;
record-deleted wrapper mutants discover the honest live record while a
truly absent record file FAILs by name; extra-entry mutants in rich
documents whose named fields only are read), 13 shapes not applicable
(no numeric/span/matrix/container field in the binding input)
(`probe.log`).

Heavy commands ran under `render-slot/cpulock --job
REDO-U3-GEN-C5-PHOTO-CHECK`.

## Named limits

- The binding proves the record links the exposure's blend to the dumped
  blend; it does not re-judge the record's other fields (kind, image,
  spec, capture frame) — that is `kit/photo_apply.py check`, recorded
  beside the draft as `photo-apply` and already PASS.
- A hand-written record with the two correct SHAs would pass this check;
  that is the accident-guard family, not forgery-proofing (the SHAs
  themselves bind the exact blend bytes on both sides).
