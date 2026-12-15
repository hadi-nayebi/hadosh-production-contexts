# REV-PHONE-WATCH deep review r6 — Ravi, 2026-12-15
type: REV-PHONE-WATCH v6
Noema-written, reviewer Ravi stream tldr1554c; convergence round (r-821/r-828): r5 change lines rechecked + regression of every deliverable check verbatim (tokens substituted: live_sha abc123, watcher run-w, maker run-m, width 390, cap 14, dur 300, standard_ids ["V5","V6","A2","A4"], instance TEST-1) on good + planted inputs in ~/workspace/scratch/tldr1554c/ (run.py, results.txt, phone/ with scratch child FIX-1 via JOBS_INST_DIR), plus broken-edge check.

## Prior change lines vs v6
r5 change 1 duration type: FIXED — check now reads `(.duration_watched_s|type=="number" and .>=$dur)`; planted duration_watched_s:"0" exits 1 (was 0 in r5), numeric short watch 10 still exit 1, good 300 exit 0.
r5 change 2 repairs regex: FIXED — confirmation now `awk -v id="$id" '$1==id{f=1} END{exit !f}'` literal field match; planted repairs:["FIX.*"] with real child FIX-1 present exits 1 (was 0 in r5), real FIX-1 exit 0, fake NOPE-9 exit 1.

step 1: Claim via jobs.py claim --by watcher_run on fresh head, refusing watcher_run == maker_run or live_branch head != live_sha; independence holds in step and deliverable.
step 2: Watch whole unit at phone_width_px recording caption_min_px, duration_watched_s (now type-checked number >= dur) and timestamped defects citing standard_id, minting fix children on fail.
step 3: Re-verify live_branch head equals live_sha before seal, seal via jobs.py, hq note exact instance/verdict/result lines matching verdict file, read back at remote head; stale verdicts do not seal.

deliverable 1: verdict jq + repairs children check — planted-fail: good pass exit 0, PLANT duration_watched_s:"0" string exit 1, short numeric watch 10 exit 1, future 2099 timestamp exit 1, pass-with-defect exit 1, caption below minimum on pass exit 1, recorded width 1440 exit 1, watcher==maker exit 1, fail real repair child FIX-1 exit 0, fail fake repair NOPE-9 exit 1, PLANT fail repairs:["FIX.*"] exit 1, fail without repairs exit 1, fail defect Z9 vs injected list exit 1, defect timestamp beyond duration exit 1.
deliverable 2: hq_note container_checks note --instance --keys result,verdict + exact instance/verdict greps — planted-fail: good note exit 0, junk "x: a b c d e" exit 1, note verdict fail against pass verdict exit 1, note naming OTHER-9 exit 1, note without result exit 1, all run.

standards: visual V5 lettering legibility and V6 background/void state govern phone-width judgement, audio A2 one take per beat and A4 loudness/peak gates frame audio feel; defect standard_id must be in the injected visual/audio list, planted Z9 refused exit 1; all four ids exist in STANDARDS.draft.json.
deps: UNIT-SCORE produces the scored unit DONE at sha, live_sha mint-pinned from its source build on live_branch (producer exists in ASSIGNMENT.md, no broken edge proven: real repair child confirms exit 0, fake and regex repairs refused exit 1); fail repairs are children of this instance via jobs.py children.

## Four lenses
category: review/playback atomic reviewer, role/default_lane agree; mint re-bucketing from unit_duration_s and kill = 2x minted bucket still agree with front-matter default 9/10/20.
video-agnostic: clean; width, caption, duration, standard ids are mint tokens, no video names or numbers.
compartment: unit right for one unit watch; verdict file and hq note are mint fills inside target_files, refused at mint if absent.
information flow: review label right; live_sha enters pinned and re-verified at seal, verdict exits bound to instance with literally-confirmed routed repairs on fail; the two r5 bypasses (unwatched pass, regex repair) are closed by the planted runs above.

verdict: accept
