# UPDF-APPLY-U01-13 (row 7192) — sign node ids transformer → language-models

- DONE (JSON ids only, revertible): in `system/scenes/section-zero/b001-005.json`
  `b8-transformer` → `b007-sign-language-models`,
  `transformer-warm` → `b007-sign-warm`,
  `handoff-transformer` → `b007-sign-handoff`,
  `crt-screen-the-transformer` → `crt-screen-language-models`.
  Diff = exactly those 4 id lines (evidence diff.txt). Assets already
  `upright-language-models` / `-warm`; picture unchanged.
  TARGET-FILE CORRECTION: all 4 ids live in b001-005.json;
  b006-010.json already had 0 transformer ids and is byte-identical
  pristine vs root, so only b001-005 was enqueued (enqueuing b006
  unchanged would be a spool==base no-op). playbook_defects=1.
  No references to the old ids existed anywhere in the joined scene
  (root final + fragments): exact quoted counts 0 for all 4 after the
  rename; new ids each exactly 1. Root-final prose notes mentioning
  `upright-transformer-warm` are asset history, not node refs, untouched.
  The `why` prose "TRANSFORMER lettering rises…" in b001-005 was left
  as-is: this row is ids-only; a prose fix is a separate atomic change.
- Base/pristine: work/7192-pristine + work/7192-root copied from
  work/inbox-val before editing; blob shas hash-equal to staging rem
  (b001-005 8fbb5f9e, b006-010 19b24486, root final a9421b0d).
- Queued once: `1797151596830-UPDF-APPLY-U01-13` (stage_writer enqueue
  --base-from work/7192-pristine); spool blob fcde434a != base
  8fbb5f9e, hash-checked in STAGE_QUEUE + spool file. 0 GitHub calls,
  live branch untouched.
- CHECK grep: transformer ids b001-005 4 → 0, b006-010 0 → 0;
  b001 ids 239, unique 239, all 4 new ids present (check.txt).
- CHECK validator --no-smooth: sorted-identical pristine vs root,
  21 pre-existing errors / 37 warnings both, 0 new, none naming the
  sign ids. Stock validator crashes identically on both trees
  (unit range B087-B094.10 not in beat order); a scratch-only guard
  was applied to both work-tree copies (not enqueued) to run it.
- CHECK identity render 27.5–30.0 s: frames 825–900 at 30 fps,
  1280×720 PNG md5, pristine vs root 76/76 identical
  (identity-pristine.txt / identity-root.txt).
- Evidence: plans/jobs/UPDF-APPLY-U01-13/ (diff.txt, check.txt,
  validator-7192-{pristine,root}.txt, identity_png.py,
  identity-{pristine,root}.txt).
