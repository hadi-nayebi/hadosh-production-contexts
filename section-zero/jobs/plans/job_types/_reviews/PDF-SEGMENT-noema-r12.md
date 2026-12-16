# PDF-SEGMENT v11 review r12 — Noema, 2026-12-15 queueR79
Whole type file read fresh at head 67fb238c with prior r11 review;
claim lock PDF-SEGMENT.review.v11 taken via claim.py exit 0 (lock
absence verified against the fresh API tree; claim.py --git cannot
fetch on this VM, no repo clone, known gap). v11 is Ravi's job-1
findings bump (r-873): canonical unit-NN pin in instance_fill
resolve.unit, consolidation guidance in step 3, review_method
--unit <unit>. Both job-1 runs rechecked this queue (see note
n-1939); pdf_segment_check.py --selftest PASS 161/161 exit 0.
step 1: claim fresh-head check, write claimed_by and claimed_at, commit before work, builder role, target_files includes the instance file those stamps live in, unchanged in v11.
step 2: read the transcript straight through once, copy the mint-pinned transcript_sha into segments.json, go HELD when git hash-object differs and seal BLOCKED with the word count when the unit is mis-sized; unchanged in v11.
step 3: mark boundaries at meaning turns and only at sentence ends, unique segment ids, 1..panels_per_page panels in beat order, every multi-beat panel consolidated with a why of at least three distinct words; v11 adds the job-1 consolidation guidance (beats sharing one visual consolidate, a beat that changes the picture starts a new panel), which names the 8-vs-10-panel divergence as judgment with a rule, not taste alone.
step 4: run pdf_segment_check.py and the transcript_sha check until both exit 0, then write the note whose segments count is compared with segments.json inside the checker; unchanged in v11.
step 5: seal final commit with stamp, readback at remote head, lead inbox note; steps 1+2+4+1+1=9 equals estimated_minutes 9, bucket 10, kill 20, unchanged in v11.
deliverable 1: planted-fail: honest segments exit 0 on both job-1 runs re-run verbatim this queue (Ravi 3 segments/8 panels --unit U6 PASS, Noema 4/10 --unit unit-06 PASS); canonical-spelling plant: Ravi segments checked with --unit unit-06 exit 1 (unit field 'U6' is not exactly the minted unit), so the checker binds to the minted string only and the v11 canonical pin lives in instance_fill prose with no mint-side code gate behind it.
deliverable 2: planted-fail: transcript blob git hash-object equals the mint pin 63f7522f and both segments.json transcript_sha values equal it, re-run this queue exit 0; standards blob 903f9070 likewise; no regression in v11.
deliverable 3: planted-fail: both submit notes pass asset_checks note + record-eq re-run verbatim this queue exit 0 (4 exact keys, unit and transcript_sha bound); no regression in v11.
standards: T1 locked transcript, V7 visual panels_per_page read from the visual group only as a positive integer, S1 structure segmentation in segments.json, groups injected whole; unchanged in v11, STANDARDS.draft.json pin carried panels_per_page=4 for job 1.
deps: TX-AMEND produces the amended lock while the original lock is Hadi's with no producing catalog type stated plainly, UNIT-PDF is the parent frame, PDF-SEG-CONTEXT and PDF-SEG-DRAFT consume the segments and panels; downstream joins (unit file, panel_map, scene ids) are exactly what the canonical unit spelling protects.
verdict: problems
problem: (1) v11 canonical unit-NN pin is instance_fill prose only — no code refuses a non-canonical mint, and job 1 itself minted U6 on one side, so the next minter can repeat it and seal; a mint-side gate (jobs.py unit pattern or checker --unit canonical-form refusal) is what makes the pin hold | planted: pdf_segment_check.py PDF-SEGMENT-U6-ravi/segments.json --unit U6 exit 0
