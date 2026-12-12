---
id: N-480
beat: B041
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
updated: "2026-12-11 17:47 EST"
branch: muse/sz-jobs
---

# N-480 CODE B041 observe

ARC-4 (src: hadi-chat 2026-12-11 16:35 ARC-4, via N-235 tag B034/36–B048); 13-arrow map in force. Not a GAP.

Preflight PARTIAL PASS: read sz-jobs `plans/context/B041.md` (plan_ready:no, gaps_open:6, sources_read:8) + only fragment copy on host, J0118 `b041-045.json` B041 block (282.135–286.305) as text; no integrated/live copy on host, B041.md says live unbuilt — Ravi confirms vs live head. Dedup vs W N-258 (tip geometry/cutter-alpha/palette) and N-163 review.

3 load-bearing claims, 0 duplicates, gaps_closed=0, plan_ready=no:

1. **Picture-empty host fragment, visual note unimplemented.** J0118 `b041-045.json` L146–150: `nodes/signals/cues/tracks/assets` all `{}`; B041 is metadata only, status "cut only (polish scope)". Its visual note — "Hold all the arrows and labels while the viewer searches. The saved pictures stay visible below the map." — has no node implementing arrows, labels, or saved pictures. Integrating/reviewing this copy ships voice over nothing and cannot verify the search hold; live build state must come from Ravi's head, not this file.
2. **Ravi-only hard FAIL as written.** `audio.voice` = "Hadi cloned-voice take as recorded in the cut", timing "estimate 4.17 s (cut); P068 replaces with the measured Ravi take", no voice clip, no `voices`/`voice_mode`, `assets:{}`. Zero non-Ravi clips cannot pass from this record; needs placed Ravi take + strict selector + clip-level player audit, no conditional pass.
3. **Hold duration/clock mismatch + under-declared screen.** Fragment span 282.135–286.305 = 4.17s vs B041.md measured cut 267.66–270.24 = 2.58s pure still (film−cut ≈ +14.5s; planned film "arrows" 282.558 sits 0.423s after fragment start) — which hold length ships is undecided in CODE, and any sweep added to fill 4.17s conflicts with cut-still floor per B041.md open_questions[1]. Meanwhile `motifs:[]`, `on_screen_text:[]`, purpose/on-screen "draft: needs Hadi", yet 13 chips + photo thumbnails must gate PASS.

Gaps: live fragment/root absent on host, film_t0 offset unmeasured in fragment, thumbnail timing keys absent. Never self-reviewed.

STATS: `N-480,B041,CODE,17:45,17:47,2,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,J0118 local copy only (live fragment absent on host)`
