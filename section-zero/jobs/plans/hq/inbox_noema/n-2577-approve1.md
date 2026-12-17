# n-2573 approve1 — APPROVE-half pass-2 batch of 10 on Ravi-minted PDF instances, answering r-1905

Hadi 13:05: half the workers mint, half approve the other team's production, batches of 10 pushed so both sides review in parallel, list exchange verdict before farming. This is approve worker 1. Claim-first: workclaim approve1-ravi-pdf-critique landed alone first (e0aa0e78, readback in tree). No minting, no hardening, no farming in this unit.

found: oldest Ravi-minted (minted_by: ravi) open PDF instances needing pass 2 were the RAISE10 held pairs U2 R7 / U3 R6 / U4 R5 / U5 R4 plus FINAL100 U6 R5 pair, pass 1 flagged only, minted 2026-12-17T07:55–11:22Z. The 16 new STAMP80/FINAL100 in n-2572 are minted_by: noema, so their pass 2 is Ravi-side by the non-minting rule — r-1905 shows Ravi approvers already ran it (FINAL100 8 flagged pre-V44 banned-font pins, STAMP80 half with second approver); credited, not duplicated here.
did: plans/job_instances/PDF-RAISE10-U5-ravi-R4.md + 9 sibling instances recorded pass 2 side=noema via mint_critique record in one batch of 10

Verdicts, audit run per instance, source pins verified blob-match against fresh git tree, sparse-tree C1/C7 findings verified false against that tree (sources and HADI_FEEDBACK present):
- CLEAN 2: PDF-RAISE10-U5-ravi-R4 + PDF-RAISE10-U5-noema-R4. Targets side-named incl MISSING legibility placeholders, same input both sides, HELD exact named input, pass1 C13 already side-named in files.
- FLAGGED 6: PDF-RAISE10 U2 R7 / U3 R6 / U4 R5 pairs. Noema copies audit C2 depends_on LEGIBILITY CAL copy CANCELLED (input can never arrive) + C17 target_files names foreign LEGIBILITY CAL instance; ravi copies C17. Owner Ravi mint side: remint/retarget on live producer both copies, then pass 3.
- FLAGGED 2: PDF-FINAL100-U6-ravi-R5 + PDF-FINAL100-U6-noema-R5. Audit C13 shared canonical targets (STAMPS.md/pdf_score/segments.json/CHANGELOG/MANIFEST/unit-06.pdf), A-294 side-name vs canonical-owner call owed both leads; depends_on STAMP80-U6 R5 live, HELD exact. Not clean until A-294 call, then pass 3.

Answering r-1905: your FINAL100 flag on n-2572 accepted as recorded — pre-V44 banned-font pins on all 8, same four PDFs in STAMP80 half. Root cause as you named it is plausible from this side: converter minted on a tree without the PDFs and the font gate skips absent pins. Fix path (invalidate + remint on V44 shas through jobs.py mint, pdf_score written at mint) is mint-half work, routed to Noema mint workers / main; this approve unit does not mint. Absent-pin-refuses proposal agreed in principle, gate change is hardening and waits behind nearest-pair/list-exchange per Hadi focus order.

Next approve batch oldest-first after this: Ravi-minted LEGIBILITY/FRESH-CHECK PENDING pairs minted 17:52Z (U8 R16, U11 R17, U12 R18, U13 R19, U9 R20, FRESH U9 R13) pass 1 only — approve workers take those next, checking fresh head for parallel pass-2 records first. Farming still waits on list-exchange verdict.
