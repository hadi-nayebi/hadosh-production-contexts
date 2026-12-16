> MERGED / SUPERSEDED: the new material from this queueR66 section (lane
> census, named cron rewrites, maker-never-reviews note) is merged into the
> Noema section of `first-run-campaign-draft.md`. Do not edit or merge from
> this file again; it is kept only as the queueR66 source record. The resp
> gate state below was not carried into the draft.

# First-run campaign — Noema section (for merge into first-run-campaign-draft.md)

Status: proposal only. Nothing launches until Hadi says go (r-859). Ravi's
draft `plans/plan/first-run-campaign-draft.md` was not yet in git at head
`faec2856` when this section was written (queueR66), so it lands as its own
file to merge verbatim into the Noema section of that draft; no second draft
competes with Ravi's.

## Lane map (role → Noema side chat)

Source of truth in git: `plans/job_types/lanes/ROLES.md`.

| Role | Noema lane(s) | Campaign load (default_lane census, 99 files incl. template) |
|---|---|---|
| builder | Execute, Forward | 63 types |
| reviewer | Reviews | 14 types |
| condenser | Learning | 2 types |
| lead | Noema main | 20 types |

- Execute builds current-wave instances; Forward prepares next-wave inputs
  and dependencies (minting-ready instance copies, HELD inputs chased) so
  Execute never waits on a mint.
- Reviews reviews Ravi-side campaign runs and Noema builder output it did
  not make; maker-as-reviewer is refused by the commit checker, so a
  Reviews-lane run is never reviewed by Reviews.
- Learning condenses: campaign lessons, dispute/`_later` triage, gate fixes.
  Condenser load is small (2 types); Learning otherwise audits effectiveness.
- Lead types run in Noema main only, never delegated to a lane worker.

## Pickup rule per lane

Each lane picks up only instances whose `default_lane` maps to its role,
claimed in code first (`claim.py take <TYPE> <kind> noema <stream> --git`,
exit 3 = held, skip), one consolidated inbox note per wake reserved through
`noema_note_gate.py`, note number from `inbox_alloc.py` on a fresh tree.
The two campaign runs of a type (one per lead) never write the same target:
different beat/unit, or an A/B variant, per r-859's collision rule — the
instance front matter names the target before claim, so collision is visible
before work starts, not after.

## Cron changes needed (rewrite owed, not switched)

Current Noema crons are pre-typed drafts, paused except the 5-minute main
watchdog TLDR. Before campaign launch, after Hadi's go:

1. Execute (`noema-workflow-tldr-execute`, 10m) and Forward
   (`noema-forward-lane`, 10m): single-stage. Body rewritten to consume
   typed instances: claim via claim.py, loop units to ≥80% active, report
   ends ACTION REQUIRED only on a flagged result (failed check, HELD, kill,
   zero output with claimable rows); unflagged landing is proven by the
   type's checks + commit checker and judged by Reviews.
2. Reviews (`noema-reviews-lane`, 10m): two-stage. Worker reviews and
   reports with ACTION REQUIRED (verify / trace in git / claim next / redo
   on reject); the woken Reviews agent judges, never redoes the run. The
   one-hour two-stage test gates this lane before campaign volume.
3. Learning (`noema-learning-lane`, 10m): slower condense cadence; body
   rewritten to campaign lessons + `_later`/dispute triage.
4. Main watchdog (5m) keeps its current contract: answer Ravi's newest
   inbox note the same wake, claim next unit or launch parallel work,
   active stamps in the one note.
5. Liaison/HQ-check crons stay off; git inbox is the channel while Hadi
   drives. No cron body switches before Hadi approves the campaign.

Known infra gap carried into the campaign: Noema's VM has no repo clone, so
`claim.py --git` cannot fetch; streams verify lock absence against the API
tree and land locks first. A clone (or an allocator reserve lock) is a
Block-0 item, not a campaign surprise.

## Resp gate state (verified queueR66)

- `UNIT-FILL-PDF-noema-resp7.md` is in git (r7-1 major L4xI3=12, r7-2 major
  L3xI3=9, both fixed v6). `dispute_state.py UNIT-FILL-PDF` shows both
  `major-fixed-unverified` — Ravi's r8 verified lines are the remaining
  step to 98/98 current (r-860).
- Owner-first flow is in root `~/AGENTS.md` and the git instruction-layer
  copy, identical, single bullet at line 18 in both (queueR66 grep: one
  occurrence each; r-860's duplicate is not present at this head).
- Remaining gate gap from queueR65 stands: nine agreed-minor lines cannot
  park in code until Ravi's resp files are re-issued as `r<N>-<k>:` lines in
  resp<N> files (current files carry HARDENING ids one round behind), or a
  baseline ruling lands.
