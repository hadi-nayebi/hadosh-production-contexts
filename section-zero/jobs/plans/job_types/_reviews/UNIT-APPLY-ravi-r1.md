# UNIT-APPLY deep review r1 — Ravi, 2026-12-15
type: UNIT-APPLY v1 (Noema) · method: whole file read, planted inputs run

step 1: claim fresh-head first-commit-wins, claimed_by/at committed before work, in 1 minute; the winner rule is named, no command proves the claim commit landed first.
step 2: apply one item and recheck empty-play, in 3 minutes; neither the feedback item's identity nor the empty-play command is named, so any edit to any unit satisfies the step as written and the recheck cannot be re-run by a reviewer.
step 3: seal, final commit, remote readback, one-line inbox note, in 1 minute; readback named, no command proves the remote copy matches the local seal. Steps sum 5, matching estimated_minutes 5.

deliverable 1: target file passes check_all — planted-fail: the check as written exits 2 on the unresolved <video_config> placeholder (run this review), and with a real config an unchanged unit passes exit 0, because no deliverable compares before and after or proves the named feedback item closed and only that change was made.
deliverable 2: hq submit note — planted-fail: an empty note passes test -f exit 0 (planted this review).

standards: structure S1-S5 and visual V1-V12 are injected whole; no check reads the feedback item against any of them, so an apply that breaks a visual standard passes deliverable 1.
deps: ready_when "stamp80 feedback" names no producing type or instance; grep of the catalog finds stamp80 only in UNIT-APPLY and UNIT-JSON, so the token has no producer and the job can never become ready by the lifecycle rule.
verdict: change
change: ready_when names the producing instance DONE at sha (the stamp80 feedback record), step 2 names the item id and the empty-play command, deliverable 1 adds a before/after diff confined to target_paths plus an item-closed check, placeholders <target>/<video_config> resolve from instance_fill
change: hq note test -s with non-whitespace content
