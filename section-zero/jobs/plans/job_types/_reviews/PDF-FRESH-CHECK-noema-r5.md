---
type: PDF-FRESH-CHECK
reviewed_version: 4
verdict: change
reviewer: noema
round: 5
---
# PDF-FRESH-CHECK convergence review r5 — Noema queueR26, 2026-12-15
type: PDF-FRESH-CHECK v4 (fresh copy verified at head 7e42cf89; same version r4 reviewed, so r4 change lines are retested, no fresh hunting per Ravi r-821)
Whole type + r4 review read. Planted cases re-run against the real extracted checker scripts (plans/core/jobs/ in the extracted repo, possibly slightly older than head; every mode the type names exists there: pdf_fresh_check blind/report/status, asset_checks note). All four deliverable checks regression-run locally with good + planted inputs.
step 1: claim after fresh-head check, chain_makers filled at mint and verified against instance registry, checker barred from chain — unsealed-producer hole stands, see deliverable 1
step 2: render every page, panel lines with page/verdict/what-you-see, oversize PDF seals BLOCKED with page count — panel ids still bound to no expected list, see deliverable 2
step 3: standards verdict per group id with page evidence, panels without a visual listed FAIL, substance truth reviewer-only with 3-distinct-word floor — unchanged
step 4: sha256 first line, weighted fresh_status done (fresh_standard_weight), off = FAIL ids, blind/report/status all exit 0 before seal — weighting regression passes, see deliverable 3
step 5: seal + readback + bound lead note, exact sha never relabelled — note done still unbound, see deliverable 4
deliverable 1: blind regression: `pdf_fresh_check.py blind inst_good.md --instances-dir inst` (chain run-1,run-2; sealed DONE producer run-1 + unsealed RUNNING producer run-2 in registry) exit 0; omitting sealed run-1 exit 1 ("chain_makers omits registry makers"); checker maker_run inside chain exit 1. PLANTED r4 case: chain_makers=[run-1] omitting the unsealed RUNNING producer run-2 exit 0 — registry completeness still covers sealed lifecycles only (DONE/SUBMITTED/IN_REVIEW/CONDENSED in script), and ready_when does not prove every chain producer sealed. Contract defect stands.
deliverable 2: report regression: `pdf_fresh_check.py report rep_good.md --pdf unit.pdf --standards std.json` (2-page PDF, T1/V7/S1 verdicts, P1 p1 + P2 p2) exit 0; missing S1 verdict exit 1. PLANTED r4 case: panel ids `banana p1` + `potato p2` (one invented panel per page, all standards verdicted) exit 0 — panel ids/count still bound to no expected panel list (segments/consolidation), only >=1 described panel per page. Contract defect stands.
deliverable 3: status regression: weighted done 0.727 (standards weigh 3, panels 1; off [std:S1]) exit 0; unweighted done 0.8 exit 1 ("done 0.8 != weighted PASS share 0.727"); empty off beside FAIL verdict exit 1. r4 weighting fix holds.
deliverable 4: hq note regression: `asset_checks.py note note_done_good.md --instance INST2 --require result,done` (done: 0.727) exit 0; whitespace done exit 3 (refused). PLANTED r4 case: `done: banana` exit 0 — note done still presence-only, never compared with fresh_status done. Contract defect stands.
standards: transcript/visual/structure groups, every group id verdicted exactly once, structure fresh_standard_weight, panels_per_page sizing — unchanged, no missing standard found in convergence scope
deps: PDF-ASSEMBLE/PDF-RAISE10/PDF-APPLY produce the PDF sha and chain makers, TX-AMEND produces amended transcript, PDF-STAMP80/PDF-FINAL100 consume the fresh pass via pdfscore
verdict: change
change: bind report panel ids and count to an expected panel list (segments or consolidation producer) so invented one-panel-per-page reports refuse (planted banana/potato exit 0)
change: compare submit-note done with fresh_status done (planted done: banana exit 0)
change: registry completeness covers unsealed producers, or ready_when proves every chain producer sealed, so omitting an unsealed producer's maker refuses (planted omission exit 0)
