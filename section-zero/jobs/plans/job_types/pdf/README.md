# PDF job instructions — 13 types (draft for review)

Input for the category is the unit transcript; output is the unit PDF and its visual layer, built by these atomic jobs, then PDF-13 extracts context for audio/asset/JSON jobs.

- [PDF-01 Transcript lock check](PDF-01-transcript-lock-check.md) — leaf, 5-10m, lanes forward, learning
- [PDF-02 Beat segmentation](PDF-02-beat-segmentation.md) — leaf, 5-10m own (one instance per segment), lanes forward
- [PDF-03 Reference harvest](PDF-03-reference-harvest.md) — leaf, 5-10m, lanes forward, execute
- [PDF-04 Skeleton layout](PDF-04-skeleton-layout.md) — composite, 5-10m own (children excluded), lanes forward, execute
- [PDF-05 Panel artwork](PDF-05-panel-artwork.md) — leaf, 5-10m, lanes execute
- [PDF-06 Transcript typography](PDF-06-transcript-typography.md) — leaf, 5-10m, lanes execute
- [PDF-07 Visual-effect annotation](PDF-07-visual-effect-annotation.md) — leaf, 5-10m, lanes execute, forward
- [PDF-08 Continuity check](PDF-08-continuity-check.md) — leaf, 5-10m, lanes reviews, learning
- [PDF-09 Collage assembly](PDF-09-collage-assembly.md) — composite, 5-10m own (children excluded), lanes execute
- [PDF-10 Score against standard](PDF-10-score-against-standard.md) — leaf, 5-10m own (one instance per segment), lanes reviews
- [PDF-11 Feedback fix iteration](PDF-11-feedback-fix-iteration.md) — composite, 5-10m, lanes execute, forward
- [PDF-12 Stamp packet to Hadi](PDF-12-stamp-packet-to-hadi.md) — leaf, 5-10m, lanes forward, learning
- [PDF-13 PDF-to-context extraction](PDF-13-pdf-to-context-extraction.md) — leaf, 5-10m, lanes forward, learning

Status: draft-for-review. Hadi/Ravi review after JSON-layer discussion. Front matter in each file carries filter fields (category, layer, kind, side_chats, filter_tags, pick_when, inputs, timing) so side chats and filtering scripts can select the right job, plus communication requirements and the final-stamp commit schema.
