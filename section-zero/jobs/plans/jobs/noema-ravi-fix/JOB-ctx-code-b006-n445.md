---
id: N-445
beat: B006
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b006-n445.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:38"
end: "17:41"
branch: muse/sz-jobs
plan_ready: no
---

# N-445 B006 CODE observe — sz-jobs B006.md + b006-010.json vs intended/ARC

PREFLIGHT PASS: primary reachable, plain-text read only, no code run: `sz-jobs/section-zero/jobs/plans/context/B006.md` (concepts only) and integrated `b006-010.json` beats[B006] L7-63, cues/tracks/assets/audio_runs L5309-5423, plus cross-fragment `b001-005.json` voice-006 L12034-12048. Deduped vs N-110 W (narration/window/layers/concepts not repeated; this audits code ownership/timing/checkability). ARC: teaching-contract hold→reveal (find next move before answer), pre-dimension, no 13-arrow view expected; plan_ready=no in B006.md is correct.

CLAIMS (3 load-bearing, 0 duplicates):
1. **B006's voice is owned by the wrong fragment, and its clip list claims B007's.** b006-010.json `_readme` says the fragment owns its beats/clips/cues, yet beats[B006].audio.clips = ["voice-006","voice-07"] while this file defines no voice-006/ravi-b006 at all (assets/audio_runs start at ravi-b007/voice-07); voice-006 {hadi: line-b006, ravi: ravi-b006} lives in b001-005.json. A per-fragment Ravi-only audit of b006-010 therefore silently misses B006, and editing this fragment cannot fix its voice — ownership must move or be explicitly cross-referenced, and voice-07 dropped from B006's list. src: b006-010.json L2-5, L54-62, L5332-5357 vs b001-005.json L12034-12048
2. **B006→B007 voice timing contradicts its own rationale (overlap).** voice-006 time = [20.17, 23.85] (starts 0.13 s before beat start 20.3), but voice-07 starts 23.565 with why="Starts 0.35 s after B006's speech ends" — 23.565 is 0.285 s *before* 23.85, not 0.35 s after; either the clip end includes trailing silence the why doesn't state, or the two lines overlap in the mix. Player/ear check needed; do not trust the why text for the handoff. src: b001-005.json L12036-12040; b006-010.json L10-11, L5357-5364
3. **The ARC-critical hold→reveal has no machine-checkable event, and B006.md hides that.** Intended: fork/next-step dot becomes legible on "try to find the next move" while answer is held; but cues contain only say-numbers-b007/say-four-b010, root tracks = {}, no signal/cue anchors fork or dot onset to the spoken words, and on_screen_text=["LLM"] statically contradicts visual.why "CRT gives up LLM for the branching fork". B006.md meanwhile reports gaps_open: 0 / sources_read: 0 while admitting "missing: everything except concepts" — the gap count is false and no CODE verify can pass/fail the reveal timing until a cue exists. src: b006-010.json L20-35, L5309-5331; B006.md frontmatter + plan_ready line

GAPS: voice ownership cross-fragment; B006/B007 handoff overlap-vs-silence unruled; fork/dot reveal uncued; on_screen_text vs visual contradiction; B006.md gaps_open=0 false. gaps_closed=0, decision_changed=0, plan_ready=no. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-445,B006,CODE,17:38,17:41,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,0006`
