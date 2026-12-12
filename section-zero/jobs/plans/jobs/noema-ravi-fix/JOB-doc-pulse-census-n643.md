---
id: N-643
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
updated: "2026-12-11 18:14 EST"
branch: muse/sz-jobs
---
# N-643 DOC audit: pulse/onset defects census

Read-only grep of `JOB*.md` in ravi-fix/ only (546 files at snapshot, concurrent writes); no project code run. Standard in corpus: one pulse per spoken mention of a visible thing, one at a time, spacing ≥0.5s, peak −40..0ms before stressed syllable (target onset−20ms), amount 0.10 (+10% relative), attack .15/release .20, no colour change. ARC-tag: cross-cutting mention-sync. Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Mentioned in ~40% of corpus, gated in ~2%.** `pulse` in 215/546 files, `onset` in 250 — but the measurable gate (onset−20 / −40..0ms) is named in only 13 files, amount-0.10/+10% in 16, spacing/one-at-a-time in 15, `missing pulse` in 4. Only 18 files contain a peak-vs-onset table. So most pulse mentions are checklist prose, not measured peak−onset evidence; no corpus-wide pulse table (beat, mention, onset, peak, Δ, amount, spacing) exists to audit PASS/FAIL against.
2. **Concrete defects are recorded but unclosed across the whole arc, not just early beats.** B001–B035: stale pulses after Ravi voice swap worst +1365ms (B014 canoe), −1100ms (B025 yacht), −1293ms (B029 ring); B012 three numerals pulse simultaneously (one-at-a-time violation, ruling owed); B032 kayak disabled for 0.36s spacing, B030 rings disabled; missing/unmeasurable B009 vessels, B028 kayak, B031 vessel words, B035 speedboat×3 (wav absent / no node / generic mention). Later beats repeat the pattern: no B053 pulse, no B068 pulse (wood/brick spacing 0.45s <0.5 floor), no pulse for "boatness" itself in B055, B064/B065 pulses built on ESTIMATED onsets (clips not local) so peak=onset−0.02 is unproven. None of these is marked player-verified closed.
3. **Method debt makes every recorded Δ provisional.** Onsets were measured by waveform valley/rise ±~30ms (5–50ms RMS envelope), not forced alignment — `forced alignment` appears in only 3 files, and listen-verify in player is still owed (33 files mention listen/player pulse verify). Voice-swap invalidates all carried-over timings (lesson in JOB-pulses-b001-035), and v4 pulse times conflict with Ravi's live retimed takes (JOB-v5-pulses-chips-live: must NOT re-apply). Until onsets are re-measured on the placed Ravi take per beat and heard/seen in player, pulse sync cannot PASS and plan_ready stays no.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-643,ALL,DOC,18:13,18:14,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
