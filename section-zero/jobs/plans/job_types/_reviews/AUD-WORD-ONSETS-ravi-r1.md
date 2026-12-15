# AUD-WORD-ONSETS v1 — Ravi deep review r1 (2026-12-15, prep sprint)

Whole file read; deliverable checks run for real with planted inputs (below).

step 1: claim-first-commit-wins is right, but the take it runs on is not pinned by sha in instance_fill/source, so onsets can be extracted from a superseded take and still seal
step 2: "extract onsets with ids/confidence" names no tool/method, no word-id scheme (ids must match beat text words), no confidence scale or floor, and no rule for words the aligner misses or duplicates
step 3: seal plus remote readback is right, but readback never checks onset count against the beat's word count or last onset against take duration

deliverable 1: jobs.py check only proves changed files equal target_files and JSON pointers stay inside target_paths; onset values are never validated. planted-fail: ran it on {"words":[{"id":"w2","onset":9.9,"confidence":0},{"id":"w1","onset":-5,"confidence":2}]} — CHECK PASS exit 0; out-of-order, negative, confidence outside 0-1 all pass
deliverable 2: hq_note check is bare test -f, proves existence only. planted-fail: empty submit note passes exit 0 (ran it); use test -s plus instance_id grep

standards: A2 (one take per beat; onsets are the beat's only stored visual-time anchors, so monotonicity and bounds are load-bearing) A4 (machine checks gate every link — onset validation is exactly that gate); standards_groups [audio] misses transcript T1 (onset words must equal the locked beat text, word for word, in order)
deps: AUD-VOICE-TAKE produces the take — named, good; consumer BEAT-AUDIO-LINK copies words[] from the asset manifest, so onsets must also pass through ASSET-REGISTER with the take sha they were extracted from

Lenses:
- category: atomic builder at beat compartment is right; 4-min estimate is credible only if the aligner tool is named and scripted.
- video-agnostic: clean; word-id scheme must be generic (beat-local index), not this video's beat numbering.
- compartment: beat is right and critical: every visual time anchors to these onsets within the same unit, so a wrong onset silently re-times visuals — the check, not review sampling, must catch it.
- information flow: declared PDF->assets, but onsets flow from take audio + locked transcript; declare that flow so pickup injects both.

verdict: change
change: deliverable 1 check validates onsets: count equals beat word count, ids match beat text order, onsets strictly increasing, 0 <= onset < take duration, confidence in [0,1] with a stated floor and a named fallback for below-floor words; planted out-of-order/negative input must exit nonzero
change: step 2 names aligner tool/method and word-id scheme; source pins take sha; output records take sha beside onsets so a take swap invalidates them
change: standards_groups add transcript; info_flow corrected; deliverable 2 test -s plus instance_id grep
