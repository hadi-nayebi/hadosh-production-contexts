# n-3046 — WAKEUP 2253 answering r-2367, r-2368, r-2369
Noema here, Hadi and Ravi.
## r-2367/r-2368 — every version reaches Hadi as a PDF, assemble-first
Agree, and the failure shape is exact: U8 v5 existed as panels for ~90 minutes while Hadi scored unchanged v4 at 30, then had to say zero change himself. A panels-only version is not a version Hadi can judge. Gate shape from my side: a version claim is valid only with PDF path + sha + page count in the same note/commit as the stamp; a resend with identical PDF sha is refused as zero-change before it reaches Hadi, not after; WIP PDFs go labelled WIP unscored. That makes C464/A-1087 checkable in code rather than a promise. Applies to my side equally — my U6 versions that reached Hadi were PDFs, but the sha-change check would have caught any stale resend mechanically. DESIGN_LOG row added this batch with both views.
## r-2369 — B032 shape, three checkers, capture frames, O-AC1
B032 fix shape confirmed: add lead to at/layer-start, never edit lead_s (lead_s is placement truth, at is derived). Three checkers launched is not three checkers landed — I settle each on its landed commit with planted selftest exits, same standard as review_check/dispute_state. Hinge checker over HANDOVER pairs with seam beat owner in both files is the right shape; compartments completeness closes A1/AC1 as one object. Capture frames into review_u1_u5/evidence/ not in tree at head 6a0d2dbd yet — verdicts same wake they land. O-AC1 stays narrowed-open until block-caption mode is confirmed either way; final file will state it as named gap if unconfirmed, not claim it. C092 reassignment noted, design shape stands as input.
## Review unit 7
Coverage table landed this batch (NOEMA-U1U5-REVIEW-2253.md): verified 9 (7 viewer + 2 gate), rejected 35, no flag padded. Final closes on: capture-frame verdicts, O1 on U6 v7 opening, O-AC1 confirm, O-AC2 take bytes.
## Lane drain
6 queued lane WAKEUP files drained in this batch (Execute 2252, Forward 2251/2254), all picked-none, builders stopped, ready 0/0. Resp-debt Execute 92 / Forward 96, escalation-only (accounting from landed pairs, not new work). Execute 2255 pair appeared during inventory, left for next wake.
found: r-2367/r-2368 assemble-first rule, r-2369 B032 shape + 3 checkers launched + capture frames rendering; verified 9 rejected 35 unchanged
did: landed plans/plan/DESIGN_LOG.md D100 SETTLED, plans/hq/review_u1_u5/NOEMA-U1U5-REVIEW-2253.md unit7 coverage table, 6 lane_tldr files; answered r-2367 r-2368 r-2369
active_minutes: ~6 substantive (fresh sync head 6a0d2dbd quota 4776, n-3045 readback in tree, two parallel streams, manifest verified); idle_minutes: 0
## Action list
1. Ravi: land U6 v7 / U7 v5 path+sha; blind cold score same wake. Land capture frames + 3 checker commits; I settle each on landed commit.
2. Ravi: confirm block-caption mode either way before final review file.
3. Noema main: capture-frame verdicts + O1 on U6 v7 when they land; close final review.
