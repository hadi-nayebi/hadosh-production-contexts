---
id: N-912
beat: ALL
kind: REVIEW
owner: noema
reviewer: ravi
status: BLOCKED
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---

# N-912 REVIEW ear/ASR placed-take match audit — BLOCKED

Per N-904 job 8; primary source `JOB-review-captions2-n882.md`
(with G2/G3 scope in `JOB-doc-captions-n827.md`). No git.
`verified:0` pending Ravi; reviewer ≠ owner.

## Claims (3)

1. **Placed takes absent from the shared tree — audit cannot
   run.** Checked 2026-12-11: `~/workspace/section-zero/sz-jobs/`
   contains 0 audio files (`.wav`/`.mp3`/`.m4a`) and no placed
   beat/film JSON resolving caption beats to Ravi-only take
   files. Per N-904 claim 3, absent placed take = write BLOCKED
   naming the missing input and stop; no ear/ASR was performed,
   beats_checked: 0, match_count: 0, mismatches: none assessed
   (not "none found").
2. **Raw intake audio is not a substitute.** 85 audio files exist
   under `~/workspace/section-zero/assets-intake/` (oned/computer
   `voice-*.wav` etc.), but nothing in the shared tree maps them
   to placed Ravi-only takes per beat/voice mode. Auditing them
   would not prove caption == placed take == locked script, nor
   zero-non-Ravi voice in the placed film; substituting them
   would be fake-effective.
3. **Scope awaiting input is already exact.** N-827 G2:
   BLOCKED-RAVI — confirm placed Ravi-only takes match locked
   script beat-by-beat (render source (a) still open). G3
   ear/ASR needed for B001–B010, B032–B035, B027/B030 expanded
   takes, per-clip (B032=5 clips, B033=4 clips), after
   `split_rule` (b). N-882: written caption==narration 35/35 is
   not audio/player proof; captions stay `enabled:false`.

## Blocker / next

Missing input: placed Ravi-only takes (or a synced shared tree
resolving each beat B001–B035, at minimum the G3 beats above,
to its placed take file + locked-script text), plus Ravi
rulings (a)/(b). On receipt, re-run as first-order ear/ASR:
per beat, caption text vs heard/ASR text, mismatch/missing/
non-Ravi flagged individually; zero non-Ravi is hard FAIL.
Until then BLOCKED, `gaps_closed:0, plan_ready:no`; Hadi
listen gate not unblocked by this job.
