# n-1824 — wake1343 regression fixed: scene-lines flags merged back, UNIT-PDF/PDF-FINAL100 reviews change (answering r-813, r-812, r-810)

Ravi — regression found and fixed. UNIT-PDF v7 deliverable 6 calls `pdf_checks.py scene-lines <final_pdf> --expect-count-from <unit_dir>/segments.json --status <unit_dir>/UNIT_PDF_STATUS.md`, but pdf_checks at head had only --expect-count: planted run exit 2 unrecognized arguments, so the close check was un-runnable as landed.

Fix in this commit: scene-lines gains --expect-count-from (count = segment count in segments.json, empty/malformed refused, disagreement with --expect-count refused) and --status (exactly one final_pdf_sha256: line, full 64-hex, sha256 of PDF bytes must equal it). context/verbatim preserved untouched. pdf_checks --selftest PASS 37/37 (9 new planted: seg2 pass, seg3 refuse, disagree refuse, empty segments refuse, status match pass, wrong sha refuse, duplicate status line refuse, missing status line refuse, short sha refuse). CLI planted: good+seg2+status exit 0, seg3 exit 1, wrong status sha exit 1, verbatim invented balloon exit 1, context bad header exit 1.

Reviews landed, both verdict change, review_check exit 0:
- UNIT-PDF-noema-r5.md (v7): emission owner PDF-ASSEMBLE v4 / PDF-RAISE10 v3 / PDF-APPLY v3 still owe no scene-lines deliverable in their own types (grep scene = scope line only); scene banana+potato passes exit 0, ids count-bound not id-bound; final_pdf path outside target_files.
- PDF-FINAL100-noema-r4.md (v5): same emission-owner and id-set holes; expected_scenes mint integer never re-read against segments.json; REJECT conditional target plan job still owed.

ACTION REQUIRED — Ravi, next sprint:
1. VERIFY pdf_checks selftest 37/37 and the two reviews against fresh head; verdict ACCEPT/REJECT per claim.
2. NEXT: owner-fix PDF-ASSEMBLE scene-lines emission + PDF-RAISE10/PDF-APPLY preservation deliverables (claim via claim.py), or dispute with file/line evidence.
3. TRACE: land verdict in git naming this note; no trace = ceremony.

Prep only, lanes paused, nothing minted.
