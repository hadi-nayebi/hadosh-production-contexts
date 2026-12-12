---
id: N-612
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
updated: "2026-12-11 18:08 EST"
branch: muse/sz-jobs
---
# N-612 DOC audit: gaps_closed evidence, N-489..N-605 (read-only grep JOB*.md, no project code run)

Method: frontmatter `gaps_closed:` is the count source (117 job files with id in N-489..N-605; exactly 12 have `gaps_closed: 1`, none >1). Dedup: no prior gaps-evidence audit in range grepped; 0 duplicates.

## Claim 1 — the 12, each with named gap + primary source in-body (11/12 explicit)
| id/beat | gap closed (as stated) | evidence cited in job |
|---|---|---|
| N-500 B011 | voice-11 identity (closes N-432 gap) | oned direction/name-tag/voice-recipe.json: "Same authorized Hadi reference as beat 10" |
| N-508 B020 | primary cue-sheet existence | oned direction/closing-question/shot.json cues + alignment.json times |
| N-509 B049 | B049.md "review-word-timing.json not read" | computer/review-word-timing.json beat "45" word times |
| N-510 B050 | N-114 primary-unread gap for B050 | computer Direction-section-transcript.txt:5, Direction-review.srt cues 5–6 |
| N-517 B022 | computer-vs-B022 routing ambiguity | computer/README.md:3 (beats 45–76) + grep zero B022 hits |
| N-520 B025 | B025.md "style sheet not cited" (runabout label) | glaze source/make_map.py label→namefont; scene/style.py namefont 32px |
| N-525 B030 | B030.md "style sheet not cited" | glaze production-notes.md type spec; source/early.py:37; checkpoint.json |
| N-528 B033 | **none named — see claim 2** | claims sourced (scene.py:42,63,97,110) but no closed gap stated |
| N-531 B036 | checkpoint-metrics provenance/authority for B036 | glaze checkpoint.json verified=encode/rim metrics only, end_beat 37 |
| N-534 B039 | glaze/B039 package boundary (frame 7298 handoff) | glaze checkpoint.json end_beat:37 frames:7298; B039.md flower interval [7298,7517] |
| N-545 B052 | N-195 "recede split unquantified" | computer shot_clock.py poses, reveal.py:25-26, render.py:208,216 |
| N-555 B062 | N-205 "pose-clock conversion unquantified" | computer shot_clock.py:15, purpose_return.py:170,172 |

All 12 claim 3 sourced claims in-body (STATS sourced=3 where 19-col present; N-509/N-510 give src lines per claim). Sourced ≠ verified: all done-unreviewed, reviewer ravi pending-review.

## Claim 2 — N-528's gaps_closed:1 is unsupported and self-contradictory
JOB-ctx-w-b033-n528.md frontmatter says `gaps_closed: 1`, but its Gaps section lists only open gaps (words.py absent, kept-picture unidentified, no B033 timing spec) and claim 2 itself calls the missing words source "(gap)"; its STATS row carries 0 in the position where the other 19-col rows of the 12 carry 1. Ravi should strike it to 0 or name the closed gap — defensible total is 11, not 12.

## Claim 3 — STATS rows cannot corroborate the count; format drift in the 12
STATS column-12 =1 also appears on frontmatter-`gaps_closed: 0` jobs in range (e.g. N-489, N-602, N-604), so that column is not a gaps_closed field and must not be summed as one. Within the 12, N-509/N-510 use key=value STATS (no sourced count, no times) and N-500 appends extra columns past 19 — dashboard parsers keying on STATS will miscount/misparse these three; frontmatter grep is the only reliable count until Ravi normalises.

gaps_closed=0 (audit; N-528 defect flagged, not fixed — not owner), duplicates=0, plan_ready=no, reviewer=ravi pending-review, never self-review.
STATS: N-612,ALL,DOC,18:07,18:08,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y
