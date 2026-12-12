---
id: N-769
beat: B015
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
# N-769 CODE B015 twice-patch verify2 (simulate only)

Inputs: `JOB-code-b015-twice-verify-n752.md`, `patch-B015-twice-n759.json`.
Target read-only: `integrated/section-zero/b011-015.json`, root
`integrated/section-zero-b001-035.final.json`. Python in-memory simulation
only; `integrated/` untouched. No self-review; Ravi reviews.

## Claims (3) — python-checked
1. PASS targets/before match: `beats[4]`=B015,
   `written.on_screen_text=[galleon,yacht,anything,2,4,8]` (no `twice`),
   fragment `cues={}`. Exact parent resolves:
   `nodes.in-teaching-surface-1[3]`=`station-yacht`,
   `.children[4]`=`folding-rule`, whose children[5]/[6] are
   `matching-brass-span-1/2` (box `[-339,-16,350,32]`). Caveat: append
   lands after children[7] `registered-pin`, not literally after span-2;
   insert at index 7 if that ordering matters. `folding-rule` opacity
   `[[80.9533333333,1],[81.2033333333,0]]` matches patch end/fade exactly.
   Proposed box `[-91,-110,182,77]` matches `arbitrary-name` size
   (`[-91,-32,182,77]`, asset `anything-word-glazed`) and sits above brass
   (bottom -33 vs brass top -16); player collision check still Ravi's.
2. PASS anchor fix in principle, FAIL resolved timing: patch no longer
   reuses `arithmetic-arithmetic`=75.813s (first-mention). Provisional
   bound checks: signal `pulse-8-b012-15` peak 78.762 in fragment, +0.15
   =78.912, giving 2.041s window to 80.953. But cue `b015-twice-second`
   does not exist in root/fragment (explicit TO-MEASURE on ravi-b015), so
   node `time`/`tracks.opacity` references are currently unresolvable.
   Caption text already equals `beats[4].written.caption`; root caption
   wiring must avoid duplicating it.
3. PASS no duplicate in simulation, FAIL asset exists: pre-patch zero
   `twice-word-token` and no on-screen `twice`; after simulation exactly
   1x `twice-word-token` under folding-rule and on-screen
   `[galleon,yacht,anything,2,4,8,twice]`. Asset
   `arithmetic-twice-word-glazed` absent from fragment and root
   (explicit create+register blocker in N-759, not hidden).

## Verdict: PASS as corrected proposal / FAIL apply-ready
N-759 fixes N-752's parent, box/origin/tracks, and first-mention anchor
defects structurally. Do not apply until Ravi measures
`b015-twice-second` (>78.912, <80.953), asset is created+registered,
append-vs-insert ordering is settled, and player-check passes.
gaps_closed 0, plan_ready no.
