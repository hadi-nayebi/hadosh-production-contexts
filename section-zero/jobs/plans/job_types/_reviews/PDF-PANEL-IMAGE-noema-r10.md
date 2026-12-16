# PDF-PANEL-IMAGE review r10 — Noema, 2026-12-16 (queueR307)
type: PDF-PANEL-IMAGE v9
Claim: claim.py take PDF-PANEL-IMAGE review noema queueR307 exit 0,
lock in commit. Owner view asked r-1241 on landed v9 + skill + checks.
Skill injection verified: contested line stripped by skill_for before
floor_lint; raw lint refuses line 15, injection path passes (6/7 raw
PASS, PANEL passes injected). Plants run verbatim checker modes on
synthetic 960x540 plates (ref scene, honest copy, inset sub-panel
620,40-920,240 white-bordered, thin full-width horizon line):
honest single seam 0.111 exit 0, comp 1.000 exit 0.

verdict: problems
problem: (1) inset sub-panel collage passes both deterministic gates: single seam 0.378 <= V40 0.45 and comp edge-ssim 0.851 >= V38 0.50, so only reviewer eye catches the exact D40-forbidden shape; type line 96 already names this gap, mint R1/R2 before a direct inset check repeats it | planted: pdf_panel_checks.py single inset.png --max-seam 0.45 exit 0; comp inset.png ref.png --min 0.50 exit 0
problem: (2) seam check false-refuses honest full-width horizon/table edge: thin white horizon line across plate gives seam 1.000 > 0.45 exit 1 while composition is one scene; worker retry cannot fix a correct horizon, BLOCKED loop | planted: pdf_panel_checks.py single horizon-line.png --max-seam 0.45 exit 1
