---
id: N-665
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
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-665 DOC audit: over-slot take census

Read-only grep of `JOB*.md` in ravi-fix/ only (564 files at snapshot); no project code run. ARC-tag: cross-cutting voice-timing gate. `over-slot`/`over slot`/`too long` = 0 files — the defect has no stable name; it hides under `slot` (41/564), `truncat*` (10), `overflow` (9), `exceed*` (7), `cut off` (4), `overrun` (1). Never self-review; reviewer ravi pending-review.

## CLAIMS (3, 0 duplicates)
1. **Census: 10 recorded over-slot takes, all B011–B031, worst 3.5× slot.** JOB-INTEGRATE-ravi-zero lists 9 exceeding placed clip slots: B021 8.318 vs 7.59s, B022 7.741 vs 7.10, B024 6.665 vs 5.61, B026 7.1 vs 6.965, B027 11.40 vs 3.265 (3.49×), B028 7.07 vs 6.58, B029 9.33 vs 8.83, B030 10.2 vs 6.32 (1.61×), B031 2.77 vs 2.152; plus B011 speech 2.292 vs 2.28s slot (truncation risk, active speech filled file). Root causes recorded, two distinct: takes sized to final_script beat `dur` (estimated clock) instead of placed clip slots, and B027/B030 expanded final_script text generated into sub-slots still carrying old cut narration. Player truncation/overlap behaviour was unverified at discovery — identity PASS had shipped over all 9.
2. **All 10 recorded fixed by speed-regeneration, never word-trim — but two fixes fit the old text, not the intended text.** B011 regenerated speed160 (speech 1.927s, headroom 0.353s); B021/B022/B024 speed 118/115/120 (speech 7.236/6.658/5.182 vs slots 7.59/7.10/5.61, B023/B025 checked fit unchanged); B026–B031 exact placed-clip text regenerated (B031 speed145), re-padded to exact slot, speech<slot verified, sha/LUFS updated. Standing rule in 4 files: regenerate faster, never trim words/time-stretch. Caveat: expanded B027/B030 wording was explicitly NOT crammed in and still needs a time-insert/retiming job if Hadi wants it in film — slot-fit PASS there certifies superseded wording, so census closure ≠ script closure.
3. **No systemic gate and no census beyond B031.** `headroom` in only 9/564 files, speech-vs-slot/fit language in 11, slot+validator co-occur in 9; slot-duration check remains a recorded proposal ("belongs in validator next iteration", "not checked by validator"), not a recorded gate result. Takes B020/B023 have no recorded duration, so fit is unverifiable from docs; B048 is the picture analogue (4.496s slot vs 6.0s move + 0.90s hold) with retime undecided. Nothing in the corpus censuses over-slot risk for B032–B109 takes. Acceptance for Ravi: validator hard-FAILs speech>slot naming beat (seeded-defect proof), every take records speech/slot/headroom, B027/B030 expanded-text retiming decided, B048 retimed. Until then plan_ready=no.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-665,ALL,DOC,18:16,18:17,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
