# REV-ROLES-FIX: re-review of the role split redo (Dec 25, 2026, about 02:46–03:00 EST)

Reviewer: review worker (system job), request H132. Reviewed ROLES-FIX (commit a2c6884) and DASH-FIX-STRIP-COUNTER (commit 388ec3c) against the 11 defects in REV-ROLES.md, plus CONTENTION, per-stage WIP and the render counter/strip fix. I changed only jobsdb fields and this report. I created no hooks or crons.
Research basis (independent): Kanban Guide (WIP ends at the Definition of Done; per-column WIP limits), Anderson *Kanban* (2010); render-wrangler practice (catch stalled, slow and contended jobs, not only failed ones); Linux PSI docs (`/proc/pressure/cpu` "some" avg60); ISO 19011 / ISO 9001 nonconformity handling (key recurrence on the subject, close only on verified absence); Python `datetime.fromisoformat` (3.11 accepts `Z` and fractional seconds); git practice (commit explicit paths, ignore caches).

## Tests (one at a time, `flock render-slot/cpu.lock nice -n 15`, about 14 s in total)
| Test | Result |
|---|---|
| roles/test_roles_fix.py | 47/47 PASS (4.6 s) |
| roles/test_roles.py | 43/43 PASS |
| test_drift.py | 16 rules, 32 cases PASS |
| test_constraint.py | 21/21 PASS |
| test_focus.py, test_rules_0155.py, test_method_panel.py | PASS |
| test_strip_counter.py | 19/19 PASS |

Hook dry runs (real runtime file `/opt/hatch/assets/hooks/hatch_hook_runtime.sh`, HATCH_HOOK_DRY_RUN=1, scratch state dir): render-wrangler 1.2 s, **silent**, 410/1356 frames, whole-run 9.24 s/frame, last 60 = 7.1, recent 120 = 8.6, no level shift, CPU pressure 38%, finish ~05:12 (04:41–06:10). standards-auditor 0.6 s, **wake** on WIP (18 started: 3 in progress, 13 awaiting review, 2 waiting for Blender) and LEDGER (rows 140, 146). `drift-state.json` and `drift.json` md5 unchanged before/after: no state written. Contract met (exactly one silent/wake; failures logged then silent).

Live render check: the 02:20–02:37 contention has cleared (last 60 frames 7.1 s/frame, CPU pressure 38%); finish ~05:12 is 5 min from the 05:07 told to Hadi, inside the 15-min slack. No correction owed.

## Defects 1–11: each checked on live data, not only fixtures
1. **Level shift** — right way. Baseline band = p10–p90 of 60-frame windows ending before the last 120 intervals (index arithmetic checked); recent-120 outside it → `level_shift`, `finish_recent`, `finish_effective`. Wrangler `slow` fires on 2 consecutive polls; drift_check ESTIMATE uses `finish_effective`. Whole-run mean still drives the promise when no shift.
2. **One done-frame test, one target** — right way. `frame_done` now has the RGB/RGBA mode check identical to `assemble_u1.check_frames`; cache bumped to v2 so old entries re-test. `roles/render-target.json` is loaded by `renderstat.load_target()`; constraint_panel, drift_check and wrangler all read it.
3. **Timestamps** — right way. 437 live time values, 0 unparsed (old code: 9). Fractional seconds, `Z`, naive (treated as New York) all parse. jobsdb normalises its TIME_FIELDS on save; 3 shapes remain only in ad-hoc fields (`script_started_at`, `checkpoint_at`), all parse.
4. **Recurrence key** — right way. `finding_key` = rule + explicit stable subject (job id, promise id, "cap", "stale", "debt"), else evidence with numbers stripped. Verified: "16 started…" and "15 started…" share a key; OVERRUN on job A vs job B stay separate.
5. **Throughput finished = done** — right way. `FINISHED = ("done",)`; code-done reported apart as awaiting review.
6. **Focus→render per unit** — right way in code: `focus.starts` in jobs.json, Unit 1 = 00:06; `set_focus` records a start once. **Gap: `focus.starts` has no U2 entry** while `allowed_units` is ['U1','U2'] since about 02:04, so the U2 payoff number cannot be measured until Ravi records it (order below).
7. **Defects by Hadi** — right way. Only `defect: true` counts; untagged shown as unknown; request-clerk body tags every new request true/false, process questions false. (The old keyword regex is still in the file, unused for the count.)
8. **Coordinator cadence** — right way. Body and HOOKS.md keep 20/40/80, changed only by the measured self-adjust; ROLE SPLIT paragraph explains why it never rises without Hadi's yes.
9. **slot_idle** — right way. `focus.blender_waiting`: waiting_blender_admission or a ready render/blender-session job; code-only work never counts. Same in wrangler and drift CONSTRAINT.
10. **Git** — right way. `.gitignore` covers `render-frames-cache.json`, `*-cache.json`, `roles/state/`; coordinator, clerk and process-reviewer bodies list their own files and say never `git add -A`.
11. **MIX busywork** — right way. Both no-video and no-system cases say "No action required … do not invent busywork"; HOOKS.md explains the auditor's state file.

**CONTENTION (new)** — right way. Last-60 rate > 1.25× whole-run mean on 2 consecutive polls → wake naming competing processes (ps, >5% CPU, Blender excluded) and CPU pressure, with a DO NOW/Done-when order. Small flag: it does not require CPU pressure as a second condition, so a genuinely heavier stretch of frames could trigger it; the message then says "none found above 5% CPU", which reads correctly. Acceptable.

**Per-stage WIP** — right way and correctly gated. `STAGE_LIMITS_APPROVED = False`; while false the single cap 6 fires (with the stage split shown in the evidence); tests prove both branches. Needs Hadi's one-line OK before turning on.

**DASH-FIX-STRIP-COUNTER** — right way. Render count = Blender processes only (ffmpeg is CPU load), old history samples recounted from stored procs; constraint and drift strip lines wrap at the 1080 px width with no word lost (I viewed the worker's scratch crop: every line inside the picture, pill reads "1 render"). No panel removed or reshaped. (Pill counts any Blender process, e.g. a dump session, which also occupies the slot — correct for the constraint.)

## One new defect (in SYS-DASH-SPLIT's headline code, not in the 11)
- **Headline "next to watch" falls back to the earliest open promise of any kind.** The 02:40 scratch strip read "next to watch: dashboard interval set from measured run time ~2:40 AM" — an internal promise, not something Hadi can watch. That promise is now closed, so the live headline will read the 3 AM preview, but the next internal promise will break it again. Right way: fall back only to promises/dailies that are watchable (a `watch: true` field set by the clerk, or what-text matching preview/video/proof), and set `deliverables.next_watchable` when Ravi tells Hadi a watch time. Registered as **HEADLINE-WATCHABLE** (ops, 5 min, scheduled). It does not block any switch: the same headline already draws in the live dashboard.

## Flags (no verdict change)
- MIN3/`deps_done` in drift_check treats a code-done dependency as finished for readiness, while throughput and WIP treat code-done as unfinished. Launching on an unreviewed dependency is a deliberate pipeline overlap but risks rework if the review says shortcut; say so in focus.py or require done for build dependents.
- Standards-auditor wake reason truncates each finding to 90 characters (cut mid-word); the full text is in the payload. Cosmetic.
- The live WIP count is real: 13 code-done jobs awaiting review. Stop starting, start finishing.

## Verdicts
| Job | Verdict |
|---|---|
| ROLES-FIX | **right way** |
| DASH-FIX-STRIP-COUNTER | **right way** |
| SYS-DASH-SPLIT, DASH-FIX-RATE-WIP, DASH-FIX-ESTIMATE-RECUR | keep REV-ROLES "shortcut"; **superseded** by ROLES-FIX (redo right way); SYS-DASH-SPLIT's headline fallback goes to HEADLINE-WATCHABLE |
| DASH-CONSTRAINT, DASH-V2 | keep "shortcut"; **superseded** (their redos are now right way) |

## GO / NO-GO
- **render-wrangler hook: GO** (unchanged from REV-ROLES; now with slow + contention). Create disabled → dry_run → enable.
- **standards-auditor hook: GO.** Defect 4 fixed and proven live. Its first real run will wake once (new key format) on WIP and LEDGER — expected.
- **request clerk + coordinator switch: GO, in one step** (clerk cron created and coordinator body/title updated together, so only one job writes asks-ledger `last_scanned`). Cadence stays 20/40/80. Read back with cron_view.
- **process-reviewer cron: GO after one register write:** record `focus.starts.U2` (via `focus.set_focus` inside `jobsdb.update`) with the time Ravi decides Unit 2 became a focus unit (`allowed_units` gained U2 at about 02:04). Without it the U2 payoff line reads unknown — not wrong, but the payoff test is the reason this cron exists.

## Orders
1. DO NOW: Ravi record `focus.starts.U2` in jobs.json through jobsdb (focus.set_focus). Done when `focus.starts` has a U2 time.
2. DO NOW: Ravi launch HEADLINE-WATCHABLE (ops, 5 min). Done when the headline fallback picks only watchable items and a test proves an internal promise is skipped.
3. DO NOW: Ravi create the hooks and crons per roles/HOOKS.md in the order: render-wrangler, standards-auditor, then clerk + coordinator together, then process reviewer after order 1. Done when hooks_list/cron_view read back each one as specified.
4. WAITING ON HADI: one-line OK for per-stage WIP limits (in progress ≤6, awaiting review ≤3, Blender-waiting shown apart).
