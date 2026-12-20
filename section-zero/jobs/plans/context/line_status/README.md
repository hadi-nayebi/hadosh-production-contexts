# Line status refresh (2026-12-19 22:15 EST)
Root cause of staleness: assets refresh_loop was finite (80 cycles) and died silently; pdf_line had no refresher and no owner rule.
Fix: named owner per line rewrites on change (assets_line/ASSET_BRIEF.md, pdf_line/BUILDER_BRIEF.md + REVIEWER_BRIEF.md in goal hidden_files); indefinite singleton refresh_loop.sh (flock + heartbeat) reruns both status_update.py every ~3 min as backstop. Both refreshers lock + atomic-write; counts/hashes recomputed from disk, never hand-edited.
Live files: goal hidden_files/assets_line/STATUS.json + pdf_line/STATUS.json. Copies here are the 22:15 snapshot + the refresher code, landed so the fix survives.

## Update 2026-12-19 23:41 EST — review_line added
review_line/STATUS.json went 134 min stale: it was the one line refresh_loop.sh
did not refresh, and the loop itself died in the ~23:10 VM restart (heartbeat
23:09 EST, pid gone; assets/pdf STATUS also ageing). Fix: loop restarted
(pid in assets_line/refresh_loop.pid) and now also reruns
review_line/review_status.py every cycle; owner rule added to
review_line/REVIEWER_BRIEF.md (verdict writer rewrites STATUS same run).
review_status.py now also snapshots vb_status U1–U7, plans verdict files, and
jobs-engine instances waiting review, and annotates queue requests with no
review-line verdict with any plans verdict naming them. Copies here:
review_status.py, review_STATUS.snapshot.json, updated refresh_loop.sh.
Live file: goal hidden_files/review_line/STATUS.json.

## Update 2026-12-20 00:41 EST — loop self-recovering (systemd + hook watchdog)
The loop was still a bare nohup process: a VM restart/replacement killed it
and the heartbeat rule only detected. Now: systemd unit
sz-refresh-loop.service (canonical copy in goal hidden_files/assets_line/,
Restart=always, WantedBy=default.target — the target this guest reaches;
HOME pinned, refresh_loop.sh cd is absolute because systemd HOME !=
/home/hatch) supervises the process; runtime-managed hook
sz-refresh-loop-watchdog (poll 120 s) runs refresh_loop_ensure.sh, which
reinstalls the unit from the canonical copy if /etc was wiped, restarts a
hung loop (pid alive, heartbeat >600 s), falls back to a detached start,
and wakes main only on failure or >2 restarts/hour. flock singleton kept.
Proof: planted test_refresh_watchdog.sh 10/10 (dead/healthy/duplicate/
hung/killed); kill -9 of MainPID -> systemd restarted it (95529 -> 95770);
simulated replacement (stop+disable+delete unit) -> hook poll reinstalled,
enabled and started it (pid 98302), STATUS files advanced. Limit: actual
boot after VM replacement not observed; the hook is the recovery path if
default.target does not pull the unit. Copies here: refresh_loop_ensure.sh,
test_refresh_watchdog.sh, sz-refresh-loop.service,
sz-refresh-loop-watchdog.hook.sh, updated refresh_loop.sh.
