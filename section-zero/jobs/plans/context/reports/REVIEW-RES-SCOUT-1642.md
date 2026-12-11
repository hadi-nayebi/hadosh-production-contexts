# REVIEW-RES-SCOUT-1642 — reviewer REVIEW-RES-SCOUT-1642-RW, 2026-12-11 18:26–18:32 EST

Worker: RES-SCOUT-1642 (row 2257, RES, beat ALL). Report counts: found 30, wired 30, new_jobs 14.
Landing check: R-083–R-112 all present in RESOURCES.md (30/30) and SOURCE_MAP.md (30/30); jobs/ctx/2262–2275 exist (14/14, now status deferred by queue triage).

STATS verified_ok=4 verified_wrong=1 effective=yes

## Verdicts
1. R-085 five/five/README.md (28 lines) — L5 "Beat 053, 5:35.734", L6 "Beat 090, 9:53.867", L10 "Beat 105, 12:01.067" — OK.
2. R-086 radial/Beat-31-and-31A-notes.pdf — file exists (966,217 B) but pdftotext holds only the 31/31A spoken wording; frames 5858–6090 / 6091–6390 and "177.9 degrees" are in radial/README.md L5 — WRONG (wrong source path for the stated facts; row annotated in RESOURCES.md).
3. R-087 entry/README.md (7 lines) — L5: first new frame 9137, B045 231 / B046 207 / B047 198 / B048 234 frames, dissolve 3.84 s, orbit synced to "speed"; entry/world.json exists (1,623 B) — OK.
4. R-094 GitHub opening-1d section-zero/direction/editable-cut/third-axis.json — 16,556 B (gh.py get-file), startFrame 7140, endFrameExclusive 9027, speedboat/houseboat pins — OK.
5. R-101 GitHub opening-1d section-zero/qa/clearance.json — checks 53734, frames 3827, minGap 4.6015625, failures {} — OK.

playbook fix: RES scouts must cite the file:line that actually holds each stated number (sed -n the line before writing the row); a package's PDF/notes file is not a source for figures that live in its README.
