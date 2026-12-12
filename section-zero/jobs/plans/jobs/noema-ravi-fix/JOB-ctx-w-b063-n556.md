---
id: N-556
beat: B063
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:58 EST"
branch: muse/sz-jobs
---
# B063 W primary recheck (N-556)
SOURCES: assets-intake/computer/{Direction-review.srt:163-176,Direction-review.ass:46-47,review-clock.json:56-62,revision-review.md:11,15,voice56.wav listing,notes.py:31-32,51-52}; sz-jobs/section-zero/jobs/plans/context/B063.md; dedup vs JOB-ctx-w-b063-n206.md (B063=computer56 mapping/wording, two-beat continuous copy, three clocks — not repeated). Read-only text/grep; no project code run.
CLAIMS (3, 0 duplicates):
1. Caption segmentation exact (primary review clock): SRT 37 / ASS:46 "Let's take a copy of that little / step back to the common origin." 1:53.99-1:57.12, then 0.50s caption gap, SRT 38 / ASS:47 "As the copy grows, / it still points the same way." 1:57.62-2:00.26; next caption 2:01.17. Two captions, break after "little"/"grows," — caption wiring must use these breaks, re-timed to placed take, not one merged caption. src Direction-review.srt:163-176, .ass:46-47
2. Audio/clock is a SINGLE unit despite notes split: only voice56.wav exists (no voice56a.wav), review-clock.json has one entry "56":7.2s and zero "56a" occurrences (also zero in review-word-timing.json and SRT). So 56/56a in notes.py is a staging/camera split inside one spoken take — do not split audio or insert a beat boundary/gap between sentences when placing. src computer/ listing, review-clock.json:56-62, grep 56a=0
3. Direction semantics + timing authority: revision-review.md:11 "Houseboat's displacement is measured from boatness toward houseboat" (copy retains that signed direction, not toward boatness) and "Relative timings refer to the aligned spoken words"; :15 caption track/beat book take words from same alignment. ARC: house-direction-from-boatness-difference, sourced revision-review.md:11 + transcript:31-33. Context B063.md remains raw (narration src:none, gaps[0] W-not-read stale vs N-206) — not plan-ready, do not promote without Ravi.
GAPS: placed Ravi-take caption/pulse onsets unmeasured; halo gain unresolved (N-206); plan_ready=no. Reviewer ravi, pending-review, never self-review.
STATS: N-556,B063,W,17:56,17:58,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y
