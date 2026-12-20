---
id: REFRESH-WATCHDOG-0041
family: LINESTATUS
stage: report
status: done
owner: ravi
updated: "2026-12-20 00:43 EST"
attempts: 1
target_file: plans/context/line_status/README.md
---

done 00:43 REFRESH-WATCHDOG-0041

Line-status refresh loop made self-recovering: systemd sz-refresh-loop.service (Restart=always, WantedBy=default.target) supervises it; hook sz-refresh-loop-watchdog polls refresh_loop_ensure.sh every 120 s to reinstall the unit after VM replacement, restart a hung loop (heartbeat >600 s), or detached-start as fallback; flock singleton kept. Planted test 10/10; kill -9 MainPID restarted by systemd; simulated replacement recovered by hook poll, STATUS files advanced. Code + unit + hook copy in plans/context/line_status/.
