# REVIEW-ALT-FORK (row 5582) — worker ALT-FORK row 5375, beat ALL (generic A/B fork machinery)
Reviewed 2026-12-11 23:54 EST. No worker report file existed (context/reports/ALT-FORK.md missing); claims taken from the 5375 job body. Zero GitHub: code read from the local working copy work/alt-wt/system (live.js md5 2b9f5aa5, identical in alt-root-union-mirror and alt-land-b066-mirror).
Verdict: effective yes for the ENGINE (lasting, generic, still the base of every ALT job); the UI half FAILED Hadi's 22:23 rule and was already redone by ALT-UX-2223 row 5426 (redo_of: ALT-FORK, reviewed effective by REVIEW-ALT-UX-2223). No new -R row.
1. ok engine generic: player.js:1431-1450 variantPlan/variantView take fork/rejoin/options only from spec.variants; grep of live.js/player.js/audio.js finds no beat ids or times (only a comment at live.js:505).
2. ok JSON holds the decisions: scenes/section-zero/alt-b040.json variants/alt-b040 fork 278.237 rejoin 281.173 default a, options [a, b] (A2 dropped, as claimed in 003a702).
3. ok validator variants rules: tools/validate_scene.py:31 + :297 (fork_beat/rejoin_beat checks, RUNTIME line).
4. ok playbooks: plans/playbooks/ALT.md exists; context/queue_tiers.py has ALT (5 hits).
5. WRONG vs Hadi 22:23: ALT-FORK's own UI was a big pop-up card covering the middle of the video (goal hidden_files/alt/countdown_390.png: "Two versions of B040 are coming. Which one?" with 3 option rows over the picture) + A/B chip row.
6. WRONG vs Hadi 22:23: countdown was 3-2-1, rule says 5->1 on the default circle.
Current code (after redo) against the 22:23 rule — all PASS: no pop-up card (only #ml-altc circles, live.js:122-154); lettered circles A/B/C, 28-32 px, tap 44x44, portrait control row / landscape letterbox corner (live.js:122-141, altPlace 578); default circle has draining ring + number, CUE=5 (561, 668-676); tap = altSwitch, no tap = default plays (altTap 608-615); rejoin: circles back for 5 s, tap other = jump to fork-BACK(4 s) (612-613, 677-679).
Unverified (zero GitHub): commits a8f80f5 / 003a702 / redo bf3a241 on muse/sz-next; validator 0 errors; identity 12/12; runtime 13:22.859.
Fixed here: plans/playbooks/ALT.md had only the 21:29 "countdown" wording and no 22:23 UI rule (root cause of the card) -> added "## Fork UI (Hadi 22:23)" section (no cards, circles, CUE 5, BACK 4, phone-still check, JSON-only fork data).
playbook fix: ALT.md now carries the 22:23 fork UI rule; any live.js UI ALT job must check portrait+landscape stills against it before done.
STATS new_items=4 sourced_items=4 verified_ok=4 verified_wrong=2 duplicates=0 playbook_defects=1 events_added=0 gaps_closed=1 json_writes=0 plan_ready=no
