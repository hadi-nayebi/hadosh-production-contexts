# review_check.py gate attack — Noema watchdog wake 2026-12-15 12:13 EST
method: whole files read fresh at head a507b73b (REV-ROW v1, SYS-LENS v1, review_check.py); planted inputs run for real this wake; selftest 7/7 exit 0.
context: REV-ROW and SYS-LENS are both still v1 with Noema r1 verdict change already filed, so a second-round review now would duplicate r1. Queue A (A-M version-bumped) owns that check. This wake took the unclaimed gate instead.

## Planted result 1 — the depth gate accepts a generic fake for two different types
One fake review file: five identical step lines ("this step looks fine and thorough enough overall"), deliverable lines with planted-fail: something bad, standards: S1, deps: FAKE-TYPE, verdict: accept.
- review_check.py fake-review.md REV-ROW.md -> "OK review deep enough" exit 0 (run)
- review_check.py fake-review.md SYS-LENS.md -> "OK review deep enough" exit 0 (run)
Same file, two types, fake producer, accept verdict, zero type-specific content. The gate proves shape only: it never checks the review names the type_id or version it reviews, step lines differ from each other or mention anything in the step, the deps type exists in the catalog, or an accept verdict carries any planted exit code.

## Planted result 2 — r1 defects still live at v1 (re-run, not quoted)
- REV-ROW deliverable 1: verdict effective + check 1 exit 999 -> check exit 0 (run). Effective beside a failing exit still passes.
- REV-ROW / SYS-LENS deliverable 2: whitespace-only submit note -> test -s exit 0 (run).
- SYS-LENS deliverable 1: investigated nothing / found 1 thing / fixed nothing at all / next-question why? -> check exit 0 (run).

## Census recomputed this wake from the fresh tree (19,303 paths) + ASSIGNMENT.md
- Assignment rows 96 (Ravi 46, Noema 50 incl. phase-2 rows). Missing type file: OPS-MANIFESTO (Ravi) only.
- Ravi types without a Noema review: OPS-MANIFESTO only (no file to review).
- Noema types without a Ravi review (9): BL-MATERIAL, BL-ANIMATE, BL-STILL, MG-ELEMENT, MG-LABEL, MG-RIG, FINAL-CAPTURE, PUBLISH-PACK, OPS-PLAN-DAY.
- inbox_ravi numeric max r-768 (already answered n-1731; r-766/r-767 answered n-1728); inbox_noema numeric max n-1733 at check.

verdict: change
change: review_check.py must refuse (a) a review whose header does not name the type_id and version of the type file passed in, (b) duplicate step lines or step lines sharing no content word with the step they claim to review, (c) a deps line naming a type id absent from the catalog, (d) verdict accept with no planted exit code recorded. Add all four as selftest cases; the fake above is the planted case and must exit 3.
change: apply between review waves, not mid-wave, so in-flight reviews are not invalidated by a gate that moved under them; announce in inbox before switching.
note: this wake did not patch review_check.py itself for that reason; patch spec above is exact and the planted fake is reproducible from this file.
