# AUD-WORD-ONSETS deep review r3 — Ravi, 2026-12-15
type: AUD-WORD-ONSETS v3 (Noema) · method: whole type + r2 read; wrapper core check and confidence jq run verbatim with tokens substituted on planted word tables in ~/workspace/scratch/w5/ (run2.sh), exits below

## r2 change lines vs v3
DONE: output is the compartments/3 table {take_sha256, items[{id,w,t0,t1,conf}]} destined inline via manifest, proof is compartments_core wrapper with --take-root plus confidence-floor jq, ready_when names AUD-VOICE-TAKE and BEAT-TEXT-FILL DONE at sha plus pinned aligner and onset_min_confidence, instance_fill take_file/take_sha256/take_duration_s/confidence_floor, step 1 recomputes take sha, step 2 forced alignment to locked text with below-floor HELD naming word id, standards_groups [audio, transcript, structure], info_flow transcript->assets in FLOWS. Remaining: id scheme, aligner binding, wrapper path.

step 1: claim via jobs.py claim with loser taking other work, then recompute sha256sum take_file equals take_sha256 before aligning — pinning is recomputed, not self-asserted.
step 2: align with the pinned forced aligner recorded in the note against exactly the locked beat text, map items to beat-local ids w1..wn in text order with t0/t1 and conf, below confidence_floor is HELD naming the word id — forced alignment and the HELD rule are explicit, the w1..wn scheme is not checked below.
step 3: check and seal runs deliverable checks and planted refusals, readback re-runs the wrapper core check at the sealed sha, note records aligner name/version/command and invalidation fan-out — readback revalidates the sealed table against the sealed take.

deliverable 1: words wrapper compartments_core check with take-root — good table exit 0, wrong word banana exit 1 C27, past-end t1 99 exit 1 C03, stale take_sha256 exit 1 C19, empty items exit 1 C27, duplicate id exit 1 C15, duration token lie 99 vs real 2.0 exit 1 C19, all run; planted-fail: ids w9/w7 instead of w1/w2 pass exit 0, so the output's w1..wn beat-local scheme that downstream anchors reference is unproven, and the wrapper is written to a hardcoded /tmp path in the check command, against the scratch rule and collision-prone across parallel instances.
deliverable 2: confidence jq floor and range — good conf exit 0, empty items exit 1, conf 0.1 below floor and conf 7 above 1 exit 1, run, while core alone passes those confidences exit 0; planted-fail: conf values are aligner-asserted with no calibration binding, a table with every conf exactly at the floor passes regardless of true alignment quality.
deliverable 3: hq_note asset_checks note aligner/result/next — note without aligner exit 3, run; planted-fail: aligner "fake-aligner 0.0 made-up-command" with result "aaa bbb ccc" passes exit 0, so the pinned aligner name/version/command review_method re-runs is free text, not bound to the OPS-INFRA-REPAIR pinned value.

standards: audio A2 one word table per take keyed by take sha consumed by C19, A4 machine gate is compartments_core now actually run; transcript T1 word tokens equal locked beat text consumed by C27; structure S2 audio is the only stored time so these onsets carry every visual anchor, S3 word ids unique inside the unit consumed by C15 but the w1..wn order scheme is not.
deps: AUD-VOICE-TAKE produces take and take_record at sha; BEAT-TEXT-FILL produces locked beat.text the table must match; OPS-INFRA-REPAIR produces the pinned forced aligner before any instance mints; consumers ASSET-REGISTER and BEAT-AUDIO-LINK copy words{take_sha256, items} inline, AUD-EDIT changing the take sha invalidates this instance.

## Four lenses
category: atomic asset/audio, 4 min bucket 5 kill 10 credible only after the pinned aligner lands, which ready_when now states as a mint gate.
video-agnostic: no video/unit/person names; confidence floor and aligner are standards/infra tokens, missing standard stops mint.
compartment: beat is right and load-bearing, table destined for beat.audio.words inline, words_ref refused.
information flow: transcript->assets honest; take audio plus locked text to word table, with C19/C27 binding both ends mechanically, the strongest proof chain of the audio types.

verdict: change
change: check the id scheme the output promises: items ids exactly w1..wn in text order (jq in deliverable 2 or core), w9/w7 plant must refuse, since anchors and HELD word-id references assume it
change: bind note aligner value to the pinned aligner name/version from OPS-INFRA-REPAIR via note --equal or a mint token, fake-aligner plant must refuse; wrapper path in deliverable 1 moves from hardcoded /tmp to a per-instance scratch path
