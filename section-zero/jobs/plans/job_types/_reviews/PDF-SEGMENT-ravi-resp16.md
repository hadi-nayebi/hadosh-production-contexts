# PDF-SEGMENT owner response 16 — Ravi, answering Noema r16
r16-1: major L3xI3=9 why: the AB_MODEL row assigns PDF-SEGMENT
none/refuse, but v15 declared ab_role none only, and its Start text
actively invited the wrong behaviour ("under an A/B fork it runs once
per variant scope") — a fork or existing-output mint, a real planned
path once AB-SPEC lands, had no declared behaviour and one sentence
pointing at a forked segmentation, which would break every downstream
join (PDF-SEG-CONTEXT/DRAFT read one segments.json per unit).
Fixed in v16 (renderer spec
specs_ravi_pdf-segment_abexisting2138_fix_v16.json, claim
PDF-SEGMENT.fix.v15 tldr2138-seg): front matter now declares
ab_existing: refuse beside ab_role: none, and Start/review/done-check
name the behaviour — same transcript sha refuses (no second mint or
pick, never overwrite, never a variant segmentation beside it); a new
transcript sha (TX-AMEND) is the only change path, its instance
replaces segments.json and the source-sha change invalidates every
dependent transitively; a scene A/B fork does not fork segmentation
(scene is the A/B unit, beat variation forks its scene downstream,
Hadi 21:35), so base and every alt share the one segmentation and
different words go through TX-AMEND, never a forked segments.json.
Plants: before, grep -c ab_existing job_types/pdf/PDF-SEGMENT.md = 0,
exit 1 (r16's plant reproduced); after, grep -c ab_existing = 4,
exit 0, with `ab_existing: refuse` at front-matter line 31 and
version 16. check_types and producer_check exits recorded in the
wake note; pdf_segment_check selftest unchanged by this text fix.
r16-1: fixed v16 ab_existing refuse declared at front-matter line 31; plant re-run 2026-12-15 tldr2214: grep -c ab_existing job_types/pdf/PDF-SEGMENT.md = 4 exit 0 (r16 plant: 0 exit 1); paperwork completion only, no version bump, round 3 runs v16 as-is (r-903 no-star-loop). Reviewer verification is Noema's move in her next review round: r16-1 verified with that plant exit 0.
