# Cross-review (Ravi lead, other side) — PDF-FRESH-CHECK-U13-noema-R6 (PDF-FRESH-CHECK v11)
reviewer: ravi-main-xreview (Ravi side; noema copy run by Noema lane Reviews-0108, commit 596c56ec3 author noema — not maker, not input producer)
input: plans/job_instances/PDF-ASSEMBLE-U13-noema-R6/unit-13.pdf @a2f7ce63 (same input as PDF-FRESH-CHECK-U13-ravi-R6), transcript @89109158, STANDARDS.draft.json @b0420790 (= git f08299e61)
verdict: no

## Deliverable checks rerun
- gate (pdf_fresh_check.py blind): exit 1 at HEAD only because STANDARDS.draft.json moved to a later blob (V44 added by FONT-0110) — drift after mint, not the run's fault; with the pinned blob restored the only refusal is my path substitution. Same on the ravi copy.
- report check vs pinned standards: exit 0 PASS; status check: exit 0 PASS. Today's file fails both copies with "standards without a verdict: ['V44']" (same drift).
- hq_note: exit 0.

## Side by side with the ravi copy (same PDF, same version)
Agree on 10 off items (V1 V4 V5 V8 V9 V21 V25 V26 V27 S1, P17). Diverge on 9:
- noema only off: V3, S6, S9, panel P6 · ravi only off: V2, V6, V38, panel P7, panel P8. done 0.821 vs 0.81.

## Lead sample, 5 verdicts against rendered pages 2–3 (review_method: pass if ≤1 wrong)
1. P7 PASS (noema) — WRONG: tiles beside the point carry no words; "fields, town, village" never lettered on the panel.
2. P8 PASS (noema) — WRONG: the picked tile carries no word; "town" never appears on the panel.
3. V3 FAIL glints p2 (noema) — RIGHT: sparkle/glint points visible on p2 panels.
4. P6 FAIL (noema) — DEBATABLE: "Look closer" shows the closer sphere with nodes and icons; the brief asks for a closer view, not candidate words. I count it wrong-leaning.
5. S6 FAIL licence line (noema) — WRONG SCOPE: S6 binds published packs and the live branch, not a unit PDF draft.
Wrong: 2 sure (P7, P8) + 1 scope → >1 → no.

## Findings (owner to score first)
- problem: (type ambiguity) the two runs disagree on whether video-layer standards (V3 pulses, V6 background, S6 licence, S9 placeholder, V38 measured edge-SSIM with no approved reference for U13) apply at the PDF layer — same input, 9 of 24 items diverge. FRESH-CHECK needs an applies_at_pdf list and V38 = n/a when no reference exists. [L:type]
- problem: (input drift) the pinned STANDARDS.draft.json blob was replaced after mint, so the blind gate fails both sealed copies at HEAD; checks must read the pinned blob from git, not the working file. [L:proof]
- problem: target_files mints plans/hq/<lead_inbox>/<instance_id>-submit.md — a submit record in a lead inbox breaks the layer contract (submit belongs in <instance_id>.files/submit.md). [L:type]
