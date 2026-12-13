# STAGE3229 v2 — LAYER-B059-1 rejection diagnosis (cycle2300, local only)

Rejected entry `10da1534bc50`, 2026-12-12 22:59:22 EST, validator errors
0 -> 23 with the fragment: plans/stage_inbox/_rejected/LAYER-B059-1.md
No validator pass is claimed. The validator state on record is 23 errors.
json_writes=0 this cycle. plan_ready=no.

## Exact diagnosis: base fragment vs added key

Mechanical diff of the submitted fragment against the current sz-next
b056-060 base (blob `d59f1bab`): exactly one difference.

- Added: `beats[B059].visual.space_layer` =
  "LAYER-B059-1 settled: b059-void computer-void plate is first visual
  layer, node time 380.490854-387.218333 = film 382.624187-389.351666,
  covering B059 exactly with no black gap at either seam; skeleton black
  stays behind the void, no second plate added;
  plans/context/B059.md:358, plans/context/B059.md:471,
  plans/context/B059.md:735"
- Everything else is identical to base: `_readme`, all other beat fields,
  `nodes`, `assets`, `audio_runs`. The added value is a plain string: it
  carries no beat start/end, no node, and no asset reference.

Attribution of the 23 errors:

- From the added `space_layer` key: **0 of 23**. A string with no times
  and no asset references cannot trigger a contiguity or missing-file
  error, and removing it returns the fragment to base unchanged.
- From the base fragment as landed whole: **23 of 23**. Every trigger
  named in the rejection (beat times, asset entries) already exists
  byte-identical in the base. "Zero new relative to base" is true but
  irrelevant to the gate: the validator compares against the live scene
  (0 errors), and landing this whole fragment against live produces 23.
  The base fragment is simply not yet landable against live, regardless
  of this row's one key.

## The named errors, counted

The rejection text enumerates 12 of the 23 errors; the remaining 11 are
not enumerated in the text on record
(plans/stage_inbox/_rejected/LAYER-B059-1.md), so they cannot be
individually attributed here and are not guessed at. Structurally they
also sit in the base, per the one-key diff above.

Contiguity (2 named, both at the fragment's outer seams, none internal):

- B056 starts 362.966062 but live B055 ends 368.063: overlap of
  368.063 - 362.966062 = 5.096938 s.
- B061 starts 400.598 but B060 ends 396.05752: gap of
  400.598 - 396.05752 = 4.54048 s.
- Internal seams are exact: B056 end = B057 start = 369.822687,
  B057 end = B058 start = 375.551312, B058 end = B059 start = 382.624187,
  B059 end = B060 start = 389.351666 (delta 0 at each). B059 itself is
  [382.624187, 389.351666] and is not named in any error.

Missing asset files (10 named):

- The fragment's `assets` table has **24 entries**: 5 voice
  (`ravi-b056`..`ravi-b060`), 5 skeleton captions
  (`skel-cap-b056`..`skel-cap-b060`), and 14 computer-picture entries
  (b057: 5, b058: 4, b059: 1, b060: 4).
- Named missing in the rejection: **10 of the 24** — all 5 b057 entries
  (`b057-chip-houseboat`, `b057-chip-cutter`, `b057-label-size`,
  `b057-label-age`, `b057-label-speed`), all 4 b060 entries
  (`b060-label-patrol`, `b060-label-home`, `b060-label-sport`,
  `b060-label-transport`), and 1 b058 entry (`b058-wire-houseboat`).
- The other 4 computer entries (`b058-wire-cutter`, `b058-label-home`,
  `b058-label-patrol`, `b059-slot-question`) are not named in the
  rejection text; with 11 errors unenumerated, their file status is
  unknown from this record and is not claimed either way.
- No B059 asset is named missing. The B059 background itself is already
  settled in base: `b059-void` is the first visual layer covering the
  beat exactly (plans/context/B059.md:358, plans/context/B059.md:471,
  plans/context/B059.md:735).

## Decision: do not resubmit until the base is landable

The objectively correct fix for this row is **do-not-resubmit**, not an
edit in place:

1. Deleting `beats[B059].visual.space_layer` (the only revertible edit
   this row owns) returns the fragment to base and still yields the same
   23 errors against live. It fixes nothing.
2. Repairing the 23 inside this entry would mean either (a) deleting the
   10+ named asset entries and the nodes that reference them — destroying
   the landed B057/B058/B060 picture layers to make a B059 background
   note pass — or (b) moving B056 start 362.966062 -> 368.063 and/or
   B060 end 396.05752 -> 400.598, which breaks the exact internal seams,
   node windows, and audio placement of five beats. Both are destructive,
   out of this row's scope, and would falsify other rows' work.
3. The errors belong to their owning rows: the missing computer-picture
   files must land in the live tree, and the B055/B056 and B060/B061 seam
   times must be reconciled by the rows that own those beats.

Resubmit condition (all three, then the identical one-key entry):
the named missing asset files exist in live, the 11 unenumerated errors
are identified and cleared, and both outer seams are contiguous
(B055 end = B056 start; B060 end = B061 start). The resubmitted change
stays exactly the single `beats[B059].visual.space_layer` string quoted
above; reverting it is deleting that one key, nothing else.

## State

- json_writes=0 this cycle (no honest resubmit exists; no fragment edited).
- plan_ready=no.
- Validator: 23 errors on record, no pass claimed or fabricated.
- B059 space layer content remains correct as settled
  (plans/context/B059.md:358, plans/context/B059.md:471,
  plans/context/B059.md:735); it is blocked by base landability, not by
  its own content.
