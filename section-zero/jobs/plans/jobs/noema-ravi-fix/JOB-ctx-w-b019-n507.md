---
id: N-507
beat: B019
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:49 EST"
branch: muse/sz-jobs
---

# N-507 W B019 post-sync recheck (read-only text/grep, no project code run)

Primary reachable, no SKIP: `~/workspace/section-zero/assets-intake/oned/` (direction/word-and-order/, assets/word-and-order/, timeline.json grep, README.md, AGENTS.md, transcript.txt) + `sz-jobs/section-zero/jobs/plans/context/B019.md`. Dedup vs JOB-ctx-w-b019-n439 (voice-identity/splice trap, verification gates, ARC-2 asset discipline — none restated). ARC not re-tagged here; only sourced concept line below.

3 claims, 0 duplicates:
1. **Context stub is stale — its `gaps_open: 0` is false assurance.** `plans/context/B019.md` (updated 2026-12-11 15:49) is a CPT stub: `sources_read: 0`, `passes_done: 0`, `plan_ready: no`, sole content CONCEPTS "TEACHES C016-020-4 · RELIES ON C011-015-1, C016-020-1 · SETS UP B020 map question" (src plans/knowledge/concepts/b016-020.md). Post-sync primary exists but was never folded into this doc, so no planner may read gaps_open:0 as cleared; plan_ready:no is correct until context is synced from primary.
2. **Station/cue coupling in timeline.json is the edit hazard.** Grep: `size-station-canoe/yacht/galleon` and `recap-contact-canoe/yacht/galleon` nodes/cues in `oned/timeline.json`; README (Beat 19 section): brass reader and keys register to station coordinates, the three recap-contact cues place rim highlight, key hinge and reader on the same clock, yacht tag is separate numeral/counter/thread/eye/clasp layers. Moving a station or retiming one cue in isolation breaks registration — per oned/AGENTS.md recap rule, each reader contact/highlight/station state must stay on the same contact cue and be inspected at phone size.
3. **Entry continuity + separable audio/hardware layers need player verification, not text.** `direction/word-and-order/shot.json` entry: continue from second trial, galleon in carriage at right reading, both pressed marks and dated specimen visible (nextBeat 20). `assets/word-and-order/` holds voice-19.wav and score-19.wav as separate files plus 12 small hardware layers (key-back/green/well, reader+shadow, register.webp+shadow, rim-canoe/galleon/yacht, tag-clasp+shadow); `fabrication/word-and-order/make_art.py` and `beat-pdfs/Beat-19-A-Word-and-an-Order.pdf` exist but were not run/read (read-only pass). Continuity of entry pose and layer registration can only be confirmed in player/export.

Gaps OPEN: context doc unsynced, entry-pose continuity unverified in player, storyboard PDF unread. gaps_closed=0, json_writes=0, plan_ready=no. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-507,B019,W,17:47,17:49,2,3,0,0,0,0,pending-review,ravi,0,0,no,noema,done-unreviewed,muse/sz-jobs`
