---
id: N-820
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
# N-820 CODE captions+B015 combined precondition recheck (no apply)

Inputs: `JOB-code-b015-gate2-n805.md`, `JOB-code-captions-gate2-n807.md`,
`patch-B015-twice-n778.json`, `patch-captions-root-n741.json`.
Targets read-only: `integrated/` (untouched, nothing applied; Ravi applies+reviews).

## Claims (3)
1. Both precondition sets unchanged (python, this run): root
   `integrated/section-zero-b001-035.final.json` sha256
   `acb779db509b8b6d93cbc055c0e2eaee68ddad0ea15d8193d13ce63e0993435f`
   (26 keys, no `captions`, duration 240.952); chunk
   `integrated/section-zero/b011-015.json` sha256
   `9e5c26d3d8137d9295769dc747b4ab4f6e800b3e023ef1baede187f4b0a0aefe`.
   Captions: `enabled:false`, 35 entries contiguous, 0 mismatches vs
   35 chunk beats (sha256[:16]/chars/start/end). B015: `beats[4]`,
   on-screen `[galleon,yacht,anything,2,4,8]` (no `twice`), 0
   `twice-word-token` nodes, cue `b015-twice-second` and asset
   `token-twice-b015` ABSENT from root, copy dest ABSENT, source asset
   sha256 `e6d8543c…6649ea` matches patch.
2. Combined apply is conflict-free / order-independent (in-memory only):
   write sets are disjoint — captions writes only root `captions`;
   B015 writes chunk `b011-015` + root `cues`/`assets` + one asset file;
   B015 has no caption op, captions edits no chunk. B015 caption entry
   [74.945,83.412] sha256[:16] `24ace8a79ca22aca`, 130 chars,
   caption==narration; caption holds 2x `twice` (1 quoted) exactly once,
   so neither patch duplicates it. Cue 78.912 lies inside the B015
   caption window — token and (future enabled) caption coincide by
   design, no timing contradiction. Either order yields same result;
   abort if any claim-1 precondition differs at apply time.
3. Gates unchanged, Ravi-only: captions verbatim-disabled renders
   nothing; ENABLE still BLOCKED pending G1 validator / G2 placed-take /
   G3 ear-ASR+split / G4 player+Hadi listen (N-807) and Ravi's 4
   decisions. B015 still needs post-apply player-check
   78.912/79.5/80.9/81.1 (legibility/collision, `registered-pin` on top,
   on-screen ends `...,8,twice`) plus confirm register `note` field
   harmless. Combined apply does not advance either gate.

## Verdict
Combined preconditions PASS, unchanged from N-805+N-807, no interaction
defect found. Apply/enable is Ravi's. gaps_closed 0, plan_ready no.
