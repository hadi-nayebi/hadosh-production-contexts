---
id: N-366
row: CTX-CODE-B106
beat: B106
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:29 EST"
attempts: 1
report: JOB-ctx-code-b106-n366.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:25"
end: "17:29"
branch: muse/sz-jobs
---

# N-366 CODE B106 observe — voice placed, picture not executable in JSON (read-only text, no code run)

ARC intended: ARC-16 stay-inside → Attention (B105–B107 bank example; 13-arrow rule in force), OPEN vs locked river/bank-outside ending (N-303). B106's job: plant bank=money before B107 river recontextualises it. This CODE pass checks scene JSON execution vs that intent, not W primary (SKIP in N-303, grounded/ absent).

Preflight: PASS for text — `plans/context/B106.md` (plan_ready=no, narration raw/src:none, not in live video) + fragment `jobs/J0125-p086v082/frag_new/b102-107.json` B106 entry (lines 68–93), voice asset/run (186–189, ~240–255), `jobs/B087-107.md:13,22,92,120` intended. No code/player run; picture claims text-only.

3 load-bearing claims, 0 duplicates vs N-303 (W SKIP, 0 claims):
1. **Narration + Ravi voice are placed and clock-contiguous; Hadi variant is null.** B106 795.957–801.237, narration exactly B106.md's proposed line ("Take the word bank. On its own, you might picture a place where you keep your money."), voice-b106 796.057–800.737 (0.10s after start, 4.68s Ravi TTS placeholder, gain 0.861), `voices:{hadi:null, ravi:"ravi-b106"}` despite note that Hadi take `grounded/takes/voice92.wav` exists. Seam B105 end 795.957 → B106 → B107 start 801.237 is gapless. Decision: Ravi-only audit passes for this clip on text evidence; do not re-time or re-voice B106 in PLAN, only fill picture (claim 2) — and never swap in voice92 in Ravi-only mode.
2. **No executable picture: visual is prose only, render subtrees empty.** B106 visual.notes describes CRT pull-back (bezel/keys/table/tray → workshop/casements, map stays on screen) and B087-107.md:22 requires the real teal tray visible in this exit shot as calculator payoff — but fragment ships `nodes:{} signals:{} cues:{} tracks:{}` (lines 170–173), on_screen_text=[], status "cut only (rebuild as-is)". So JSON as-is plays Ravi voice over nothing authored; tray payoff, map attachment, and 13-arrow local view are unverifiable from CODE. Decision: PLAN must author nodes/cues/tracks for the pull-back (or explicitly inherit cut assets with named layers) before any PASS; voice-over-empty-fragment must not integrate.
3. **Fragment's ending contradicts B087-107 intent doc — stale intent, not stale JSON.** B087-107.md:13,120 says attention/prediction NOT in this video, B106 bank only sets up next video, B108+ reserved; yet fragment includes B108/B109 attention+prediction ending (806.637–826.811, _readme: "B108-B109 added by P068/J0107 (P089 ending)") matching B106.md hadi_direction[3] ENDING (2026-12-11 03:30, leave computer on attention, bank→river kept). Decision: treat B087-107.md:13 as superseded for B106's function (bank now feeds in-video B108 attention, not next-video setup); Ravi/Hadi to confirm vs ARC-16 stay-inside OPEN gap — worker does not resolve.

Gaps: grounded/ primary absent (N-303), C frames unkeyed, camera speed on B106–B107 window move unmeasured (B087-107.md:114, ≤6px/frame REVIEW check), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-366,B106,CODE,17:25,17:29,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
