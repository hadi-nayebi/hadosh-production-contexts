# Unit 4 spec fill (U4-SPEC-FILL)

Regenerate, cwd = project root, in this order: make_skeleton.py; check_skeleton.py --freeze; extract_spec_u4.py (under cpulock); apply_c1_decisions_u4.py; check_skeleton.py --freeze-rules; check_skeleton.py (live + mutants, log work/u4-spec-fill/check_skeleton.log).

## Reconcile vs dump (work/u4-spec-fill/reconcile.py, log work/u4-spec-fill/reconcile.log)
- dump objects 1376 = kept 1135 + deleted 100 + excluded 141 (kit-built arrows/grid/leaders).
- kept 1135 = static_set 636 (linked workshop set) + dictionary 39 + u4_props 459 (equal to U4-ASSETS groups.json members 459) + camera 1.
- layout objects 1132 = kept 1135 - dropped 3 (decision SO-6 right-angle objects); layout names not in dump 0.
- anim channels 565, static 284, look 403, decimated 53, hide objects 408, always_visible 711, always_hidden 13.
- C1 decisions: spec 31, kit 26, declared 5, pending 18, none 4 (spec/DECISIONS-APPLIED.json).
- intended differences 29; boats_map rows 13 (cutter rows 1, the rest are the Unit 3 GEN rows).
- owned TODO rows 21: U4-RIG-FILLS 14, ROUNDTRIP 2, U4-PHOTO-C2 2, LOCK-U3 1, U4-GEN-INPUTS 1, U4-COMPARE-GATE-AUDIO 1 (spec/TODO-FILL.tsv).

Measured deviations from older files (shutter sample, preceding-frame count, Unit 3 boat arrow lengths, baked channels still dense) are recorded with their numbers in unit4-build/proof/spec-fill-audit.json and spec/DECISIONS-APPLIED.json, not here.

Pending C1 items and kit gaps: see spec/DECISIONS-APPLIED.json (disposition pending, each names its owner).
