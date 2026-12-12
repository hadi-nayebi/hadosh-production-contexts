---
id: N-423
row: DOC-SHIFT-LIST
beat: B059-B064
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-shift-list-n423.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:33"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-423 DOC B059–B064 field-level shift list proposal (read-only grep/read, no code run)

ARC: purpose-reorder setup (B059) → purpose regroup/close (B060–B061) → delta step, houseboat→house (B062–B064). Proposal only, implementing the field-level shift list required by N-399 claim 1/2; Ravi signs/amends and names the authoritative clock before any field is moved. Never self-reviewed.

## Proposed shift list (staged clock → J0118 clock, +10.490s where evidenced)

| Beat | Evidenced staged → J0118 (beat window; placed Ravi voice anchor) | SHIFT +10.490s (absolute-time fields only) | DO NOT SHIFT |
|---|---|---|---|
| B059 | 387.188–394.465 → 397.678–404.955; voice-b059 397.778–404.158 (N-319, N-415) | Staged `nodes.*`/`signals.*`/`cues.*`/`tracks.*` times (chips, pulses, axes-exit keys) and any staged `beats[].start/end`, `audio_runs` voice start/end copied from the staged fragment | Durations, gain 0.861, voice offset +0.10s from beat start, relative pulse offsets, ids/src, narration, motifs [M11], geometry/positions |
| B060 | Staged/brief 394.465–402.515 only (N-320); **no J0118 placed window/voice evidenced in sources read** | **NOTHING — BLOCKED.** No +10.490s by extrapolation (N-399 claim 2) | Everything, pending evidence (claim 2) |
| B061 | Brief JSON 402.515–411.152 (N-321); plan scene clock 399.812–408.478 is a *separate* +2.703s plan→brief conversion | **NOTHING on the +10.490s list — BLOCKED** (N-399 claim 2). The +2.703s plan-row conversion (e.g. cruise entry/word rows) must not be conflated with, or stacked under, a staged→J0118 shift until B061's J0118 window is read | Everything on this list, pending evidence; plan rows keep their own labelled conversion |
| B062 | 411.152–418.129 → 421.642–428.619; voice-b062 421.742–427.822 (N-322, N-415) | Staged node/label/pulse times (incl. pulses ~414.55/416.35 → ~425.04/426.84), staged `beats[].start/end`, staged voice placement if copied | Durations, gain, +0.10s voice offset, relative offsets, ids/src, narration, motifs; Hadi variant (`review/voice/62.wav`, "P063 adds the hadi variant") excluded, never shifted into Ravi-only |
| B063 | 418.129–425.455 → 428.619–435.945; voice-b063 428.719–435.149 (N-323, N-415) | Staged `nodes/signals/cues/tracks` times (copy-to-origin/growth keys), staged `beats[].start/end`, staged voice placement if copied | Durations (7.326s beat), gain, +0.10s offset, relative offsets, ids/src, narration; motifs [] gap is a tag fix, not a shift |
| B064 | 425.455–431.991 → 435.945–442.481; voice-b064 436.045–441.685 (N-324, N-415) | Staged node/pulse/label/camera times, staged `beats[].start/end`, staged voice placement if copied | Durations, gain 0.861, +0.10s offset, relative offsets, ids/src, narration, motifs [M09]; Hadi take (`grounded/takes/voice57.wav`) excluded, never shifted into Ravi-only |

Note: in the J0118 fragments read, `nodes/signals/cues/tracks` are `{}` (N-319 B059, N-323/N-324 b061-065) — so this list governs staged picture fields being imported into empty fields, keyed to the already-placed Ravi voice anchors above. The placed anchors themselves are not shifted; they are the reference.

## 3 load-bearing claims, 0 duplicates

1. **Only B059 and B062–B064 may take the +10.490s shift, and only on absolute-time fields** (`beats[].start/end`, staged voice placement, node/signal/cue/track/pulse/label/camera times); durations, gain 0.861, the +0.10s voice offset, relative offsets, ids/src, narration, motifs and geometry must be provably unchanged, verified per N-399 as (converted time − placed Ravi voice anchor start) preserved within ±0.05s with beat duration unchanged. Any field found on its own internal clock is named and handled separately — no blanket shift (N-399 claim 1, N-415 claim 1).
2. **B060/B061 are BLOCKED on this list, not silently covered by neighbours:** B060 has only the staged/brief 394.465–402.515 window and B061 only brief 402.515–411.152 plus a distinct +2.703s plan→brief conversion (N-320, N-321); N-399 claim 2 forbids extrapolating +10.490s across this gap. Unblock = read J0118 `b056-060`/`b061-065` B060/B061 beat + placed voice start/end, compute each offset independently, and add a signed row per beat — until then importing staged B060/B061 picture at either clock is unproven and the B059→B060 and B061→B062 splices cannot be checked.
3. **Sign-off is per beat and voids on change:** each row needs `beat | authoritative file + hash/version | conversion | anchor clip id + start | tolerance ±0.05s | voice lock (hadi excluded?) | splice neighbours checked (B058/B065 ends included) | checker ≠ owner | signed date` (N-399 claim 3 form); an unsigned/void row blocks integrate for that beat only. Ravi-only is part of the shift, not an afterthought: the B062/B064 Hadi-variant prose must resolve to an explicit exclusion/lock in the shifted fragment, since one non-Ravi clip is a hard FAIL.

Gaps: Ravi signature + authoritative-clock ruling, B060/B061 J0118 evidence, staged field inventory actually present per fragment (this list is field-class level), measured word onsets, player verification, plan_ready=no, gaps_closed=0, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-423,B059-B064,DOC,17:33,17:36,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
