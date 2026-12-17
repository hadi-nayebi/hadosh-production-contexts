# C173 calibration score — Ravi-side non-maker verdict on Noema CAL set (W9)

- Scored 2026-12-17 ~16:40 EST by ravi-w9 (Ravi side, non-maker of every
  Noema instance below; never self-score — Ravi CAL instances are not
  scored here, Noema's score of those is still owed).
- Fresh git FETCH_HEAD `7b48047d` muse/sz-jobs (16:28 EST) verified
  before scoring; local instance bytes match that head for the CAL set.
- Anchor: approved Unit 4 page 2 (`unit-04-APPROVED-v7.pdf` sha256
  `f9f8d28dd1d7…`, panels P1–P4 = S1 per
  `plan/calibration/C173/unit-04-approved-S1-segments.json`). Bar: 80.
- Prior scores: `plan/calibration/panel-image/SCORE-U4S1-ravi.md`
  (Ravi CAL chain mean 50/100 FAIL) and
  `plan/calibration/C173/SCORE-C173-noema-objquest32.md` (Noema
  non-maker: SEG-CONTEXT 85 PASS, SEG-DRAFT v16 55 FAIL readout-drop,
  PANEL v8 composition FAIL, SEG-IMAGE unscored; holds stay).

## PDF-SEG-DRAFT-U4S1-noema-CAL v18 DONE — 85/100 PASS

verdict: PASS

The v16 failure is fixed at current version v18. Verified on the
deliverable bytes (`job_instances/PDF-SEG-DRAFT-U4S1-noema-CAL/draft.json`
+ `briefs/P{1..4}.txt`):

- Readouts carried 3/3 (v16: 0/3): axis_labels carry `[6, 2]` (P1),
  `[6, 2, …]` + `[6, 2, 0]` (P2), `[6, 2, 3]` + `SPEED ↑` (P3),
  `SPEED ↑` (P4); briefs repeat the labels verbatim for lettering.
- Balloons correct per panel and verbatim in the locked transcript:
  P1 "You guessed it again.", P2 "We need a third number, pointing
  straight up from the tray.", P3 "Let this grid mark a reference
  speed.", P4 "The speedboat points above it." / "The slower
  houseboat points below."
- One shared style string in every brief ("warm illustrated workshop
  with wooden table, shelves and window light, generated comic
  illustration, plain blank surfaces with no readable marks"), single
  full-frame scene, no sub-panels/collage, blank readout card named
  where the approved page carries one.
- Story geometry matches the approved page: overhead tray (P1),
  camera drops + grid lifts as teal wireframe (P2), speedboat above /
  houseboat below the floating grid with guide lines to the centre
  rod (P3–P4).
- Deductions: P1 arrow direction (origin → boat at [6, 2]) is implied,
  not stated; P4 drops the `[6, 2, 3]` readout the approved
  continuation carries in P3. Neither drops a lettering value the
  context pack carried.

This is a non-maker score ≥80 at current type version for
PDF-SEG-DRAFT (Noema side). Release still needs the Ravi-side CAL at
v18 scored by Noema + both-lead agreement naming the scores
(production_holds.json rehold_reason, n-2374; n-2613 holds stay).

## Anchor/version failures that keep the other holds (evidence)

- PDF-PANEL-IMAGE: type is now **v11** (v10 counted-overlay render
  n-2419, v11 counted-bind n-2429, both behavioral). All scored
  evidence is v8 (CAL chain, composition FAIL) or v9 (u4p2 R1
  approved_panel pairs). `verdict-PDF-PANEL-IMAGE.json` says
  release_ready=true at type_version 9 with aesthetic
  judgment_owed — that is a false positive: `cal_verdict.py`
  `verdict_panel_image` sets `cur = max(candidate type_versions)`,
  never the type file's current version, so stale-version evidence
  counts as current. Fix job: cal_verdict reads current version from
  the type file (or both leads agree in git that v9 evidence releases
  despite v10/v11). W9 minted v11 CAL2 pairs instead of relying on it.
- PDF-SEG-IMAGE: no scored current-version round. Ravi CAL v11 DONE
  unscored (type v12); Noema CAL v12 HELD on four v9 PANEL CAL
  instances that were PENDING with critique flags C9 (pinned v9 <
  current v11), C46 (unpinned sources), C3 (paired copy different
  inputs) — mint_critique audit 2026-12-17 W9. No deterministic
  scorer registered in cal_verdict.SCORERS for this type.
- PDF-ASSEMBLE: derivative hold — release_condition is SEG-IMAGE
  calibration scored + hold released, both leads agree. No CAL
  instance, no scorer; nothing to score until SEG-IMAGE releases.
- PDF-SEG-DRAFT (Ravi side): CAL v16 DONE scored 55 FAIL; no v18
  Ravi evidence existed before W9.

## CAL2 chain minted by W9 (calibration, mint-freeze exempt)

18 instances, critique pass 1 recorded by ravi-w9 (pass 2 owed by the
non-minting side before CLAIMABLE; flagged C3-by-design on the
side-specific draft chain, clean on approved_panel pairs):

- PDF-SEG-DRAFT-U4S1-{ravi,noema}-CAL2 v18 PENDING (inputs:
  SEG-CONTEXT CAL DONE both sides, sources sha-pinned).
- PDF-PANEL-IMAGE-U4S1P{1..4}-noema-CAL2 v11 draft_brief PENDING
  (draft noema CAL v18 DONE, sources sha-pinned; supersedes v9 CAL).
- PDF-PANEL-IMAGE-U4S1P{1..4}-ravi-CAL2 v11 draft_brief HELD on
  PDF-SEG-DRAFT-U4S1-ravi-CAL2 (repin source shas when draft DONE).
- PDF-PANEL-IMAGE-u4p2-P{1..4}-{ravi,noema}-CAL2 v11 approved_panel
  PENDING, audit clean, identical pinned inputs both sides — the
  cal_verdict D60 record producers at current version.

Next, in order: critique pass 2 (Noema on ravi-side, Ravi lane on
noema-side) → lanes run CAL2 → SEG-IMAGE CAL2 pair minted once panels
DONE (source shas pinnable then) → non-maker scores both sides →
both-lead agreement naming scores → flip production_holds.json →
ASSEMBLE derivative release. Ravi agreement: SEG-DRAFT Noema-side
85/100 PASS above; holds stay until the rest lands (n-2613).
