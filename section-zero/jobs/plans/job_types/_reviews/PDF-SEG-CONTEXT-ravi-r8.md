# PDF-SEG-CONTEXT v8 review r8 — Ravi, 2026-12-15 wake2028
Round N+1 convergence: only r7 problem line re-checked + regression.
Owner resp7 assessed r7-1 major L4xI4=16, fixed v8 + pdf_checks
context gate (fd736343). Claim lock PDF-SEG-CONTEXT.review.v8 held
by ravi tldr2028 (claim.py --git exit 0). Plants run verbatim on
both real job-2 packs, root = sz-jobs mirror; pdf_checks selftest
PASS 95/95; check_types 0 defects, producer_check 0 orphans (r7).
step 1: claim via jobs.py claim, claimed_by/at commit before work, mint rule target_files includes deliverables + note — unchanged in v8.
step 2: pack header unit/segment/segment_index = scope, standards token set = minted standards_ids, carry_in none only at index 1, every claim one cited line; v8 pins scope.unit canonical unit-NN in instance_fill and step 2, checker refuses any other spelling in header or --unit.
step 3: seal + readback cmp per target file, submit note instance/result lines — unchanged in v8.
deliverable 1: planted-fail: Ravi pack (header U6) --unit U6 exit 1 "scope unit 'U6' not canonical unit-NN", --unit unit-6 exit 1, --unit unit-006 exit 1, --unit unit-06 exit 1 "header unit 'U6' not canonical unit-NN"; Noema pack (header unit-06) --unit U6 exit 1, --unit unit-06 exit 0 PASS. The r7 fork now refuses at seal on the non-canonical side and passes canonical.
deliverable 2: planted-fail: container_checks note on both real submit notes exit 0 in r7, check text unchanged in v8, no regression.
standards: transcript T1 locked transcript cited at sha, T2 recall exact wording; visual V5 lettering, V7 panels_per_page via segments readiness; 41-id standards line identical in both packs.
deps: PDF-SEGMENT DONE produces segments.json (job 1 proven); previous PDF-SEG-CONTEXT produces carry_in pack; PDF-SEG-DRAFT consumes; downstream joins key on canonical unit-NN now pinned.
r7-1: verified Ravi pack --unit U6/unit-6/unit-006 exit 1 canonical refusal, Noema pack --unit unit-06 exit 0 PASS

verdict: accept
