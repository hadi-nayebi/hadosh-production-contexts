---
id: N-827
beat: ALL
kind: DOC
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

# N-827 DOC captions G1–G4 decision brief for Ravi

Inputs: `JOB-code-captions-gate2-n807.md`, `JOB-code-cap-b015-n820.md`.
No apply, no enable. This brief only packages Ravi's decisions.
Default until every gate passes: `enabled:false`, fail-closed.

## Claims (3)

1. **What is already proven — apply-verbatim-disabled is safe, enable is not.**
   Root `section-zero-b001-035.final.json`: 26 keys, no `captions` key,
   duration 240.952, sha256 `acb779db…3435f` (N-820). Patch
   `patch-captions-root-n741.json` is one additive key, `enabled:false`,
   35 entries B001 [0,5.267] → B035 [227.045,240.145], contiguous
   (`next.start == prev.end`), tail 0.807s correctly uncaptioned.
   All 35 match chunk `beats[].written.caption` exactly
   (sha256[:16]/chars/start/end), caption==narration 35/35, 0 nulls,
   0 mismatches (N-807/N-820). B015 interaction checked: caption
   [74.945,83.412] holds 2× `twice` once, cue 78.912 inside window,
   write sets disjoint from B015 patch — combined apply conflict-free,
   order-independent, but advances neither gate (N-820).

2. **G1–G4: exact decision/evidence Ravi must supply per gate.**
   - **G1 validator fails on null caption — NOT RUN.** Data precondition
     passes (0 nulls). Decision: authorize validator change + run, or
     waive explicitly. Noema makes no validator change unauthorised.
   - **G2 caption == placed take == locked script per voice mode —
     BLOCKED-RAVI.** Only written caption==narration proven. Decision:
     confirm placed Ravi-only takes match locked script beat-by-beat,
     incl. render source: `written.caption` vs derived
     `written.narration` (open decision a).
   - **G3 ear/ASR coverage — NOT RUN/BLOCKED.** Needed: B001–B010,
     B032–B035, B027/B030 expanded takes, per-clip split. Note B032
     lists 5 clips, B033 lists 4 — not 3 (N-807 correction).
     Decision: `split_rule` (open decision b) — one beat-level caption
     vs per-clip timing — then ear/ASR pass against it.
   - **G4 in-player render + Hadi listen — NOT RUN.** Player reading
     root `captions` is undocumented/unproven. Decisions: (c) does
     player read root `captions`, else player change is Ravi's;
     (d) style/legibility (visible+timed+phone-legible) and default
     on/off. Final gate: Hadi listen.

3. **Recommendation / stop rule.** Ravi can safely apply verbatim
   disabled now (renders nothing, reversible, B015-safe per N-820) —
   or leave unapplied; either is defensible, enabling is not.
   Enable (`enabled:true`) only when G1+G2+G3+G4 all pass with
   evidence; any unchecked gate = stay disabled. B036+ out of scope:
   do not extend B035 into tail, do not trim duration, do not extend
   captions past B035 in this patch. Until Ravi rules on (a)–(d):
   `plan_ready:no`, `gaps_closed:0`.

No self-review (reviewer: ravi). No apply, no enable.
