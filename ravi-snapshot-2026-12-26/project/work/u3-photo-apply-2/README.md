# U3-PHOTO-APPLY-2 — remove invented `slot_index` (must-fix only)

Review REV-U3-PHOTO-APPLY (shortcut, one must-fix): `kit/photo_apply.py`
DATA-link path used `slot.slot_index`, which real bpy `MaterialSlot` lacks
(link/material/name only); the builder's `FakeSlot` invented it, so the first
real C5 apply would crash with an unnamed `AttributeError` on the expected
DATA path. Probe: `work/rev-u3-photo-apply/probe.log`.

## Fix
- `kit/photo_apply.py`: slot index now comes from
  `enumerate(ob.material_slots)` at collection time; `(ob, index, slot)`
  tuples; DATA assignment and the DATA-linked-linked-mesh refusal use the
  enumerated index. Comment names the real RNA.
- `kit/test_photo_apply.py`: `FakeSlot` drops `index`/`slot_index`, carries
  only `material`/`link`/`name` (real RNA), so every apply case now proves
  no reliance on an invented attribute. New case: DATA-linked photo material
  in slot 1 behind another material — slot 1 replaced by enumeration,
  slot 0 untouched, check PASS. (Slot 0 alone could not distinguish
  enumeration from a hard-coded 0.)
- Archive item `already_applied` record not folded in (not required;
  fail-closed, unreachable honestly per review).

## Proof (re-run right before code-done)
- from PROJ `python3 kit/test_photo_apply.py` — 36 PASS, FAILURES none
  (was 34; +2 slot-1 cases), log `work/u3-photo-apply-2/test.log`.
  Includes honest DATA apply with no `slot_index` anywhere (the reviewer's
  known-bad) and DATA-linked linked mesh refused by name.
- `grep slot_index kit/photo_apply.py kit/test_photo_apply.py` — no hits.
- Both files parse under Blender's bundled python3.11
  (`work/u3-photo-apply-2/parse.log`).
- Pre-edit copies beside this file; diff confined to the lines above.
  No chunk manifest/pin binds these files (verified at REV-U3-PHOTO-APPLY),
  so c01–c04 do not stale. Library untouched.

## Limits
- Still no real Blender session run (Ravi admits; C5 builder's first apply
  is the live proof). Unproven shapes refuse by name.
