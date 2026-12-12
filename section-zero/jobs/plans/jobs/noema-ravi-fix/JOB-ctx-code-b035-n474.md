---
id: N-474
row: CTX-CODE-B035
beat: B035
kind: CODE
family: CODE
stage: observe
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
branch: muse/sz-jobs
updated: "2026-12-11 17:46 EST"
---

# N-474 CODE B035 observe

Preflight PASS (local, read-only text/grep, no code run): `sz-jobs/section-zero/jobs/plans/context/B035.md` + integrated copy `ravi-fix/integrated/section-zero/b031-035.json` B035 block (227.045–240.145, status "built in system … awaiting Hadi review") read as text. Caveat: integrated copy dated 2026-12-11 15:07, not proven live head; Ravi to confirm. Dedup vs prior W job N-252 (glaze primary) and B035.md.

ARC: ARC-3→4 hinge per N-252 (2D size×history map fails for speed; motivates third direction at B036). 13-arrow rule not yet in force.

3 load-bearing claims, 0 duplicates, gaps_closed=0, plan_ready=no, reviewer ravi pending-review, never self-reviewed:

1. **Ravi-only not strict in fragment.** `voice-035` default `asset: "line-b035"`, `voices: {hadi: "line-b035", ravi: "ravi-b035"}`, no `voice_mode` anywhere in fragment. Ravi take `placeholder-ravi/B035_ravi.wav` is 12.465s and slot 227.328–239.793 is exactly 12.465s, so fit is documented — but selection is root-dependent; fallback to Hadi default = hard FAIL in Ravi-only mode, unprovable from CODE text. Beat `audio.voice` also names a third file (`assets/voice/lines/B035_slide-the-speedboat.wav`) matching neither asset id.
2. **Guides pre-drawn before the question; pulse prop dangling.** `size-guides` node time 225.9–227.6 starts 1.145s before beat start (227.045) and 1.43s before voice-035 (227.328), yet its why ties it to "Where could we show that difference on this map?" — the second sentence, spoken well after 227.6 when guides are already gone. Either retime to the question or re-justify as B034-tail setup. Separately, beat layer props list `speedboat-ring-pulse` but that id occurs exactly once in the fragment (the props list) — no such node/signal exists; the "point pulses" step in visual notes is unimplemented in this copy.
3. **Slide trials encoded correctly in shape, compressed vs primary, tail unpictured.** `speedboat-set` tracks: x 0→+51 (233.57–234.53), hold, return 235.07–235.70; then y 0→−41.94 (235.73–236.33), hold, return by 237.43 — two separate falsification trials with return to pin, matching N-252 primary shape (not one diagonal). But each trial is ~2.1s/1.7s vs glaze ~2.1s/1.7s relative shape at different absolute clock, and motion ends 237.57 while voice runs to 239.79 and beat to 240.145: final ~2.2s ("Its size or its history changes" tail) has no pictured cue in this fragment. Frame/ear check 233.5–240.1 needed; B035.md stale (sources_read=0, gaps_open=3, no CLOCK row, final_script start 242.45 vs JSON 227.045 unexplained), purpose/on-screen "draft: needs Hadi", motifs=[].

STATS: `N-474,B035,CODE,17:44,17:46,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b031-035.json copy 2026-12-11 15:07 (live head unconfirmed)`
