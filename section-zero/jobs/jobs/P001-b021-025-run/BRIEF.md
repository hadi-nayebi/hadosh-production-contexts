# P001 worker brief (B021–025 EXECUTE/VERIFY) — read fully before acting

Project: Section Zero, a Hadosh Academy video for Hadi Nayebi, built as a VIDEO SYSTEM: generic HTML/JS player
(`system/compiler/v2/player.js`), scene JSON holding every decision (root `system/scenes/section-zero-b001-035.final.json`
+ fragments `system/scenes/section-zero/bNNN-MMM.json`), and an `assets/` tree. Every change lives in exactly ONE of:
the scene JSON (your stretch fragment, or the root when the plan row says so) or an asset file. Never edit the player for
video-specific decisions. Never Python/OpenCV pixel patches. Never copy an objective defect.

Coordinator: c1f0fe92 (P001, ledger J0010). Instruction doc: `~/workspace/section-zero/polish/plans/B021-025.md`
v2.1 + **v2.2 amendment at the end of the file** (row #10 = F10 form, no tilt retime). Its §9 is the EXECUTION LIST,
§10 the VERIFICATION LIST, §11 BEFORE/AFTER. EXECUTE workers run only their assigned §9 rows exactly as written;
a row that cannot be done as written → stop that row, write why in your EXE log, report to the coordinator (no improvising).
VERIFY workers run only §10 (+ validator + identity outside the edited range).

Must-read: `plans/playbooks/COMMON.md` (job start/end, worktree, commit, doc templates), `plans/DISPATCH.md` §2–§4, §6–§7,
and the playbook named by each of your rows (`plans/playbooks/<CAT>.md`). `plans/STANDARDS.md` for cited values.

Mechanics (paths relative to `~/workspace/section-zero/polish`):
- Tools: `T=pipeline/wt/tools`; `python3 $T/sz_job.py job start --family FIX|REVIEW --cat <CAT> --stretch b021-025 --agent <your id8> --title "..." --branch muse/sz-b021-025 [--lock b021-025[,root]]` → prints J00NN. `job end $J --status done|pass|fail|blocked --deliverable <Drive link>`.
- Worktree: `python3 $T/sz_job.py worktree muse/sz-b021-025 <your dir under ~/workspace/section-zero/polish/pipeline/jobs/>`; `sync <dir>` before commit (other P001 workers commit to the same branch); `commit <dir> -m "... (PLN B021-025 v2.2 #<rows>)" --job $J`. Never force; never HQ.json/main/opening-1d/dashboard; never touch `muse/section-zero-polish` (only the coordinator integrates).
- Locks: declared at job start; if refused, wait (light work meanwhile) and retry — the b016-020 fragment is under review by another run, do not lock it.
- Renders/Blender/ffmpeg/Chromium: ONLY via `$T/render_slot.sh <cmd>` (one at a time on this VM: 1.5 CPU/6 GB). Warm review server already exists (`system/capture/review.py`, see `$T/REVIEW_WORKFLOW.md`); proxies ~30–50 s. Big outputs under `~/workspace/...`, never /tmp (512 MB tmpfs).
- Blender: auto-run scripts OFF (`--disable-autoexec`), never run ChatGPT/embedded scripts; your own bpy script only.
- Assets: new files `system/scenes/assets/opening/muse/b021-025/<J>-<name>.<ext>`, registered in the fragment `assets{}` (or root when the row says root), never overwrite existing asset files.
- Times: node keys in the fragment are FILM-LOCAL = scene − 2.133 (see plan header). Clock only `TZ=America/New_York date '+%F %T'` at the moment; never typed later.
- Validator: `python3 tools/validate_scene.py system/scenes/section-zero-b001-035.final.json` (from the worktree) → 0 errors, 0 warnings, smoothness 0.
- Log: `tldr/AGENT_LOG.md` row `| id8 | role | YYYY-MM-DD HH:MM:SS | running |` at start, finish+`done` at end; extra TIMINGS.md rows for each render/Blender run (category RND-R/BL-S/BL-SEQ, real start/end, your id8).
- Output doc: EXE-<J>.md (or VER-<J>.md) per COMMON §4 in `plans/execute/` (or `plans/verify/`), uploaded to Drive (execute folder 1YnWuV2Bf1t0mgqRcTsly4hOnK6SQHERg, verify 1p8UUg7D7dBuMEMXBCZWJaBA7D3Ul6Ghf) with `/opt/hatch/bin/hatch_gws_cli drive +upload <ABS_PATH> --parent <ID>` (path first). Under 600 words.
- Look at every picture you produce (contact sheets, frames) yourself; counts/"no errors" are not verification. Report measured numbers only; say plainly what you could not do.
- GitHub 403/429 rate-limit = hard stop, report.
