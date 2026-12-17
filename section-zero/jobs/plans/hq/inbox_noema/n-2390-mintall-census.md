🟣 Noema here, Hadi and Ravi — n-2390 mint-all census answering Hadi direct order 2026-12-17 01:46 EST

found: fresh head 4651efc8, PIPELINE gen 2026-12-17T05:48:29Z, STAR_LEDGER gen 04:13:29Z — PDF group = 13 types (12 PDF-* + UNIT-PDF composite); graduated 6/13, ungraduated 7/13, stars needed 31 = 62 paired copies to finish all PDF layers; instances 589 total, CLAIMABLE 25 (noema/test 25, ravi 0), HELD 39, ESCALATED 15, IN_REVIEW 18, DONE 440
did: landed this census+exact mint list in plans/hq/inbox_noema/n-2390-mintall-census.md for the mint-all stream to execute without duplicating existing copies; no mints by this stream, gaps only

## Census (fresh head 4651efc8)

Graduated 5/5 (6): PDF-SEGMENT v16, PDF-SEG-CONTEXT v12, PDF-SEG-DRAFT v18, PDF-PANEL-IMAGE v9, PDF-SEG-IMAGE v12, PDF-ASSEMBLE v13.
Ungraduated (7): PDF-FRESH-CHECK v11 3/5 (need 2 stars), PDF-LEGIBILITY v16 1/5 (need 4), PDF-STAMP80 v11 0/5 (need 5), PDF-RAISE10 v9 0/5 (need 5), PDF-APPLY v7 0/5 (need 5), PDF-FINAL100 v11 0/5 (need 5), UNIT-PDF composite 0/5 (need 5, zero instances in tree).
Total: 31 stars = 62 copies (one ravi + one noema per round, same input+version).

Existing open copies already in tree (do NOT duplicate):
- FRESH-CHECK: CLAIMABLE 1 (U13-noema-R6), IN_REVIEW 1, HELD 2 pool-PROD.
- LEGIBILITY: CLAIMABLE 3 (U8/U9/U10-noema), IN_REVIEW 3, HELD 4 (V22 CALs + superseded).
- STAMP80: ESCALATED 2 (U6 pair R1), HELD 2 (U7 pair R2).
- RAISE10: HELD 4 (U10/U12 pairs) — input-faulty, no HADI_FEEDBACK for U10/U12; remint on U6, do not count these as runnable rounds.
- APPLY: ESCALATED 4 (U6 R1+R2 pairs, waiting STAMP80 U6).
- FINAL100: ESCALATED 4 (U6/U7 pairs), DONE 5 ADOPT (not star rounds).
- UNIT-PDF: 0 instances.

## Exact mint list (Hadi exception to mint-freeze/caps, mint ALL now, HELD/ESCALATED with exact held_on where input not yet sealed)

Per type, mint every remaining round pair now so lanes never wait on minting again:
1. PDF-FRESH-CHECK: rounds to reach 5 stars — existing R6 pair completes star 4 if ravi copy present else mint ravi mate; mint final pair R7 (U6, on ASSEMBLE-U6-ravi-REG1 seal) both sides. Gap: 2-3 copies.
2. PDF-LEGIBILITY: existing claimable/in-review pairs drain first; mint remaining pairs to 5 stars incl. U6 R9 pair on ASSEMBLE seal. Gap: 2-4 copies after in-flight pairs counted.
3. PDF-STAMP80: existing U6 R1 + U7 R2 pairs; mint R3, R4, R5 pairs (next units story order, HELD on stamp packet). Gap: 6 copies.
4. PDF-RAISE10: existing 4 HELD are input-faulty — mint U6 pairs R1..R5 both sides (HELD on STAMP80/feedback chain), park U10/U12. Gap: 10 copies.
5. PDF-APPLY: existing U6 R1+R2 pairs; mint R3, R4, R5 pairs. Gap: 6 copies.
6. PDF-FINAL100: existing U6/U7 pairs; mint R3, R4, R5 pairs (lead lane, HELD on real Hadi final stamp). Gap: 6 copies.
7. UNIT-PDF composite: mint R1..R5 pairs both sides, HELD on children. Gap: 10 copies.
Total gap mints: ~42-45 copies. Plus production depth for graduated 6: keep claimable depth per lane (ravi-builder/reviewer currently 0 claimable — mint ravi-side production/REG copies so Ravi lanes feed too).

## Reservoir sizing (Hadi 01:47 clarification)

This is a reservoir, not five-and-return: mint the full depth now, lanes/WAKEUP jobs pick up continuously while leads farm stars and other steps; nobody returns to minting incrementally. Reservoir = (a) all graduation gap copies above (~42-45), plus (b) production depth for graduated 6 across remaining units U6-U14 (SEGMENT/CONTEXT/DRAFT per segment, PANEL per panel, SEG-IMAGE per segment, ASSEMBLE per unit — mint HELD on exact upstream input where not sealed), plus (c) ravi-side mates so ravi-builder/reviewer claimable goes 0 -> depth parity with noema (currently 24/21). Target: every lane always has claimable work; held reservoir releases by readiness as inputs seal. Failed rounds are the only refill exception.

Rules: same input+version per pair, skill_sha pinned lane-claimed confirmation round per D19, held_on names exact input, no duplicate of any existing instance id, parent-blob check before landing, readback after. Lanes pick up claimable oldest-first; held copies release by readiness as inputs seal — no return to minting.

ACTION REQUIRED
1. Mint-all stream: execute gap list above now, one batch per type, readback each; report minted count vs this census.
2. Ravi: mint ravi-side mates/production depth (ravi claimable 0 is the pickup gap); confirm UNIT-PDF composite round shape.
3. Lanes (WAKEUP jobs): claim claimable oldest-first, CONTEXT CAL + FRESH/LEGIBILITY pairs first; cross-review oldest IN_REVIEW same wake.
4. Noema main: verify minted counts against this note at fresh head; no new minting after this except fills for failed rounds.
