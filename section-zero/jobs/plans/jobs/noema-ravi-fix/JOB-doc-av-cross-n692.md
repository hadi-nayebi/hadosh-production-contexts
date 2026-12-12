---
id: N-692
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:25 EST"
branch: muse/sz-jobs
---
# N-692 DOC audit: voice/caption/music cross-dependency packet

Read-only grep of 591 `JOB*.md` in ravi-fix/ only; no project code run. Census: voice/Ravi-only 384 files, caption 53, music 24, caption+music co-mention 8, all three 6. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Voice is the upstream clock for both other tracks, but no gate re-checks all three together after a voice change.** Timeline is "timed to Ravi takes; placed voice clips never move without Ravi-serialized time insert" and music is "ducked 10–14 LU under voice" (JOB-CONTEXT-ChatGPT-established.md:45), while captions must equal the placed take, not final_script (JOB-captions-b001-035.md:35-36,63: B015 caption silently wrong in RAVI ONLY while identity validator passed; B027/B030 caption matches old placed narration, expanded wording unspoken). Yet the verify pass explicitly left "pulses/captions/labels/music … not re-verified" (JOB-VERIFY-ravi-zero.md:39) and identity PASS (41/41, :38) was claimable with caption/music open. Dependency rule owed: any take/wording/slot change re-opens caption==take-text, pulse onsets, and duck/bar alignment in one packet; none of the three may PASS on a stale voice clock.
2. **A B027/B030 time-insert is a three-track retiming, not a voice-only job, and its downstream costs are unpriced in every doc.** Expanded B027/B030 wording "still needs a time-insert/retiming job" (JOB-INTEGRATE-ravi-zero.md:65; slot overflows at :50), captions doc says expansion needs "time-insert/retiming … then caption+take update together" (JOB-captions-b001-035.md:58) with no per-clip caption split/timing for multi-clip beats (:54,60), and the only structural music record is one edit fading at 240.052s on a bar line (JOB-music-motion-b001-035.md:28). Inserting seconds before B035 shifts that bar-line fade and every later caption cue; no JOB doc recalculates music bars/fade or caption timing for the insert. Ravi packet must price insert seconds + caption re-split + music re-bar together before Hadi is asked to approve the wording.
3. **Cross-track co-mention is near-absent outside the ending, and there the three are listed as parallel rulings when they are actually sequenced.** Only 8/591 files mention both caption and music, 6 mention voice+caption+music (grep census above) — so per-beat ctx docs can close voice, caption, or music in isolation with no cross-check. The ending packet lists wording pick, voice mode, music settle (1.5–2s, unplaced), and caption state (unwired) as separate items (JOB-doc-ending-v2-n406.md:32), but caption text cannot settle until wording+voice mode are ratified, and music-settle duration changes total runtime/caption end timing (cf. JOB-doc-ending-a-cap-n684.md:23, settle eats cap margin). Order owed: wording → voice mode/take → caption wiring/text → music settle placement → cap re-sum; asking Hadi for music/caption rulings before wording/voice is asking downstream-first.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-692,ALL,DOC,18:25,18:25,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
