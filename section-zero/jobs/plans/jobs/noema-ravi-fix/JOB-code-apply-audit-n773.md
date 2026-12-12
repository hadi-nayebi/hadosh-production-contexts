---
id: N-773
beat: ALL
kind: CODE
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-773 CODE ALL apply-order dry-run results audit

Re-ran `apply_order_dryrun_n764.py` + read `JOB-code-apply-dryrun-n764.md`;
parsed new `patch-B015-twice-n759.json`, `patch-consolidated-fix-n762.json`,
`patch-voice-gaps-n765.json` (all valid JSON). No self-review; Ravi reviews.
Ravi-only: zero non-Ravi, one clip = hard FAIL — nothing here PASSes it.
`integrated/` untouched (dry-run hash check below; this job wrote only this file).

## Claim 1 — N-764 reproduces exactly, but its order is now stale

```
APPLY-ORDER DRY-RUN (N-764) order: N-742 -> N-743 -> N-746 -> N-741
N-742 writes=0 (no-op) · N-743 writes=38 effective=37 skipped_nochange=1
  beats_without_entry=['B007','B031']
  HAZARD B010 voice-10 asset='voice-10-revised' != voices.ravi='ravi-b010'
N-746 writes=3 effective=3 · N-741 writes=1 effective=1
exact write-write conflicts: 0 · beat overlaps: {}
virtual writes: 41 · integrated/ unchanged: True sha256=9f1104284ffa1b21
EXIT=0
```

Matches N-764 claim 1 verbatim. BUT the script hardcodes the old 4-patch set:
it does not parse N-759/N-762/N-765, so "0 conflicts" does NOT cover them.
Re-running it as-is after those landed gives false confidence — extend the
patch list/order before any real apply (claim 3).

## Claim 2 — new patches: parseable, but each changes order semantics

- **N-759 supersedes N-746** (`supersedes: patch-B015-twice-n746.json`, 5 ops:
  `beats[4].written.on_screen_text`, root cue `b015-twice-second`, add-node
  `twice-word-token`, create+register asset, root caption cue). Applying BOTH
  = duplicate/conflicting B015 writes (same written text, node, caption;
  different cue anchor: N-746 first-mention vs N-759 measured 2nd-'twice').
  Correct: REPLACE N-746 with N-759 in the sequence, never append.
  Blockers carried: asset `arithmetic-twice-word-glazed` does not exist
  (create+register first); cue onset TO-MEASURE on `ravi-b015`
  (provisional bound 78.912s only). Root-cue/caption ops also collide
  semantically with N-741's root captions key — N-741 still last, hashes
  regenerated after N-759 (not N-746).
- **N-762 is a patch-on-patch, not a sequential step** (3 ops: replace B010
  `voice-10` op in N-743, add missing B031 `voice-031` op in
  `b026-030.json audio_runs.audio-6[5]`, conditional B007 `voice-07`
  previous-null op; + B021–B025 `default_before` metadata correction).
  Its `before` values match ORIGINAL integrated, not N-743's after-state:
  if N-743's B010 op is forced through first, N-762's before-check fails;
  if N-743 skips it (before-mismatch, per N-750/N-762), N-762 then applies.
  Correct: MERGE N-762 into N-743 (replace/add ops by id) and apply once.
  In projection this closes N-764's hazards (B010 trap, B031 missing;
  B007 only under previous-null variant — Ravi ruling). Script still
  reports those hazards because it never reads N-762.
- **N-765 is not dry-run-parseable as writes** (40 entries, 8 actionable:
  3 hold/no-op, 5 `set_clip_end` trims — `voice-006` 23.85→23.565,
  `voice-b032-01..04` trims 0.47/0.165/0.48/0.64s). Entries carry clip ids
  + times but NO target file/path, so the N-764 extractor cannot key them
  for write-write conflict detection. Fields (clip end times) are disjoint
  from N-743/N-762 asset/voices fields, so no exact conflict expected, but
  beats overlap (B006/B032 voice swaps) and trims are gated on Ravi/player
  listen (23.2–23.9s, 198.6–210.8s; audible tail flips trim→hold+shift).
  Apply only after voice identity settled + listen; caption timings
  (N-741) must regenerate after trims too, not only after B015 split.

## Claim 3 — corrected order + remaining blockers (Ravi decides)

Proposed order: **N-742 (no-op) → N-743+N-762 merged → N-759 (replacing
N-746) → N-765 trims (post-listen) → N-741 last (`enabled:false`,
hashes/timings regenerated after N-759+N-765)**.

Blockers before any real apply: (1) extend dry-run script to parse
N-759/N-762-merged/N-765 (N-765 needs file/path per trim) and re-run —
current 0-conflict result is stale; (2) create+register
`arithmetic-twice-word-glazed`, measure `b015-twice-second` onset;
(3) Ravi rulings: B007 previous-null variant, N-741's 4 decisions +
4 fail-closed gates, N-765 listen gates, B021–B025 metadata handling;
(4) script limits from N-764 claim 3 still stand: inferred chunk targets
unconfirmed, `before` values not validated vs live chunks, no render /
player voice-identity audit; snapshot/rollback per N-758 still required.
Until applied + player-checked: plan_ready no, gaps_closed 0.
