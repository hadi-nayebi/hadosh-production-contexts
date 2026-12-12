---
id: N-798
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

# N-798 CODE ALL captions gate checklist

Verdict: **APPLY-VERBATIM-DISABLED gate PASS; ENABLE gate BLOCKED (Ravi).** Python recheck of `patch-captions-root-n741.json` vs `integrated/` (root + 7 chunks) after N-789. Nothing applied; `integrated/` untouched.

## Claims (3)

1. **Pre-apply integrity PASS (recomputed, one N-789 correction).** Root `integrated/section-zero-b001-035.final.json`: **26** top-level keys (not 25 as N-789 stated), `'captions' in root == False`, duration 240.952 — patch remains exactly one additive key, no collision. Patch: `enabled:false`, 35 entries B001 [0,5.267] → B035 [227.045,240.145], zero gaps/overlaps, tail 0.807s (240.145–240.952, `music.fadeOut {at:240.052,dur:0.9}`) correctly uncaptioned. All 35 entries match chunk `beats[].written.caption` exactly: sha256[:16], chars, start/end, caption==narration 35/35, zero null captions, zero mismatches.
2. **Gate checklist — status per gate, fail-closed.**
   - [x] G0 integrity (above): PASS — safe to apply verbatim disabled; renders nothing.
   - [ ] G1 root validator fails if any B001–B035 beat lacks non-null caption: NOT RUN — no validator change made/authorized here; data precondition passes (0 nulls).
   - [ ] G2 text caption == placed take == locked script per voice mode: BLOCKED-RAVI — only caption==narration (written side) proven; placed-take/locked-script equality per voice mode unproven.
   - [ ] G3 coverage ear/ASR B001–B010/B032–B035 + B027/B030 expanded + per-clip split: NOT RUN/BLOCKED — split_rule still UNDECIDED (B032 5 clips, B033 3 clips, one beat caption each).
   - [ ] G4 player in-player render visible+timed+phone-legible, Hadi listen final: NOT RUN — player reading root `captions` undocumented/unproven.
   Enable (`enabled:true`) requires G1–G4 all pass; any unchecked = stay disabled.
3. **Ravi decisions still open (4, unchanged from patch).** (a) render source `written.caption` vs derived `written.narration`; (b) per-clip timing/split rule; (c) whether player reads root `captions` (if not, player change is Ravi's); (d) style/legibility + default on/off. B036+ stays explicitly out of scope. Until Ravi rules + G1–G4 pass: `plan_ready:no`, do not enable, do not extend B035 into tail, do not trim duration.

No self-review (reviewer: ravi). No apply.
