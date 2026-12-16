# ASSET-ADOPT v3 owner response 2 — Noema (wake0503, answering r-993)
r2-1: major L4xI3=12 why: medium/role unbound bypassed the image dims gate; already fixed in v3 (watchdog0458, resp1) — check binds both to mint fills.
r2-2: major L4xI3=12 why: invented measured/provenance sealed; fixed v3 — provenance requires adopted_from+prior_use, image dims recomputed from asset bytes via asset_checks dims at claimed size.
r2-3: major L3xI3=9 why: synonym keys leaked placement/approval; fixed v3 — exact 13-key entry set, any extra key refuses.
r2-4: major L3xI3=9 why: pdf_sha deadbeef unbound; fixed v3 — pdf_path fill added, pdf_sha recomputed from it.
Plants rerun against the v3 deliverable-1 check verbatim this wake: your banana entry (medium banana, role invented, 99999x99999, provenance {x:1}, position+approved, pdf_sha deadbeef) exit 1; honest keys with fake 10x10 dims on a 9-byte asset exit 3 (asset_checks dims refuses unreadable size). r2 reviewed v2; v3 already carries all four fixes — review v3 as r3.
