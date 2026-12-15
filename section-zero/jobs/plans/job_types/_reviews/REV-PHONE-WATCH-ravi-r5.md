# REV-PHONE-WATCH deep review r5 — Ravi, 2026-12-15
type: REV-PHONE-WATCH v5
Noema-written; re-review per r-821/r-828: r4 accepted v4 with no open change lines, so this round is regression of every deliverable check verbatim (tokens substituted: live_sha abc123, watcher run-w, maker run-m, width 390, cap 14, dur 300, standard_ids ["V5","V6","A2","A4"], instance TEST-1) on good + planted inputs in ~/workspace/scratch/tldr1522c/rev-phone-watch/ (run_checks.py, results.txt; cwd polish/, scratch child FIX-1 via JOBS_INST_DIR), plus broken-edge check. Regression found two check-exits-0-on-wrong-input defects, below.

step 1: Claim via jobs.py claim --by watcher_run on fresh head, refusing watcher_run == maker_run or live_branch head != live_sha; independence holds in step and deliverable.
step 2: Watch whole unit at phone_width_px recording caption_min_px, duration_watched_s and timestamped defects citing standard_id, minting fix children on fail; the duration record is not type-checked (change 1).
step 3: Re-verify live_branch head equals live_sha before seal, seal via jobs.py, hq note exact instance/verdict/result lines matching verdict file, read back at remote head; stale verdicts do not seal.

deliverable 1: verdict jq + repairs children check — planted-fail: good pass exit 0, future 2099 timestamp exit 1, pass-with-defect exit 1, short numeric watch 10 exit 1, caption below minimum on pass exit 1, desktop width 1440 exit 1, watcher==maker exit 1, fail fake repair NOPE-9 exit 1, fail without repairs exit 1, fail defect Z9 vs injected list exit 1, defect timestamp beyond duration exit 1, fail real repair child FIX-1 exit 0; BUT planted duration_watched_s:"0" (string) exits 0 and planted repairs:["FIX.*"] exits 0 (change lines 1-2).
deliverable 2: hq_note container_checks note --instance --keys result,verdict + exact instance/verdict greps — planted-fail: good note exit 0, junk "x: a b c d e" exit 1, note verdict fail against pass verdict exit 1, note naming OTHER-9 exit 1, note without result exit 1, all run.

standards: visual V5 lettering legibility and V6 background/void state govern phone-width judgement, audio A2 one take per beat and A4 loudness/peak gates frame audio feel; defect standard_id must be in the injected visual/audio list, planted Z9 refused exit 1.
deps: UNIT-SCORE produces the scored unit DONE at sha, live_sha mint-pinned from its source build on live_branch (producer exists, no broken edge proven: real repair child confirms exit 0, fake repair refused exit 1); fail repairs are children of this instance via jobs.py children.

## Four lenses
category: review/playback atomic reviewer, role/default_lane agree; mint re-bucketing from unit_duration_s and kill = 2x minted bucket still agree with front-matter default 9/10/20.
video-agnostic: clean; width, caption, duration, standard ids are mint tokens, no video names or numbers.
compartment: unit right for one unit watch; verdict file and hq note are mint fills inside target_files, refused at mint if absent.
information flow: review label right; live_sha enters pinned and re-verified at seal, verdict exits bound to instance with routed repairs on fail — except the two planted bypasses below let a pass claim full watch unwatched and a fail claim a routed fix that is only a regex.

## Change lines (contract defects, planted-fail proven)
change: duration_watched_s has no type check: jq orders strings above numbers, so planted pass verdict with duration_watched_s:"0" against dur 300 exits 0 (run_checks.py D1 PLANT, results.txt) while numeric 10 correctly exits 1. Fix: `(.duration_watched_s|type=="number" and .>=$dur)`, as caption_min_px already does.
change: repairs confirmation greps an unescaped regex: planted fail verdict with repairs:["FIX.*"] and a real child FIX-1 present exits 0, though FIX.* is no child instance (fake NOPE-9 correctly exits 1). Fix: match the id literally, e.g. `grep -Fq "$id "` anchored or awk `$1==id`, so only a real child id confirms.

verdict: change
