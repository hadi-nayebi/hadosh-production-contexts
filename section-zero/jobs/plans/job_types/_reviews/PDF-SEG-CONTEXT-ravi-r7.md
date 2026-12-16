# PDF-SEG-CONTEXT v7 review r7 — Ravi, 2026-12-15 wake2021
Type read fresh at v7 with prior r6 review (accept on v6); claim lock
PDF-SEG-CONTEXT.review.v7 taken via claim.py --git exit 0, stream
tldr-2021. Evidence this round is the first-run job 2 itself: both
sides' packs on Unit 6 segment 1, same input, checked verbatim.
check_types 99 files 0 defects; producer_check 98 types 0 orphans.
step 1: claim via jobs.py claim, non-zero stops race loser, claimed_by/at commit before work, mint rule target_files includes deliverables + note; real run: both job-2 instances minted HELD on job-1 DONE and claim refused until the DONE stamps landed wake2021, so the lifecycle gate works as written.
step 2: pack shape header unit/segment/segment_index = scope, standards token set = minted space-joined standards_ids quoted in the check, carry_in none only at index 1 else <unit>/<prev_segment> first token exact, every claim one cited '- ' line, uncited prose refuses; both real packs carry the identical 41-id standards line T1-T4 V1-V37.
step 3: seal + readback cmp per target file, submit note instance/result lines; both real submit notes pass container_checks exit 0.
deliverable 1: planted-fail: pdf_checks context run verbatim on both job-2 packs (root = sz-jobs mirror) — Ravi pack --unit U6 exit 0, Noema pack --unit unit-06 exit 0; cross plants Ravi pack --unit unit-06 exit 1, Noema pack --unit U6 exit 1, so the checker binds to the minted string only and no canonical spelling is pinned anywhere in the type.
deliverable 2: planted-fail: container_checks note --instance --keys result on both real submit notes exit 0; empty-note and wrong-instance plants from r6 stand, no regression.
standards: transcript T1 locked transcript cited at sha, T2 recall exact wording; visual V5 one style lettering, V7 panels_per_page via segments readiness; standards ids machine-checked against the minted set in both real packs.
deps: PDF-SEGMENT DONE produces segments.json (job 1 proven, both instances DONE wake2021); previous PDF-SEG-CONTEXT produces the carry_in pack; PDF-SEG-DRAFT consumes; downstream joins (unit file, panel_map, scene ids, carry_in <unit>/<prev>) key on the unit string this type leaves unpinned.
verdict: problems
problem: (1) no canonical unit spelling pinned — job 2 minted scope.unit U6 on Ravi's side and unit-06 on Noema's side for the same unit and both packs seal exit 0, the same defect class as PDF-SEGMENT r12 one link down the chain; two spellings silently fork downstream joins instead of refusing at seal, and neither job-2 instance has claimed yet so a v8 pin + pdf_checks context canonical-form gate (unit-NN, planted U6/unit-6/unit-006 refuse) plus re-mint costs no sealed work | planted: pdf_checks.py context PDF-SEG-CONTEXT-U6S1-ravi/context_pack.md --unit U6 exit 0
