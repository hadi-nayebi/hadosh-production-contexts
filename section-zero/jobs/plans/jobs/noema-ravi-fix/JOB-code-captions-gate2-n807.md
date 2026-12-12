---
id: N-807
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

# N-807 CODE ALL captions gate recheck (2nd)

Verdict: **unchanged from N-798 — APPLY-VERBATIM-DISABLED gate PASS; ENABLE gate BLOCKED (Ravi).** Python recheck of `patch-captions-root-n741.json` vs `integrated/` (root + 7 chunks `section-zero/b001-005`…`b031-035`). Nothing applied; `integrated/` untouched.

## Claims (3)

1. **Pre-apply integrity PASS (recomputed, identical to N-798).** Root `integrated/section-zero-b001-035.final.json`: 26 top-level keys, `'captions' in root == False`, duration 240.952 — patch is still exactly one additive key, no collision. Patch `captions.enabled:false`, 35 entries B001 [0,5.267] → B035 [227.045,240.145], zero gaps/overlaps (every `next.start == prev.end`), tail 0.807s (240.145–240.952; `music.fadeOut {at:240.052,dur:0.9}`) correctly uncaptioned. All 35 entries match chunk `beats[].written.caption` exactly: sha256[:16], chars, start/end, source pointer, `caption_equals_narration` flag — caption==narration 35/35, zero null captions, zero mismatches.
2. **Gate checklist — fail-closed, no gate advanced since N-798.** G0 integrity PASS (apply verbatim disabled renders nothing). G1 validator-fails-on-null-caption: NOT RUN (no validator change made/authorized; data precondition passes, 0 nulls). G2 caption == placed take == locked script per voice mode: BLOCKED-RAVI (only written caption==narration proven). G3 ear/ASR coverage B001–B010/B032–B035 + B027/B030 expanded + per-clip split: NOT RUN/BLOCKED — `split_rule` still UNDECIDED; note B032 lists 5 clips in `audio.clips` and B033 lists 4 (`voice-b032-05` overlap + `voice-b033-01/02` + `voice-033b`), not 3 as the patch/N-798 shorthand states — either way one beat-level caption each, split still Ravi's call. G4 in-player render visible+timed+phone-legible, Hadi listen final: NOT RUN (player reading root `captions` undocumented/unproven). Enable (`enabled:true`) requires G1–G4 all pass; any unchecked = stay disabled.
3. **Ravi decisions still open (4, verbatim in patch).** (a) render source `written.caption` vs derived `written.narration`; (b) per-clip timing/split rule; (c) whether player reads root `captions` (if not, player change is Ravi's); (d) style/legibility + default on/off. B036+ explicitly out of scope. Until Ravi rules + G1–G4 pass: `plan_ready:no`, do not enable, do not extend B035 into the tail, do not trim duration.

No self-review (reviewer: ravi). No apply.
