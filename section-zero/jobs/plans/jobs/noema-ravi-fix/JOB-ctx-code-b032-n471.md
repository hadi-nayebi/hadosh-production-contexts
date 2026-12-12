---
id: N-471
beat: B032
kind: CODE
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
gaps_closed: 0
duplicates: 0
claims: 3
arc: "2D word-map: similar direction = similar meaning, then opposite-direction counter-example (B031-035.md:14; B032.md CONCEPTS)"
updated: "2026-12-11 17:46 EST"
---
# N-471 CODE B032 observe (done-unreviewed, never self-reviewed)

Preflight PASS (read-only text/grep, no code run): `sz-jobs/section-zero/jobs/plans/context/B032.md` + local integrated fragment copy `ravi-fix/integrated/section-zero/b031-035.json` B032 block (198.645–209.878) + plan `sz-jobs/section-zero/jobs/B031-035.md`. Live head not proven from this host; Ravi confirms. Dedup vs W job N-249 (narration staging, pin geometry, 13-set membership) — claims below are CODE-only.

## Claims (3, 0 duplicates)
1. **Voice windows overlap; breath notes contradict windows.** `voice-b032-01..05` times 198.665–201.625 / 201.155–203.915 / 203.75–206.75 / 206.27–209.43 / 208.79–210.79 — every adjacent pair overlaps (0.47/0.165/0.48/0.64 s) while `why` fields claim 0.50/0.40/0.40 s breaths; clip 05 ends 0.912 s into B033 and is listed in B033's clips. Plan N9 already flags sub-0.6 s sentence gaps (B031-035.md:45, fix 10 :92). Text alone cannot prove spoken gaps — needs waveform/player check before any pacing PASS; do not retime from windows alone.
2. **Ravi-only unprovable, fallback-by-default.** All five clips `asset: line-b032-0x` = `voices.hadi`, Ravi only as `voices.ravi` alternate; zero `voice_mode` occurrences in the fragment. In Ravi-only mode one Hadi clip = hard FAIL; root selector must be confirmed clip-by-clip in player, no conditional pass.
3. **Context doc stale vs fragment clock.** B032.md (sources_read: 0, gaps_open: 4) gives live B032 as 209.135–220.368 with audio-7 209.155–221.28; fragment/plan give 198.645–209.878 — a ~10.49 s offset, unexplained in B032.md, and no CLOCK row. Beat purpose/on_screen_text still "draft: needs Hadi", motifs []. Any B032 timing work citing B032.md lands ~10.5 s late; re-sync doc or cite fragment+plan only.

gaps_closed: 0. plan_ready: no. Effective: pending-review by Ravi.

STATS: `N-471,B032,CODE,17:44,17:46,2,3,3,0,0,0,2,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
