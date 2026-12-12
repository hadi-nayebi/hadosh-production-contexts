---
id: N-492
beat: B008
kind: W
status: done-unreviewed
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
owner: noema
updated: "2026-12-11 17:49 EST"
branch: muse/sz-jobs
---
# N-492 W B008 observe (read-only text/grep, no code run)

Preflight PASS (primary now on host; prior W N-112 lacked it): read `assets-intake/oned/transcript.txt`, `oned/timeline.json` (grep), `oned/direction/current/direction.json` + `voice-recipes.json`, sz-jobs `plans/context/B008.md`; dedup vs N-112 W and N-447 CODE B008. ARC: ARC-1→2 bridge proposed in N-447 per HADI_ARC v1.1, split OPEN, not resolved here.

## Claims (max 3, 0 duplicates)
1. **Primary order is line-then-rise, not rise-under-line.** oned timeline: voice-08 runs 30.667–35.092; `rise-start` 35.933, `overhead-settle` 38.067, `rule-start` 38.113. Camera rise begins ~0.84s after the "picture…tools" line ends and settles just before B009's rule draws. Any retime of fragment B008 (33.478–38.578 per N-112) must preserve that sequence; overlapping rise with narration would change the established beat. — src: oned/timeline.json voice-08 time + cues
2. **Primary voice recipe carries no voice identity.** Line 8 recipe: fal-ai/chatterbox, seed 6408, exaggeration 0.6, cfg 0.29, temperature 0.7 — no speaker/voice field. Ravi-only zero cannot be inherited from this primary; a placed Ravi take + clip-level audit is required, one non-Ravi clip = hard FAIL. — src: oned/direction/current/voice-recipes.json line 8
3. **B008 is a package seam in the primary.** `direction/current/direction.json` lines array ends at line 8 (the B008 line); transcript's next line is B009's "Let's try the simplest thing. One number for every word." Continuity across B008→B009 therefore crosses primary packages (current → one-number), so tray/camera state at settle (38.067) must be checked against one-number's opening state, not assumed continuous. B008.md meanwhile is false-clean: gaps_open 0, sources_read 0, "missing: everything except concepts", plan_ready no. — src: oned/direction/current/direction.json; oned/transcript.txt lines 15–17; sz-jobs B008.md

gaps_closed: 0; decision_changed: 0; plan_ready: no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-492,B008,W,17:46,17:49,3,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,oned primary timeline/transcript/direction (live head unconfirmed)`
