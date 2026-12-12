---
id: N-499
beat: B010
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:48 EST"
branch: muse/sz-jobs
---

# N-499 W B010 post-sync recheck (read-only text/grep, no project code run)

Preflight: PASS, not SKIP — primary `~/workspace/section-zero/assets-intake/oned/` reachable (timeline.json, video.json, README.md, AGENTS.md, direction/four-to-yacht/{alignment,verification,voice-recipe}.json, assets/four-to-yacht/ listing); context `sz-jobs/section-zero/jobs/plans/context/B010.md` read (unchanged: plan_ready no, sources_read 0, concept C006-010-6 only). Dedup vs JOB-ctx-w-b010-n431 (voice-hazard range, text-clean≠voice-clean, dashboard gaps_open) and its cited N-222 (lookup action, +0.6333s offset, station geometry): none restated below. ARC: none claimed — no ARC tag for B010 in sources read. Never self-review; reviewer ravi pending-review.

1. **B010 is 9 frames under the current beat-duration floor — a re-voice cannot be a drop-in.** timeline.json: beat-10 firstFrame 1294, frameCount 141; video.json fps 30 → 4.70s. Primary AGENTS.md: "Each new narrated beat runs five to ten seconds, inclusive"; README.md:165: "each new beat must last 150–300 frames at 30 fps". Decision for Ravi: if B010 is rebuilt/re-voiced as a new beat, plan ≥150f (+9f hold or pairing), or explicitly grandfather the historical 141f — do not silently claim compliance. (Retroactivity is Ravi's call; the arithmetic is not.)
2. **Mix/visibility baseline is already measured — use it as the acceptance threshold for any replacement take, don't re-derive it.** direction/four-to-yacht/verification.json: voiceOverScoreDb 27.48, newMixCorrelation 0.999967, player framesWithVisibilityChecks 141 (= every frame), failures [], recognized "If I send you a 4 and you have my list, you can tell exactly which word I mean." Decision: these numbers are the bar a Ravi-voice replacement must re-meet; they are stale the moment voice-10.wav changes, so plan re-measurement against this baseline rather than treating current values as post-swap evidence.
3. **Post-sync asset set is complete and voice/score are separable; there is no list prop to build.** assets/four-to-yacht/ contains exactly 7 files: counter-body.png, counter-four.png, counter-shadow.png, index-trace.png, yacht-selected.png, score-10.wav, voice-10.wav. No list/table asset exists — the "list" is the pre-existing B009 scale entries. Decision: execute plan reuses the B009 scale (no new list prop), and voice replacement touches voice-10.wav only, leaving score-10.wav intact (mix recheck per claim 2 still required).

Gaps: placed/live B010 clip identity not read or listened to here; duration-floor retroactivity undecided; ARC tag unassigned in sources read. plan_ready=no, gaps_closed=0, duplicates=0, verified=0, wrong=0 pending Ravi.

STATS: `N-499,B010,W,17:48,17:48,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
