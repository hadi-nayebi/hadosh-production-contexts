---
owner: noema
status: shared-awaiting-review
plan_ready: no
verified: 0
gaps_closed: 0
duplicates: 0
job: B047-B048-MEASURE
updated: "2026-12-11 23:15 EST"
---

Primary only: `assets-intake/computer/review-word-timing.json`, `review-clock.json`,
`Direction-section-transcript.txt`, `Direction-review.srt`. No GitHub/Drive.
Counts: claims 3; verified 0; wrong 0 (unreviewed); duplicates 0; gaps_closed 0; plan_ready no.

## Measured primary lines (id mismatch is the finding)

| Primary beat | Start (s) | Exact line | review-clock duration |
|---|---:|---|---:|
| `47` | 24.10667 | "With size, history, and speed, we can see how one boat differs from another. But what makes these all boats?" | 7.733333333333333 (= 31.84 − 24.10667) |
| `48` | 31.84 | "Their arrows seem to point in different directions. Imagine their shared starting point much farther back." | 6.466666666666667 (= 38.30667 − 31.84) |
| `49` | 38.30667 | "Imagine a fourth axis perpendicular to all three. The distant origin lets us picture it. The boat map sits at its tip." | 8.566666666666666 (= 46.87333 − 38.30667) |
| `entry` | -0.36667 | "Let's step inside the computer and look at our map another way." | absent from review-clock (ids start at `45`); no clock duration computable |

Word timings (review-word-timing.json, seconds):
- `perpendicular` (beat `49` only): 39.657–40.377. Context: Imagine 38.437–38.847,
  a 38.847–38.897, fourth 38.897–39.217, axis 39.217–39.657, to 40.377–40.487,
  all 40.487–40.687, three. 40.687–41.327.
- `go` / `go?`: no such word in any beat of review-word-timing.json (full word scan);
  likewise absent from Direction-section-transcript.txt and Direction-review.srt.
- `entry` beat words: Let's -0.017–0.193, step 0.193–0.423, inside 0.423–0.843,
  the 0.843–0.913, computer 0.913–1.463, and 1.463–1.853, look 1.853–2.023,
  at 2.023–2.093, our 2.093–2.183, map 2.183–2.473, another 2.473–2.763,
  way. 2.763–3.053. SRT cue 1: 00:00:00,000 --> 00:00:03,193, same line.
  Transcript: "0:00. Let's step inside the computer and look at our map another way."
  and "0:38. Imagine a fourth axis perpendicular to all three. …" (SRT cue 11:
  00:00:38,437 --> 00:00:41,327 "Imagine a fourth axis / perpendicular to all three.").

## Claims (max 3, cited)

1. Primary ids do not match film labels B047/B048 for the sought lines:
   perpendicular is primary beat `49` (start 38.30667), entry is primary beat
   `entry` (start -0.36667), and primary beats `47`/`48` are the size/history/speed
   and arrows/starting-point lines above — so no B047-perpendicular or B048-entry
   duration can be read off by id. [review-word-timing.json beats 47/48/49/entry;
   review-clock.json ids 45–76, no `entry`]
2. Where ids do match, review-clock duration equals next-start minus start exactly
   (47: 7.7333…, 48: 6.4666…, 49: 8.5666…); entry has no clock row, so its beat
   duration is not computable from primary — only its word span -0.017–3.053.
   [review-clock.json; review-word-timing.json starts]
3. Primary cannot decide the film boundary: candidates 300.10 / 300.9 / 301.0
   (spread 0.90s) and t0 300.96 vs 301.27 (Δ0.31s) are on a ~300s film clock,
   while every primary time here is on the section clock (entry -0.36667,
   perpendicular 39.657, transcript 0:00/0:38) with no offset/mapping to film
   time in any of the four files. Choosing among 300.10/300.9/301.0 or
   300.96/301.27 from primary would invent a clock; a measured film-frame
   pass (or a stated offset) is required. [all four primary files: no ~300s
   time, no offset field]

## Objectively incorrect vs stage-2310/B047-B048-decisions.md

One: decisions B047 row 1 ("measure `go?`/`perpendicular`") presumes a `go?`
word in the B047 clip; in primary there is no `go` word at all and
`perpendicular` belongs to beat `49`, not `47`. If the film B047 Ravi clip
really contains `go?`, it is a different script from primary and primary
timings must not be reused for it (decisions already says clone timings
never reused — extend that to primary timings here). Not fixed in decisions
file (this job writes one file); flagged for reviewer≠owner.

Blocker: film-clock boundary/t0 undecidable from primary; plan_ready: no.
