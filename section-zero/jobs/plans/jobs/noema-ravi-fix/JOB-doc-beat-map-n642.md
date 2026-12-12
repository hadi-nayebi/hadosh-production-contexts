---
id: N-642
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
# N-642 DOC audit: beat-package mapping table DRAFT (from JOB docs only)

Read-only grep of `JOB*.md` in ravi-fix/ only (546 files at census; live concurrent writes, snapshot not ledger); no project code run, primary packages not opened. ARC-tag: pipeline-integrity. Draft for Ravi ratification — NOT authoritative, never self-review.

## DRAFT TABLE (prose-mined; `?` = no explicit JOB-doc statement found)

| Film beats | Package (per JOB docs) | Package numbering |
|---|---|---|
| B001–B020 | `oned/` (B001–B009 speech-matched subset) | direction/beat-04, beat-05 ≠ film B004/B005 |
| B021–B033 | ? (no range statement found; oned ends B020, glaze starts B034) | ? |
| B034–B038 | `glaze/` | ? |
| B038–B048 | `workshop/`+`flower/` (B043–B047 workshop; B048 also entry/+voidblend/) | ? |
| B049–B086 | `computer/` (ChatGPT beats 45–76 cited; voice46=B050) — exceptions below | exact rows below |
| B068 | `comment/cont-takes/68` (inside computer range) | film-numbered |
| B069–B070 | phantom/zero-length placeholders; compress voice60b/61/62 | computer 69/70 are real (=B082/B083 region) |
| B083–B091 | `review/voice/83–86,90,91` | film-ish, gaps at 87–89 |
| B087–B089 | `comment/` (B087=take 87, NOT computer 74/voice74); B091 `overlay/voice91` | film-numbered |
| B092–B107 | `grounded/takes/voice80…` (B095 grounded/+continuity) | offset, exact rows ? |
| B108–B109 | ? + B108 id collision (ending vs parked next-video attention) | ? |

Computer exact rows mined: B050=voice46, B052=48, B054=49a, B055=50, B056=51, B057=52, B058=53 (stale 52 superseded), B059=53a, B060=54, B061=54a, B062=55, B063=56, B064=57, B065=58, B066=59, B067=60, B071=63, B073=64, B074=65, B075=65a, B076=66, B077=66a, B078=67, B080=67b, B081=68, B082=69, B083≈70 (do-not-time-from warning only), B084=72, B085=72, B086=73. Missing exact: B049, B051, B053, B068–B070, B072, B079, B087+ (computer voice ends voice76 per JOB docs).

## CLAIMS (3, 0 duplicates)
1. **Range-level mapping is recoverable, exact-level is not.** Package mentions: computer 228/546 files, oned 166, glaze 113, grounded 91, workshop 85, comment 57, flower 34, overlay 16. Ranges above are each stated in-corpus, but exact package-beat rows exist only for computer B050–B086 (28 rows, 6 letter-suffixed splits); oned/glaze/workshop/grounded have range statements with no per-beat rows, and B021–B033 + B108–B109 have no package range at all in JOB docs. This draft therefore cannot be used to fetch a specific take outside computer B050–B086 — match by narration, never number.
2. **Overlaps/exceptions break any one-package-per-beat table.** B038 is in both glaze (B034–B038) and workshop/flower (B038–B048); B068 comment sits inside computer B049–B086; B083–B091 review overlaps comment B087–B089 and overlay B091; B084 and B085 both claim computer 72; B058 carries stale =52 alongside corrected =53. A ratified table needs a primary+secondary column and seam rulings (computer-72 split first), not a single package column.
3. **No machine-readable source exists to cite.** 0 JOB files carry frontmatter `package:`/`source_beat:`/`computer_beat:`; 57 reference SOURCE_MAP/INTAKE_MAP by name but the map lives outside JOB docs. Until Ravi ratifies this draft (filling `?` cells + seam rulings) into one citable table or frontmatter field, every W/CODE job re-derives mapping from prose and plan_ready stays no for beats cited by bare package number.

gaps_closed=0, duplicates=0, plan_ready=no, effective=pending-review.

STATS: `N-642,ALL,DOC,18:13,18:14,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
