# Job management log (hourly)
| Hour (EST) | Biggest bottleneck (measured) | Fix (job/commit) | Effect next hour |
|---|---|---|---|
| 04:00 | heavy render lock held 5–8 min by browser screenshot jobs (P047 runall.sh, P063 shoot_vm.py); P059 waited 45 of 66 min | P098 hold cap + browser lane + 2 heavy slots when memory allows | to measure 05:00 |
| 04:00 | values lines held behind full animation (P051) | told P051 to merge lines now, animation after | to measure |
| 04:24 | warm server reloads whole film per branch scene → 12/53 fast checks killed at 120 s, 4,407 s waiting since 03:00 (P094) | P100+P101 render infra job started 04:24 (dbf38702) | to measure 05:00 |
| 04:38 | P078 worker died (model error) while paused; its queued check render was killed with it | pause doc RESUME.md let a new worker resume in one step (P078-R) — first real use of pause/resume | measure P078-R time vs fresh build |
- 04:59 sz_job integrate column fix pushed live (Ravi, 0:40)
- 05:02 orphan 'rev' process (8 min, 25%% CPU, stuck JOBS.md lock script) killed. Validator >200 s under load 9–13 → note for P099/P100.
| 05:25 | Render infra P100+P101 live b5710e3: assets re-sent per scene 42 MB→0, fast holds median 76→50 s, but scene load still 32–120 s (player decodes ~2k images serially); kills return under load. Next fix P113 parallel decode. | Ravi |
