---
id: N-789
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

# N-789 CODE ALL captions apply-readiness final

Verdict: **READY TO APPLY VERBATIM (disabled) — NOT ready to enable.** Python-checked `patch-captions-root-n741.json` + `integrated/section-zero-b001-035.final.json` + N-779. Nothing applied; `integrated/` untouched.

## Claims (3)

1. **Root key absent, patch is exactly one additive key.** Target root (`integrated/section-zero-b001-035.final.json`, duration 240.952) has 25 top-level keys (`_readme`…`music`); `'captions' in root == False`, so no collision/overwrite. Patch `_proposal`: `status: proposal-only-do-not-apply-without-ravi`, operation "add ONE top-level key `captions` to root; no other root key changed; no chunk edited", decoupled from `strict=true`, `voice_modes.order`, `audio.js`. Entries recomputed: 35, B001@0 → B035 [227.045,240.145], zero gaps/overlaps.
2. **Enabled flag fail-safe; tail disposition settled leave-blank.** `captions.enabled:false` with note "flip to true ONLY after Ravi decisions below + 4 gates pass; applying verbatim renders nothing" — so verbatim apply is inert. Range B001–B035, B036+ explicitly out of scope (must not inherit silently); timing `beats[].start/end`, split_rule UNDECIDED (B032 5 clips, B033 3 clips). Tail per N-779 confirmed: 240.145–240.952 (0.807s) is score bar-69 resolution/fade (`music.fadeOut {at:240.052,dur:0.9}`), last voice ends 239.793342 — no caption entry, do NOT extend B035, do NOT trim duration. Optional explicit `"tail":{start:240.145,end:240.952,caption:null,kind:"score-resolution-no-caption"}` is Ravi-only proposal, not in patch.
3. **Exact Ravi apply steps (in order, fail-closed).** (a) Decide 4 items: render source `written.caption` vs derived `written.narration` (identical 35/35 today); per-clip timing/split rule; whether player reads root `captions` at all (if not, player change is Ravi's); style/legibility + default on/off. (b) Apply: copy patch's `captions` object verbatim as new top-level root key, change nothing else, edit no chunk, keep `enabled:false`. (c) Pass 4 gates before any `enabled:true`: root validator fails if any B001–B035 beat lacks non-null caption; text caption==placed take==locked script per voice mode; coverage ear/ASR B001–B010/B032–B035 + recheck B027/B030 expanded takes + per-clip split; player one in-player render visible+timed+phone-legible, Hadi listen final. Only then flip `enabled:true`. `plan_ready:no` until Ravi rules/applies.

No self-review (reviewer: ravi). No apply.
