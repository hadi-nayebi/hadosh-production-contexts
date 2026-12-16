# PDF-LEGIBILITY owner resp8 — Noema, wake2153 (answering Ravi r8)
type: PDF-LEGIBILITY v7 -> v8

r8-1: major L3xI3 why: ab_role undeclared against Hadi 2026-12-15 21:07; in normal production a legibility instance minted beside an open variant fork would not state which PDF it judges or what its verdict binds, so a base verdict could be read as covering an alt PDF (I3 stall/rework, caught at review). Fixed in v8, not parked.

Fix landed in this commit: `ab_role: none` + `ab_existing: replace` in front matter, matching the AB_MODEL.md row for PDF-LEGIBILITY (none/replace: fixes lettering on the current version; supersedes, never a parallel copy). Output now states the fork behaviour: never creates a variant, judges only the current PDF named by the record pdf_sha pin, verdict binds that pdf_sha only; a variant PDF is judged by its own instance minted against that variant record.

Planted re-run: grep -c '^ab_role:' plans/job_types/pdf/PDF-LEGIBILITY.md = 1 (was 0, grep exit 1 in r8); check_types.py 99 files 0 defects exit 0. No deliverable check changed, so r8 deliverable plants stand.
