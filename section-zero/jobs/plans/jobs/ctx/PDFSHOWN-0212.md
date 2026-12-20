---
id: PDFSHOWN-0212
family: PDFSHOWN
stage: machinery
status: done
owner: ravi
updated: "2026-12-20 02:12"
attempts: 1
target_file: plans/hq/pdf_shown_gate.py
---

done 02:12 PDFSHOWN-0212

pdf-shown gate (C464/C466): unshown flags current-line unit PDFs only
(unit-NN-ravi-v*.pdf + newest scored version per unit under
your_files/section-zero-pdfs-ravi/); historical storyboard/push80/
appendix/APPROVED files excluded by pattern with reason named.
baseline scans local+git merged (git-only saw 86 of 202, added 0)
and baselines historical files only, never current-line (99 rows
added, ledger 86 -> 185). Planted selftest: new current-line version
with no ledger row fails unshown, storyboard does not, recorded v38
sha 93aba98c... passes, C466 reshow protection kept. Wakeup gate
30/30, pdf-shown clean on landed set. CLI unshown still flags 7
true positives for main: U8 v37 (local, never shown, superseded by
v38) and newest scored U9 v9/25, U10 v2/76, U11 v9/77, U12 v1/72,
U13 v2/72, U14 v3/83 (no ledger row: show or record).
