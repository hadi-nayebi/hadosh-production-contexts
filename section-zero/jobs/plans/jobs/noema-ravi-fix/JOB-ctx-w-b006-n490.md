---
id: N-490
beat: B006
kind: W
family: W
stage: observe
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

# N-490 B006 W observe — primary oned/ now read

PREFLIGHT PASS: primary reachable and read as plain text only, no code run:
`assets-intake/oned/timeline.json` sentence-06, `oned/transcript.txt:11`,
`oned/direction/current/direction.json:8,682,692,767`, plus
`sz-jobs/.../plans/context/B006.md` (concepts only, plan_ready: no).
This closes the reachability blocker recorded in prior W N-110 (oned/ was
absent then); deduped vs N-110 and CODE N-445 — narration/window/layers/
voice-ownership not repeated. ARC (sourced, B006.md concepts): teaching
contract C006-010-1, hold→reveal "find the next move", relies on B004/B005
trouble-stop; no ARC step number asserted (none sourced in files read).

CLAIMS (3 load-bearing, 0 duplicates):
1. **Primary wording contradicts fragment narration — script authority
   unruled.** oned primary sentence-06: "See if you can find the next move
   before it appears on the screen." (timeline.json:513, transcript.txt:11,
   direction.json:8) vs fragment/final-script line recorded in N-110:
   "Before the answer appears, try to find the next move." Different verb
   frame (see-if-you-can vs try), different reveal noun (screen vs answer),
   clause order flipped — pulse/cue anchors on "next move" land at different
   fractions of the line under each text, so cue placement cannot be locked
   until Ravi/Hadi rule which text is authoritative. Do not silently keep both.
2. **Primary choreography adds a no-winner constraint the fragment record
   does not state.** direction.json:692: both dashed paths stay on the card;
   at "next move" the stationary junction brightens slightly; only after
   "screen" does a new diagram resolve inside the glass; a bright pip moves
   one step along the upper route "without marking a winner on the paper".
   Verify must check: no path is highlighted as correct on paper, reveal is
   in-glass and post-"screen" — a fork/dot that resolves on the card, or
   before the line ends, breaks the teaching contract even if it looks right.
3. **Voice direction assumes punctuation the primary text lacks.**
   direction.json:682 directs: "Invite the listener to find the next move.
   A comma separates the challenge from the reveal." But the sentence as
   stored (timeline.json:513 / transcript.txt:11) contains no comma. A TTS
   take generated from the stored text will not produce the directed
   challenge/reveal pause; either the stored sentence gains the comma or the
   direction is corrected — and in Ravi-only mode the resulting take still
   needs clip-level identity audit (zero non-Ravi, hard FAIL otherwise).

GAPS: script-text authority (claim 1) OPEN for Ravi/Hadi; comma/direction
mismatch; B006.md still concepts-only (sources_read: 0, gaps_open: 0 false —
already flagged N-445, not re-claimed); fork/pip timing vs spoken words
needs player frames. gaps_closed=0 (reachability noted, no reviewer-signed
closure), decision_changed=0, plan_ready=no. Never self-reviewed;
reviewer ravi, pending-review.

STATS: `N-490,B006,W,17:46,17:48,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,oned/timeline.json sentence-06 + direction.json`
