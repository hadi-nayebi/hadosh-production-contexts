# SYS-AUDITOR-WIP-UNDER-REVIEW

Task: auditor WIP rule counted code-done builds whose review is already
running as "awaiting review". Count only code-done builds with no running
review; show under-review separately. Boundary: drift_check WIP rule only,
other rules out of scope. Report-tier only; nothing in front of
Blender/drafts/delivery; chunk pins/manifests/delivery untouched.

## Cause

`focus.wip_stages` (the one source for drift r_wip, the constraint strip
and the launch gate via `awaiting_review_count`) put every code-done job
in `awaiting_review`. Dec 25 20:48: 5 listed, 4 already under running
reviews (one bundle of 3, one single), 1 truly waiting; the finding
ordered reviews that were already running.

## Change (OPS, pre/ copies beside this file)

- `focus.py`: `running_review_targets(reg)` — ids a RUNNING review
  (`_is_review`: type review or REV- id) is reviewing, from declared
  `reviews`/`review_of` (live shapes: list of ids; comma-joined string,
  46 in register; review_of plain string), or the REV-<base> convention
  only when nothing is declared. Malformed declarations (42, [42,None],
  dict) cover nothing; scheduled/done/code-done reviews cover nothing; a
  running build naming `reviews` is not a review. `wip_stages` gains
  `under_review`; `awaiting_review` is code-done with no running review.
  A malformed register (not a dict / jobs not a list / entry not a dict)
  refuses by name (`wip register: ...`) instead of counting empty stages.
- `drift_check.py` r_wip: awaiting finding and the single-cap breakdown
  name under-review separately; the order names only truly awaiting jobs.
- `constraint_panel.py`: `stages()` carries `under_review` +
  `under_review_ids`; strip line appends `· Under review N` when N > 0
  (format unchanged at 0); diag problem names it separately.
- `test_drift.py`: `_wip_under_review_table` — awaiting x under-review
  0..5 enumeration (counts exact; finding fires iff awaiting > cap),
  coverage shapes, non-coverage shapes, hostile registers.
- `worker_ops` skill: one lesson line.

Consumers of the corrected count (rule 2): drift r_wip + r_mix gate,
dashboard launch gate, constraint strip/diag — all read
`wip_stages`/`awaiting_review_count`, so all move together.
`throughput.py` awaiting_review (code-done in its window) is a different
metric, out of boundary, unchanged.

## Proof (heavy steps under cpulock)

- Known-bad first (`before.log`, rc 1): live shape 5 code-done / 4 covered
  read awaiting 5, WIP finding ordered the already-running reviews.
- Probe (`probe.py`, `proof.log` ALL PASS, re-run right before code-done):
  live shape awaiting [B4], under B0..B3, no finding; 4 awaiting + 2 under
  fires once naming both, order excludes covered; comma-string /
  review_of / REV- prefix cover; scheduled/done/code-done review, running
  build, reviews=42/[42,None]/dict, other-target, targetless review do
  not cover; enumeration awaiting x under 0..5; hostile registers refuse
  by name.
- Derived: from OPS `python3 test_drift.py` ALL PASS (21 rules, 42 cases,
  `test-drift.log`); from OPS `python3 test_constraint.py` 22/22 ALL PASS
  (`test-constraint.log`).
- Live register at code-done: in_progress 5, awaiting_review [],
  under_review [KIT-PREFLIGHT-CHUNK-ALLOW] (its review running) — the
  exact shape that used to read awaiting 1.
- Known-bad catalogue: not applicable as a pass/fail check — no check
  built; this is a stage classifier whose mutants (status/id edits)
  legitimately move jobs between stages. Hostile shapes probed directly
  above.

## Named limits

- `roles/test_roles_fix.py` 110/111: sole FAIL is LIVE-5 order-template
  classification (3 unclassified templates, all present in pre/ copies,
  none added here); owner `SYS-ROLES-FIX-LIVE5-TEMPLATES` scheduled.
- A running review covering a build outside focus still marks it
  under_review (coverage is a fact about the review, not the lane).
- Throughput's awaiting_review unchanged (different metric, see above).
