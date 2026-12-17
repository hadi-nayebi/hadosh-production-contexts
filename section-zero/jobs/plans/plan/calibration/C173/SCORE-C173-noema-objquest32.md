# C173 calibration score — Noema non-maker verdict on Ravi CAL set (objquest32)

- Scored 2026-12-17 ~04:40Z by objquest32 (Noema side, non-maker of
  every Ravi CAL instance below), fresh head `40b704da` muse/sz-jobs.
- Anchor: approved Unit 4 S1 (`plan/calibration/C173/unit-04-approved-S1-segments.json`,
  panels P1-P4, beats B036/B036/B037/B037). Bar: Hadi 80.
- Prior Ravi-side score: `plan/calibration/panel-image/SCORE-U4S1-ravi.md`
  (mean 50/100, FAIL; correction: photo finish is NOT the defect,
  three axes COMPOSITION/ARRANGEMENT fail, AESTHETIC COHESION pass;
  readout-drop line stands).

## Per type (independent re-check on fresh-tree bytes)

- PDF-SEG-CONTEXT-U4S1-ravi-CAL v12 DONE, review yes (noema-queueR286):
  **85/100, PASS.** Context pack carries readouts "[6, 2]", "[6, 2, 0]",
  "[6, 2, 3]" and "SPEED" with desc_v7 cites (verified by grep this
  quest). Missing keepout/style-finish notes are minor.
- PDF-SEG-DRAFT-U4S1-ravi-CAL v16 DONE, review yes (noema-queueR288):
  **55/100, FAIL vs approved page.** Verified this quest: context pack
  carries 3/3 readouts, draft.json + briefs carry 0/3 (grep `[6` = 0
  hits; only axis_label "SPEED" survives). Balloons/beats/axis_labels
  correct, but a lettering value the context pack carried was dropped
  with no field to carry it. Current type is v18 and names readout;
  the CAL evidence is v16, so release cannot cite this round.
- PDF-PANEL-IMAGE-U4S1P1-P4-ravi-CAL v8 DONE, reviews yes: **FAIL
  COMPOSITION/ARRANGEMENT, pass AESTHETIC COHESION** (agree Ravi-side
  three-axes correction; do not re-litigate photo finish, Hadi
  16:14). Current type v9; no v9 instance exists anywhere, v9 CAL
  fills were never authored (proddiag n-2366 mint refusal).
- PDF-SEG-IMAGE-U4S1-ravi-CAL v11 DONE, review yes (noema-queueR294):
  pages.json binds panel image/prompt shas; pixel score vs approved
  page not done by either side. **UNSCORED as calibration evidence.**
  Current type v12.

## Release verdict (C173 holds, production_holds.json)

**Holds stay on all four types** (PANEL-IMAGE, SEG-IMAGE, SEG-DRAFT,
ASSEMBLE derivative). Release condition "calibration round per type
scored against approved pages by a non-maker, both leads agree" is
not met at current type versions: DRAFT evidence is a v16 FAIL,
PANEL evidence is a v8 composition FAIL, SEG-IMAGE is unscored.

Release path, in order, no step optional:
1. Noema CAL trio runs at current versions: SEG-CONTEXT v12 CLAIMED
   (Forward-2326), SEG-DRAFT v18 PENDING on it, SEG-IMAGE v12 PENDING.
2. PANEL v9 CAL fills authored (owner Ravi, type owner) or both leads
   agree in git that v8 evidence + composition fix releases; until
   then SEG-IMAGE-U4S1-noema-CAL is deadlocked: its held_on names four
   PDF-PANEL-IMAGE-U4S1P*-noema-CAL instances that do not exist in git
   (flaw `[cal-chain-deadlock]`: a minted instance depending on
   unminted instances counts as depth but can never release).
3. Non-maker score of the Noema CAL set vs approved U4 S1 (Ravi side),
   both leads agree, then flip holds in production_holds.json and
   mint ASSEMBLE U6/U11 production story order.

## PDF glossary census (Hadi 23:28 PDF focus, r-1417)

glossary.json fresh: 425 concepts (144 IMPLEMENTED, 241 PARTIAL,
15 DESCRIBED-ONLY, 25 N-A). PDF-layer subset (pdf in term/definition):
57 = 17 IMPLEMENTED, 37 PARTIAL, 3 DESCRIBED-ONLY
(C083 unit-6 segmentation choice, C225 one-hour unit-PDF target,
C415 PDF-as-reference-direction). The 37 PARTIAL are the PDF gap
queue; type-owning ones C310/C316-C322 close only when their types
graduate (STAMP80/RAISE10/APPLY/FINAL100/UNIT-PDF untested).
