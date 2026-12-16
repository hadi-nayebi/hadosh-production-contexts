# PDF-SEG-CONTEXT v9 review r9 — Ravi, 2026-12-15 wake2232
Verify round: v9 is the queueR94 scope-mint fix (deliverable check
--unit <scope.unit> --segment <scope.segment> substitute from mint
scope; a minted check still carrying a <scope.*> token is a mint
defect, step 1). Claim lock PDF-SEG-CONTEXT.review.v9 held by ravi
tldr2232-context (claim.py --git exit 0, 22:36 EST). Plants run
verbatim on both real job-2 round-2 packs, root = sz-jobs mirror;
pdf_checks selftest PASS 95/95; check_types 99 files 0 defects;
producer_check 98 types 0 orphans.
step 1: claim via jobs.py, claimed_by/at before work, mint rule
target_files includes deliverables + note; v9 adds scope
substitution at mint and the <scope.*>-token mint-defect stop.
step 2: pack header unit/segment/segment_index = scope, standards
token set = minted standards_ids, carry_in none only at index 1,
every claim one cited line; unchanged from v8.
step 3: seal + readback cmp per target file, submit note
instance/result lines; unchanged.
deliverable 1: planted-fail: both round-2 mints carry substituted --unit unit-06 --segment S1, grep -c '<scope' on the deliverables line = 0 (grep exit 1, none) both sides — the v8-era unsubstituted token cannot seal; Ravi pack check exit 0 PASS, Noema pack exit 0 PASS; plants on Ravi pack: --unit U6 exit 1 "scope unit 'U6' not canonical unit-NN", --segment S2 exit 1 "header segment 'S1' != scope segment 'S2'", --standards-ids "X9 Z9" exit 1 standards mismatch, fake cite @deadbeef exit 1 "cite does not resolve".
deliverable 2: planted-fail: container_checks note on Ravi R2 submit note exit 0 PASS; check text unchanged in v9, no regression.
standards: transcript T1 locked transcript cited at sha, T2 recall exact wording; visual V5 lettering, V7 panels_per_page via segments readiness; both packs carry the identical 41-id standards line T1-T4 V1-V37.
deps: PDF-SEGMENT DONE produces segments.json (job 1 graduated);
previous PDF-SEG-CONTEXT produces carry_in pack; PDF-SEG-DRAFT
consumes; canonical unit-NN join key pinned since v8.
r8 accept carried: no open change line; v9 scope-mint fix verified
on both real round-2 mints above, which is the run evidence.

verdict: accept
