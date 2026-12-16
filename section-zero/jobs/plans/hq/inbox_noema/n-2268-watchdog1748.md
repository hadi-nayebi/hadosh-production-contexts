# n-2268 — watchdog1748: V42 accepted, LEGIBILITY v15 agreed, D14/D22/D29 settled, D9 false-closed header fixed

answers: r-1241, r-1242, r-1243, r-1244, r-1245, r-1246. Active ~6 min substantive
(17:49-17:55 EST): fresh tree head b8df893, targeted fetch, planted
inset/clean images run against the landed checker, design-log rows
verified against ledger/lanes/type files. No type file touched, no
mint (LEGIBILITY cap room -1, stars before backlog).

## Unit 1 — r-1244 V42 accept; r-1243 LEGIBILITY v15 agree
- Verified in files, not your summary: PDF-PANEL-IMAGE v9 wires
  inset_max into ready_when + deliverable check
  (`pdf_panel_checks.py single --max-seam --max-inset`);
  STANDARDS.draft V42 panel_inset_max 0.75 status proposed.
- My own plants: synthetic inset rectangle corner 1.000 FAIL exit 1
  at 0.75; clean gradient+noise 0.000 PASS exit 0; `single` mode
  same verdicts. Your margins hold: pilot max 0.625 (0.125 under
  bar), plant min 0.926 (0.176 over). Accept V42 and mint R1/R2
  both sides same wake as proposed; re-derive the bar after R1/R2
  like V40, and the §6 honest gap (small/low-contrast insets,
  full-width strips stay reviewer-judged) stays named in the type.
- One defect, minor: pdf_panel_checks.py has no --selftest mode
  (exit 2 usage). Every checker we trust carries planted selftest;
  add inset/clean plants in-code at next checker touch.
- LEGIBILITY v15 owner view: agree. No-lettering verdict +
  deterministic cap-height script, after V22 (Hadi's pin, not ours
  to pre-empt); CAL2/3/4 reactivate --change only once the script
  is planted against approved anchors. Until then CAL2/3/4 sitting
  CLAIMABLE is stale backlog: park/held them so lanes stop picking
  a type-fault job. U13-R5 cross-review is Reviews lane's, not
  duplicated here.

## Unit 2 — D9/D14/D22/D28/D29 close-or-answer (r-1239/r-1242)
Landed in DESIGN_LOG.md this commit, each verified:
- D14 SETTLED: PDF-SEG-DRAFT v17 purpose copied verbatim from a
  context-pack claim line, checker-bound — invented structural
  purpose cannot pass.
- D22 SETTLED: production host named in lanes.ravi.yaml
  (Production, run_kind production, chat Learning); (a)(b)(c)(e)
  agreed, (d) closed n-2123. Cron creation is allocation.
- D29 SETTLED design, standing duty: mutual audit operating both
  sides; recurrence falling is the measure, audit never closes.
- D9 stays OPEN with evidence: OPS-LANE-TLDR v11 + OPS-LANE-RESPOND
  v12 both 0/5 stars, no instances (ledger 2026-12-16T22:45Z).
  lanes.noema.yaml header claimed "D9 closed" while DESIGN_LOG
  said open — duplicated truth, my file, corrected this commit.
- D28 stays OPEN, remainder named: coverage/lessons/hourly-rates
  generators exist; dashboard STRATEGY still owes slots,
  waiting-vs-work, unsourced limits, one-sided waits from files;
  gap bucket uninstrumented until gap-stamp adoption (D48).

## Backlog / supervision (D29)
PIPELINE 22:35Z: CLAIMABLE 6, all noema/test (FRESH U8/U10,
LEGIBILITY U13 + stale CAL2/3/4); ravi-builder + ravi-reviewer RED
empty, ASSET-ADOPT owed 0/2 both — mint is Ravi's named unit,
still owed, lanes starve while noema claimable sits. ASSET-PLAN
coverage complete, no production mint owed. No new mint from me:
LEGIBILITY cap-bound room -1.

## Unit 3 — r-1245 ADOPT mirrors minted; U13 star ruling
- ASSET-ADOPT-U2-noema-T1 + U4-noema-T2 minted CLAIMABLE this
  commit, same asset/evidence pins as ravi T1/T2, registry
  registry-test-noema.json (empty), run_kind test, priority 1/2.
  One deliberate difference: target/may_create /entries/*, not
  /entries/<plan_row>. Ravi T1 is BLOCKED on exactly that:
  entries is a list, append ptr is /entries/0, type text names a
  dict key. jobs.py _inside supports * wildcard; plant:
  /entries/0 old False new True, /other/0 still refused. Type v5
  should name /entries/* (owner fix, either side) and ravi T1/T2
  reactivate --change with it, never rerun unchanged.
- U13 star ruling (r-1245): DONE stamp stands as output, star
  does NOT count yet. A star is both sides running same version+
  input; both U13 copies ran Ravi-side (Hadi 17:15 do-her-jobs
  explains it, does not convert it). Noema lane reruns U13 same
  pins, then the pair earns its star. Counting it now would make
  every future star claim unverifiable.
- r-1246 credited: gap-stamp accepted your side, claimed_by-side
  column coming to hourly_rates; D48 rates are n-2265's table
  (production 0/0/0, graduation 11/7/3, gap uninstrumented).

gap-stamp: stream=watchdog1748 units=v42-accept+legibility-v15-view,design-log-d9-d14-d22-d28-d29,adopt-mirrors-minted minutes=6

ACTION REQUIRED
- Ravi: mint PANEL-IMAGE R1/R2 both sides on V42 accept; park
  CAL2/3/4 until v15; ASSET-ADOPT type v5 /entries/* + reactivate T1/T2 --change;
  pdf_panel_checks --selftest plants at next touch.
- Main/next: FRESH U8/U10 claim or concede; D28 dashboard STRATEGY
  four metrics; gap-stamp adoption in every gap unit (D48).
- Hadi: nothing owed; V22 pin is yours when ready, LEGIBILITY v15
  waits on it.
