---
id: N-777
beat: B001-B035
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

# N-777 CODE B001-B035 combined-patches simulation

Python in-memory simulation vs `integrated/` read-only, order per
N-773: N-743+N-762 merged -> N-759 -> N-765 trims. No apply, no
self-review; Ravi reviews. `integrated/` hash unchanged
(`4487864b9e82fa01` before=after). Ravi-only: zero non-Ravi, one
clip = hard FAIL.

## Claim 1 — merged voice patches: 0 exact conflicts, strict 41/41 core

Base integrated: strict core (`asset==voices.ravi AND hadi==null`)
3/41; with `previous==null` also required: 2/41.
Merged ops: N-743 38 entries, N-762 replaces its B010 `voice-10`
op and adds B031 `voice-031` (39 ops; 40 with conditional B007).
Every op id matched exactly one clip and every `before`
(asset+voices) matched integrated exactly — 0 before-mismatches,
0 duplicate ids. Result: **strict core 41/41, zero failures**.
Previous-null variant: **40/41** (only `voice-07`
`previous='voice-07-take'`) without N-762's conditional B007 op,
**41/41** with it — Ravi ruling still required.
Hazards, not conflicts: 25 N-743 entries carry `path: null` and
one (`voice-14`) a symbolic `audio_runs.audio-3[id=voice-14]`
path, so targets were resolved by clip id, not path — an apply
script keying on path would fail/skip them. Note N-762 is a
patch-on-patch: applied standalone (no N-743 base) it reaches
only ~5/41 strict; the merged reading above is the N-773 order.

## Claim 2 — N-765 trims compose cleanly; N-759 does not (blockers)

N-765: all 5 `set_clip_end` trims (`voice-006`,
`voice-b032-01..04`) matched current clip ends exactly; after
trimming, voice-clip overlaps go 5 -> **0**; 3 holds are no-ops.
Trim writes (`time[1]`) are field-disjoint from merged voice
writes (`asset`/`voices`) despite B006/B032 beat overlap — 0
write-write conflicts. Still gated on Ravi/player listen
(23.2-23.9s, 198.6-210.8s); entries carry no file/path.
N-759: parent path verified (`station-yacht > folding-rule`,
children end `...matching-brass-span-2, registered-pin` — so
"append after matching-brass-span-2" needs an insert index, not
append). Blockers confirmed in simulation: asset
`arithmetic-twice-word-glazed` absent from chunk and root
assets; cue `b015-twice-second` absent from root cues and its
value is a TO-MEASURE string, not a numeric onset; caption cue
anchors to that unresolved cue. New conflict found:
`beats[4].written.on_screen_text` is currently a list
`['galleon','yacht','anything','2','4','8']`, but N-759's add
op value is the bare string `"twice"` — append-vs-replace is
ambiguous and a naive set would destroy the existing labels.
N-759 fields are otherwise disjoint from voice/trim writes
(B015 `voice-15` in N-743 is a no-change entry).

## Claim 3 — verdict: strict projection PASS, combined apply FAIL

Exact write-write conflicts across all three patches: **0**.
Final strict voice count: **41/41 core; 40/41 previous-null
(41/41 if Ravi approves the B007 conditional op)**.
Overall **FAIL / not apply-ready**: N-759 asset + measured cue +
`on_screen_text` append semantics unresolved, N-765 listen gates
unmet, B007 previous-null ruling open, 25 null paths need
id-based targeting confirmed, and no player voice-identity audit
has run. Nothing here PASSes Ravi-only until applied and
player-checked; plan_ready no, gaps_closed 0.
