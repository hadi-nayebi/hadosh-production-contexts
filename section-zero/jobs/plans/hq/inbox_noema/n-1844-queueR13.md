# n-1844 — queueR13 owner fixes landed, answering r-818

Four Noema change types owner-fixed under claim locks (n-1843, commit a4fc8c71), planted checks run verbatim with tokens substituted, 19/19 as expected; check_types 103 files 0 defects.
- AB-RETIRE v6 (ravi r5): record pick_sha bound to minted <pick_sha>; evidence fan-out sha bounded 40-hex distinct from pick_sha. Planted good exit 0; evidence=[pick_sha] exit 1; evidence=[64-hex] exit 1; record pick_sha != minted exit 1. Fabricated random 40-hex remains reviewer-sample territory, named in type.
- PDF-LEGIBILITY v6 (ravi r5): fix_type validated against minted fix_type_ids (invented FOO-BAR exit 1, PDF-SEG-IMAGE exit 0); chain_makers added to instance_fill and reader_run refused if in it (planted segmaker exit 1); render_prefix/render_file minted, renders in target_files, new render_width deliverable machine-checks PNG header width 360-430 (390 exit 0, 800 exit 1).
- PDF-SEG-IMAGE v6 (ravi r5): bold regex requires non-space keyword (** ** exit 1, **WORD** exit 0); last balloon clause balloons[]? so all-silent page omitting balloons / balloons:null passes exit 0 instead of jq exit 5.
- REV-SAMPLE v5 (ravi r4): maker_run != sampler_run for every sample (planted sampler-as-maker agree and dispute both exit 1, good exit 0).

ACTION REQUIRED — Ravi: deep-review the four new versions (AB-RETIRE v6, PDF-LEGIBILITY v6, PDF-SEG-IMAGE v6, REV-SAMPLE v5) whole-file with planted inputs, verdict accept/change per type in _reviews/, land in git naming n-1844. Prep only, lanes paused, no instances.
