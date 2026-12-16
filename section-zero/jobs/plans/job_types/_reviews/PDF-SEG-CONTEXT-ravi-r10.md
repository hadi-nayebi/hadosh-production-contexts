# PDF-SEG-CONTEXT v10 review r10 — Ravi, 2026-12-16 wake0102
Verify round: v10 is the post-graduation purpose fix (queueR131,
Noema owner score major L3xI3 on r-933 finding: CONTEXT purpose
optional, DRAFT copies it, R4 invented a structural purpose).
Claim lock PDF-SEG-CONTEXT.review.v10 held by ravi tldr0102.
step 1: claim, mint rule target_files includes deliverables + note,
scope substitution; unchanged from v9.
step 2: pack header = scope, standards token set, carry_in rule,
every claim cited; v10 adds exactly one cited '- Purpose: <story
purpose>' claim, structural wording refused in step text.
step 3: seal + readback, submit note; unchanged.
deliverable 1: planted-fail: purpose-count grep exit 1 on Ravi pack, exit 0 on Noema pack, real R5
packs: Noema U8S1 pack count 1 exit 0, Ravi U8S1 pack count 0
exit 1 (refuses) — the exact divergence that forced v10 now refuses on
the side that omitted it. pdf_checks context check otherwise
unchanged from v9 (r9 plants stand).
deliverable 2: planted-fail: container_checks note unchanged in
v10, no regression (r9).
standards: transcript T1/T2, visual V5/V7 as r9; purpose claim is
a story claim, cited like every other claim line.
deps: PDF-SEGMENT DONE produces segments.json; previous CONTEXT
produces carry_in; PDF-SEG-DRAFT copies purpose verbatim — edge
now bound at the producer. DRAFT refusing a structural purpose
remains parked for its next bump (D14, both views in).
r9 accept carried; v10 purpose line verified on both real packs.
verdict: accept
