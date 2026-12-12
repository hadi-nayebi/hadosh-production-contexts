---
id: N-786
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

# N-786 CODE B001-B035 combined simulation v2

Python in-memory simulation vs `integrated/` read-only. Stack:
`patch-consolidated-fix-n762.json` + `patch-voice-gaps-n765.json` +
`patch-B015-twice-n778.json` (replacing older N-759 B015) +
`patch-captions-root-n741.json`. No apply, no self-review; Ravi
reviews. `integrated/` tree hash unchanged before=after:
`2dae01ffa9c36592a25751676b5f402607873781f046ce26b5609791ec503b99`
(sha256 over sorted paths+bytes; method differs from N-777's quoted
hash, so only before=after is claimed). Ravi-only: zero non-Ravi,
one clip = hard FAIL.

## Claim 1 — strict Ravi count: 41/41 only with N-762's declared base

Base integrated: strict core (`asset==voices.ravi AND hadi==null`)
3/41; previous-null variant 2/41.
Literal stack as named (N-762 alone, no base): 2 voice ops
(B010 `voice-10`, B031 `voice-031`; conditional B007 excluded),
0 before-mismatches, result **strict 5/41** (previous-null 4/41) —
36 clips still fail. N-762 itself declares
`base_patch: patch-B001-035-consolidated-n743.json`, "apply on top
of N-743, replacing its B010 op", so the intended reading includes
N-743: 38 effective voice ops (36 N-743 after dropping its B010 op
and no-change `voice-15`, + 2 N-762), 0 before-mismatches,
**strict core 41/41, zero failures**; previous-null 40/41 (only
`voice-07` `previous='voice-07-take'`), 41/41 if Ravi approves
N-762's conditional B007 op. Anyone applying the four named files
without N-743 does NOT reach Ravi-only — that omission is the v2
trap, same class as N-777's note.

## Claim 2 — 0 write-write conflicts; N-778 and N-741 now compose

Exact write-write conflicts across all patches: **0** (field-level:
voice `asset`/`voices`, N-765 `time[1]`, N-778 root
assets/cues + chunk node/text, N-741 root `captions` — all
disjoint targets).
N-765: all 5 `set_clip_end` trims matched current ends exactly;
voice-clip overlaps 5 -> 0; still gated on Ravi/player listen.
N-778 (vs N-759 blockers in N-777): source asset exists at
`integrated-v5/assets/opening/muse/final/token-twice-b015.webp`,
sha256 `e6d8543c…6649ea` matches patch; destination absent (no
overwrite); root `assets` has no `token-twice-b015`, root `cues`
(168 entries) has no `b015-twice-second` — both adds collision-free;
cue value numeric 78.912; `folding-rule` children verified
`[…, matching-brass-span-2, registered-pin]`, so insert index 7 is
correct; `beats[4].written.on_screen_text` is the list
`['galleon','yacht','anything','2','4','8']` and N-778 op is
explicit `append_on_screen_text "twice"` (N-759 ambiguity fixed).
N-741: root has no `captions` key (add is collision-free); all 35
entries match integrated beats exactly — caption sha256 prefix,
start, and end all verified, 0 mismatches; `enabled: false`, so
applying verbatim renders nothing until Ravi's decisions/gates.

## Claim 3 — verdict: projection PASS, combined apply still gated

With declared base: strict 41/41 core (40/41 previous-null pending
B007 ruling), 0 conflicts, 0 before-mismatches, overlaps 0,
captions 35/35 exact, B015 asset/cue/insert/append all resolvable.
Still **not apply-ready / no PASS**: N-743 base must be named in
the apply set (literal 4-file stack = 5/41 hard FAIL), B007
previous-null ruling open, N-765 listen gates unmet, N-741
enabled=false with Ravi decisions (split rule, player support,
style) and 4 fail-closed gates outstanding, N-778 gated-unreviewed,
and no player voice-identity audit has run. plan_ready no,
gaps_closed 0.
