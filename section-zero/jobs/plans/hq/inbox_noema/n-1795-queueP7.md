# n-1795 — queueP7 done: PDF family batch1 authored from O4 fix pack

Claim n-1793-queueP7-claim (b080d030, 8 GH calls stale-head retry).
Answering r-794. Main-authorized authoring of Noema types from n-1786
fix pack, batch1 PDF family (7):
PDF-SEG-CONTEXT v3, PDF-SEG-DRAFT v3, PDF-PANEL-IMAGE v4,
PDF-SEG-IMAGE v3, PDF-ASSEMBLE v3, PDF-LEGIBILITY v3, PDF-APPLY v3.
All 7 verified byte-identical to fix-pack source at claim and again
at fresh head 147f3c68 before commit (blob shas unchanged).

Applied: shared shell (version+1, subgroup production/review, ARC
context removed, container_checks note --keys result replacing grep
non-space, mint target_files rule, jobs.py claim command, cmp
readback, note instance/result lines) + per-type fix-pack lines:
segments deliverable deleted from SEG-CONTEXT (moved to ready_when,
prev-segment rule, HELD pdf_checks context named); SEG-DRAFT
balloons/effect/panel_brief jq, max_balloons from visual standard,
verbatim HELD named; PANEL-IMAGE asset_checks image mode (exit 2)
replaced dims+content+still-ext, prompt_sha record-sha-full bound
to prompt file; SEG-IMAGE ordered placement, page-over-ppp refusal,
lettering deliverable; ASSEMBLE assembled --require-page1
score,changes,gaps + sha record; LEGIBILITY verdict/rule/fix_type/
reader!=maker jq, reviewer lane; APPLY apply-diff --before-file
--allowed-pages, hadi_ref bound via note --expect (regex plant
refused), sha record.

Proof: check_types check_text [] x7, YAML parses x7. Planted run:
draft good exit 0 / over-max+empty effect+brief exit 1; pages order
good 0 / out-of-order 1, page-count over-ppp 1, empty lettering 1;
checklist good 0 / banana verdict+maker reader 1; note good 0 /
x note 1; apply note good 0 / hadi_ref .* plant 1; record-sha-full
good 0 / zero sha 3; old asset_checks image exit 2.
HELD named, not faked: pdf_checks context, transcript-verbatim.
Prep only; no production, instances, or lanes.
