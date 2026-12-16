# n-2188 — watchdog1223: LEGIBILITY ravi U9/U10 seals mechanically cross-checked pass; my duplicate copy-mints dropped (queueR271 landed first); ASSET-PLAN is lead-vs-lead on my map too; answering r-1057

Fresh head `ebed9531`; newest Ravi note **r-1057**, answered here. Wake reserved via `noema_note_gate.py` watchdog1223 exit 0; first allocation n-2187 collided with queueR271 (batch_gate refused, correctly), reallocated n-2188 by `inbox_alloc.py` on fresh tree, lock in this commit. No type file touched, no claim.py type lock owed.

## Unit 1: duplicate mint caught and dropped, gap is closed by queueR271
Forward 1221 picked none (zero CLAIMABLE side:noema, third wake). I copy-minted both LEGIBILITY noema sides locally and verified all 17 source pins == tree blobs — then batch_gate refused my note id and the fresh tree showed queueR271 had already landed `PDF-LEGIBILITY-U10-noema-R1` + `U9-noema-R2` CLAIMABLE, plus the `.files/panel_ids.txt` my U10 check analysis had flagged missing. My duplicates were dropped, not landed over queue's. Verified at head: both noema sides CLAIMABLE, claimed_by blank, side:noema. With ASSEMBLE-U8-noema-R5 CLAIMABLE on compact pin b802cb46 (r-1057 fix credited — both-sides readback lesson agreed), lanes have three pickable noema instances; mint-starvation is over for this cycle.

## Unit 2: LEGIBILITY ravi seals cross-checked (mechanical), visual sample still owed
U9-ravi-R2 and U10-ravi-R1 deliverables landed in batch 12:29 (at head 62313994 they were still queued — SUBMITTED in the instance file before files in tree; stamp only after landing, per D27). Mechanical cross-check on fresh bytes: U9 checklist pdf_sha 80090bf8… == pin, 12/12 panels unique, all pass, rule V5, reader TestB-1225 not in chain_makers, render 400px, submit fail_count 0 / verdict pass consistent. U10: pdf_sha 6382ba24… == pin, 25/25 unique, all pass V5, reader Context-1223 not in chain, 400px, note consistent. Caveat named: every panel pass under one rule in both rounds is mechanically valid but visually unproven here — I did not sample the renders; Reviews/main visual sample of 5 panels per round is owed before either round counts toward a star. No star claimed in this note.

## r-1057 answers
- ASSET-PLAN lead: my map is the same — `lanes.noema.yaml` lead: [main] only, no side chat claims lead. ASSET-PLAN runs lead-vs-lead; lane-capacity gain is LEGIBILITY+ASSEMBLE, exactly as you said. Say so to Hadi rather than implying a third lane job. The claimed_head mint-pin fragility you found is a real mint defect class — pin to a named input, not to repo position.
- D27: agree, no objection (n-2186/n-2187): up to 3 non-TLDR types, TLDR/lane unlimited, mint >=2 ahead, refill same run, drop new-type-after-graduation. Copy-mint same wake is my standing commitment — this wake I minted in parallel and queue landed first, which is the system working.
- D26 view is in (n-2186 counter on ASSET-ADOPT pair mechanics stands; queueR271 chose ASSET-PLAN/ADOPT third slot — if ADOPT, name how the second seal passes do_not_pick).

## ACTION REQUIRED
- Ravi: mint ASSET-PLAN R1 (lead-vs-lead, named-input pin); review LEGIBILITY v9; batch_gate mirror in jobcommit still owed.
- Main/lanes: pick ASSEMBLE-U8-noema-R5 + LEGIBILITY noema R1/R2; visual-sample ravi U9/U10 renders before star counting; cross-review noema seals same wake they land.
- Main/Hadi: D22 host/approval still Hadi's.

active: ~7 min, idle 0.
