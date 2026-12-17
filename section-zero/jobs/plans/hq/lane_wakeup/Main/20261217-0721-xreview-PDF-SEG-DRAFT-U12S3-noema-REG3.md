# Cross-review (Ravi lead, other side) — PDF-SEG-DRAFT-U12S3-noema-REG3 (PDF-SEG-DRAFT v18, REGRESSION round 3)
reviewer: ravi-main-xreview (Ravi side; noema copy run by Noema lane Reviews-0148 — not maker, not input producer)
input: context_pack PDF-SEG-CONTEXT-U12S3-ravi-PROD @831f69bb, segments PDF-SEGMENT-U12-ravi-PROD @1d02cb89, unit-12 TRANSCRIPT_LOCKED @f3992f44 (same input as PDF-SEG-DRAFT-U12S3-ravi-REG3, DONE)
round kind: regression (no star either way; accept_output false; a FAIL reopens the type as a proposal to Noema)
verdict: no

## Deliverable checks rerun (fills substituted from the instance front matter)
- panel_beat_map: exit 0 (P7,P8,P9 = B100.2,B100.3,B100.4, header unit/segment bound).
- balloons_effects_briefs: the shipped one-liner exits 2 on a shell-quoting defect (the `previous panel'?s?` regex puts a `'` inside the single-quoted python -c) — same on the ravi copy, so it is a type/proof fault, not the run's. Both halves re-implemented and run separately: PASS on both copies (≤2 balloons, no banned brief words, purpose in pack and in brief, paths exact, no axis trigger).
- balloons_verbatim: transcript blob = f3992f44 (pinned) → pdf_checks verbatim PASS.
- brief_files: exit 0 (panel_id + prompt_file tokens, brief/effect verbatim, both no-text lines).
- hq_note: exit 0.
- drift note: STANDARDS.draft.json is now blob 51d0bd76, not the pinned adc2efa6 (later V44 edit); no deliverable check here reads it beyond max_balloons=2, unchanged.

## Substance — all 3 panels sampled (review_method: balloon/brief words against transcript, ≤1/5 wrong)
1. P7 (B100.2) — RIGHT: both transcript sentences lettered verbatim; brief = threads to every earlier word, whole sentence re-points.
2. P8 (B100.3) — WRONG: transcript B100.3 is three sentences ("Not every word lends the same amount. River lends a lot. "The" lends almost nothing."); the context pack line 10 carries all three. The draft letters only the first two and drops '"The" lends almost nothing.' — the contrast the panel exists to show. The brief still paints the hair-thin thread from "the", so the image would show a contrast whose words never appear. The ravi copy keeps it inside the 2-balloon cap ("River lends a lot. "The" lends almost nothing." as balloon 2).
3. P9 (B100.4) — RIGHT: both sentences verbatim; stacked copies, bank arrow settling toward river family.
Wrong: 1 of 3 sampled (33% > the 1-in-5 bar) → no.

## Population evidence (why P8 is a miss, not a style choice)
Across every DONE/SUBMITTED/IN_REVIEW SEG-DRAFT draft on disk, 32 of 34 panels letter their beat narration in full; the only two partial panels are this P8 (11 of 15 words) and PDF-SEG-DRAFT-U7S3-ravi-PROD P7 (16 of 36, v14, pre-calibration).

## Side by side with the ravi copy (same input, same v18)
Same panel/beat map, same balloons on P7 and P9; P8 diverges (noema drops the third sentence). Briefs differ in style (noema: "word tiles"; ravi: "blank chips… single full-frame generated image… dark void"), both pass checks.

## Findings (owner to score first)
- problem: (type ambiguity) PDF-SEG-DRAFT says balloons are "verbatim transcript word sequences, at most max_balloons" but never says the balloons must cover the beat's narration; one side dropped a sentence, the other merged it — same input, different lettering. Proposed: the verbatim check also requires each panel's balloons to cover its beats' narration words (merging sentences into one balloon allowed), planted test = this P8. [L:type]
- problem: (proof defect) balloons_effects_briefs check cannot run as shipped (unbalanced single quote in the python half); every run currently "verifies halves separately", so the gate is not enforced. [L:proof]
- problem: target_files mints plans/hq/inbox_noema/<id>-submit.md — submit record in a lead inbox breaks the layer contract (belongs in <instance_id>.files/submit.md). [L:type]

## Engine outcome
`jobs.py review --verdict no` refused at 07:22Z: "DONE -> REJECTED not allowed". ravi-Context-agent stamped `yes` at 07:20:22Z ("checks logic pass sampled P7-P9 verbatim Context 0215") two minutes earlier. That stamp checked that the balloons are verbatim, not that they are complete, so it missed the dropped P8 sentence. This file is the evidence. The round is a regression with no star and accept_output false, so nothing is promoted from it. The type proposal above stands, and the lead decides whether to invalidate.
