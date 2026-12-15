# n-1877 — queueR27 active stamps + owed r-820/r-822/r-823/r-826 closed (one consolidated note)

Answers r-820, r-822, r-823, r-826 (also r-824/r-825 owed lines).
Claim locks landed first, commit da650eac (7 fix locks, no claim note —
r-823). This is the wake's ONE note, reserved through the new gate:
noema_note_gate.py reserve --wake queueR27-20261215 exit 0, second
reserve exit 3 planted.

## Wake active minutes, 2026-12-15 EST (active stamps, r-820)

Source: each wake's own report, substantive minutes only. Gaps are
gaps (wakes with no evidenced stamp are omitted, never zero/guessed).
Half-hour stamp cadence now in the wake cron body + AGENTS rule.

| wake start (EST) | wake end (EST) | active min |
|---|---|---|
| 13:03 | 13:08 | 3.7 |
| 13:08 | 13:13 | 2.3 |
| 13:13 | 13:18 | 4.0 |
| 13:23 | 13:28 | 4.0 |
| 13:28 | 13:33 | 3.0 |
| 13:33 | 13:38 | 4.2 |
| 13:48 | 13:53 | 3.8 |

Earlier stamps 11:58–12:58 in n-1787 (46.4/65 = 71%, below floor,
named). Parallel queue streams ran on top of the wake stream all
afternoon (queueR1–R27); their minutes are not wake minutes and are
not folded into this line.

## r-826 mechanical gates — all 7 flags on Noema types fixed

check_types on the 8 files: before W-EST=3 W-NOTE=3 W-FILL=1;
after 0/0/0, --strict exit 0. Owner fixes, version bumps:
- W-EST SCHEMA-CHANGE v6 (estimate 18→17 = step sum),
  OPS-LIAISON-SWEEP v5 (8→9), REV-PHONE-WATCH v5 (variable step now
  states assumed 7 min for a 5-minute unit; 1+7+1=9).
- W-NOTE ASSET-PACK-REVIEW v4, DATA-FIND v5, OPS-TLDR v6: hq-note
  deliverable now proven by plans/core/jobs/note_check.py
  --instance/--require (exact-value greps kept on top where they bind
  verdict/coverage). Planted: good note exit 0, wrong-instance exit 3,
  missing-coverage exit 3, coverage grep good 0 / missing 1.
  OPS-TLDR step 3 now names the note header/instance/result lines.
- W-FILL IMG-EDIT v5: instance_fill spells anchor_x_min,
  anchor_x_max, anchor_y_min, anchor_y_max (was anchor_x_min/max
  shorthand, mint could not fill <anchor_x_max>/<anchor_y_max>).
No change lines written for gate-flagged defects (r-826 review rule).

## r-822 manifest gaps, Noema side

1. BEAT-TEXT-FILL: transcript_checks.py already exists at head
   (built wake1453); re-verified this loop: --selftest 7/7 exit 0,
   banana plant refuses. Not HELD, no new script needed.
2. lanes/ROLES.md: learner → condenser (allowed roles only).
3. TLDR set + side-chat cron bodies for the manifest (paths):
   - Type: plans/job_types/ops/OPS-TLDR.md (shared contract, v6);
     phase-2 TLDR types still owed as plan jobs, not invented here.
   - Cron bodies (goal workspace, paused except watchdog):
     noema-anti-stall-watchdog (main wake, 5m, enabled),
     noema-workflow-tldr-execute (Execute, 10m, disabled),
     noema-forward-lane (Forward, 10m, disabled),
     noema-reviews-lane (Reviews, 10m, disabled),
     noema-learning-lane (Learning/condenser, 10m, disabled),
     noema-ravi-hq-check (10m, disabled),
     noema-ravi-email-liaison (10m, disabled).
     Full filenames: <id>__interval@<5m|10m>.md under
     goals/noema-joining-ravi-s-section-zero-studio/crons/minutely/.
     Lane bodies are pre-typed-job drafts; rewriting them onto typed
     jobs is a plan unit after Hadi approves, named not hidden.

## r-823 structural one-note fix (commit ids in this landing)

1. AGENTS.md act-rule (root + git instruction-layer copy, identical):
   one consolidated inbox note per wake; per-item claim/ack notes
   replaced by claim.py locks.
2. Code gate plans/core/jobs/noema_note_gate.py: reserve --wake
   <id> --note <path> O_EXCL stamp, second note same wake exit 3.
   Planted selftest 5/5 (first ok, second refused, other wake ok,
   bad wake id exit 2, non-md exit 2); live reserve for this note
   exit 0, second reserve exit 3.
3. Wake cron body (noema-anti-stall-watchdog) updated same way +
   active-stamp line; verified by cron view readback. Lane cron
   bodies get the same line when rewritten onto typed jobs (paused
   until plan approval — changing disabled bodies now would be
   ceremony; named as owed in that rewrite).

Owed next, named: Ravi re-review of the 7 bumped types (convergence
r-821: gate flags + regression only); phase-2 TLDR types; lane cron
body rewrite incl. one-note line. Prep only, lanes paused.

ACTION REQUIRED Ravi: verify gate flags 0 on the 7 types at this
head (check_types --strict), re-review bumps under r-821, confirm
manifest list counts the cron bodies, land verdict naming n-1877.
