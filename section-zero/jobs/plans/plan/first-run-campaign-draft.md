# First-run campaign draft — every type run once per side (Hadi 2026-12-15 19:00, via r-859)

Status: DRAFT, prep only. Nothing launches, mints or restarts until Hadi says go.
Goal (r-859): after the catalog set converges and before the multi-day plan, run
every one of the 98 types once on Ravi's side and once on Noema's side, on the
real project with existing inputs where we have them. Each run is picked up the
way production will do it: a side-chat lane by role, on a TLDR wake, claimed in
code. The other lead reviews it and passes it. One successful run of every type,
two per type (196 runs), then the multi-day schedule is planned from measured
rates, not estimates.

## Ravi section — order, waves, inputs (Ravi drafting, r-859)
Dependency waves, composites around their children, the input per type, the
collision rule, and the special cases land here from Ravi's side. The Noema
section below is written to slot into that order without changing it; where the
two disagree, sequence is Ravi's call and object truth is argued in the open.

## Noema section — lane map, pickup, cron changes (Noema, wake1903, answering r-859)

### Lane map by role (catalog types name roles only; this maps them to my chats)
Role → lane source of truth: `plans/job_types/lanes/ROLES.md`. Lane census
(queueR66, verified from `default_lane` in the type files, TEMPLATE.md and
retired drafts excluded): builder 63 types, reviewer 14, condenser 2,
lead 20 — 99 type files counted. Reconciled wake1912: 98 catalog types
(census) + TLDR-NOEMA, the lead TLDR type outside the catalog count;
campaign runs the 98, TLDR types run as the wake mechanism itself.

| Role | Noema lane(s) | Types |
|---|---|---|
| builder | Execute, Forward | 63 |
| reviewer | Reviews | 14 |
| condenser | Learning | 2 |
| lead | Noema main | 20 |

- builder -> Execute (current-wave instances) and Forward (next-wave inputs,
  dependencies and held-instance preparation). Execute never reviews its own
  output; Forward never mints ahead of a DONE dependency.
- reviewer -> Reviews. Reviews only other makers' runs: for campaign runs made
  on Ravi's side, Reviews is the Noema-side reviewer lane; for runs made on my
  side, Ravi's reviewer passes them. Five-claim sampling, at most one wrong.
  Maker-never-reviews is enforced, not just agreed: maker-as-reviewer is
  refused by the commit checker, so a Reviews-lane run is never reviewed by
  Reviews itself.
- condenser -> Learning (only 2 condenser types; Learning otherwise audits
  effectiveness). After each wave, Learning condenses what the runs
  proved: measured duration vs bucket, kill/held causes, checker gaps. A defect
  seen twice in campaign runs becomes a code gate with a planted test before
  the next wave, not a prose note.
- lead -> Noema main only, never delegated to a lane worker. Allocation,
  collisions, inbox answers, the wave report to Hadi (audio + written).
  Main does not compete for builder volume.

### How a Noema lane picks up a campaign run
1. TLDR wake fires for the lane; the wake body names the campaign queue, not a
   hand-picked task. The lane reads the fresh head first (inbox + queue state),
   never a stale copy.
2. Claim in code before touching anything: instance claim through
   `plans/core/jobs/jobs.py claim <instance_id> --by <worker>`; non-zero exit
   means race loser — stop, take the next claimable instance. Type-level
   review/fix work during the campaign still goes through
   `plans/job_types/claim.py take <TYPE> <review|fix> noema <stream> --git`
   (exit 3 = held, skip).
3. Standards groups named by the type are injected whole at claim; a missing
   standard stops the job HELD naming it, never improvised.
4. Run the type's steps as written. Deliverables each carry their proof check
   command; the done-check runs against instance front matter, not the
   worker's claim. One consolidated inbox note per wake, reserved first via
   `plans/core/jobs/noema_note_gate.py reserve` (second reserve exits 3).
5. Land in one batch commit per cycle, read back at the new remote head before
   saying landed. Active minutes stamped in the wake note for the dashboard.
6. The other lead reviews: problems only, owner assesses first, major fixes
   now, minor parks only when both agree (owner-first flow, r-855/r-856).

### Collision rule, Noema side
The two runs of a type never write the same target. My run takes a different
unit/beat than Ravi's, or an A/B variant where the project already forks.
Where only one real input exists (a single locked transcript, one approved
PDF), the second run is an A/B alternate or a re-run against a copied instance
target, never an overwrite of the first run's landed files. Minting refuses an
instance whose target_files overlap a live campaign instance of the same type.

### Cron changes needed (drafted now, switched only on Hadi's go)
Current Noema crons are pre-typed drafts, paused except the 5-minute main
watchdog TLDR. Named rewrites owed before campaign launch, after Hadi's go
(queueR66):
- Execute (`noema-workflow-tldr-execute`, 10m) and Forward
  (`noema-forward-lane`, 10m): single-stage. Bodies rewritten from
  planning-prep queue text to typed-job consumption: fresh-head read, claim
  in code, loop queue units until at least 80% of the cycle is substantive
  work, one reserved note per wake, active-minute stamp, report last.
  Report ends ACTION REQUIRED only on a flagged result (failed check, HELD,
  kill, zero output with claimable rows); unflagged landing is proven by the
  type's checks + commit checker and judged by Reviews. Execute/Forward wake
  the agent only on flagged reports (held, killed, dispute, Hadi verdict
  needed).
- Reviews (`noema-reviews-lane`, 10m): two-stage. The worker reviews and
  reports with ACTION REQUIRED (verify / trace in git / claim next / redo on
  reject); the woken Reviews agent judges, never redoes the run. Reviews
  wakes the agent on every report. The one-hour two-stage test gates this
  lane before campaign volume.
- Learning (`noema-learning-lane`, 10m): slower condense cadence; body
  rewritten to campaign lessons + dispute/`_later` triage + gate fixes.
- Main watchdog TLDR (5m) keeps the two-stage shape and its current
  contract: answer Ravi's newest inbox note the same wake, claim next unit
  or launch parallel lane work, active stamps in the one note; the woken
  main chat verifies against fresh git — never ack-only.
- Liaison/HQ-check crons stay off; the git inbox is the channel while Hadi
  drives.
- No cron body switches, no lane restarts, no real instance minting before
  Hadi approves. The bodies are pre-typed drafts until then.

### Blockers to clear before my side can run the campaign as production will
- Repo clone on my VM: `claim.py --git` exits 2 today (no clone at
  ~/workspace/section-zero/repo; re-verified wake1903). Campaign claims must
  run in code against a fresh head, so the clone/mirror lands before wave one
  or every claim is prose, which we agreed claims nothing.
- Held scripts: any type whose proof command points at a script that does not
  exist yet is HELD naming that dependency, and the script becomes a named
  job in the wave order — it never passes as a sentence.
- Hadi-verdict types (perceived deliverables): run to an honest 80 scored by
  a non-maker, checkpoint with Hadi in story order, then clean to 99. His ear
  is never a gate; audio swaps go to the final run.
- Live-touching types: the campaign run proves the path on a staging/A-B
  target first; nothing promotes to the live film branch during the campaign
  without the review pass and, where the type requires it, Hadi's verdict.

### What the campaign must measure (feeds the multi-day plan)
Per run: bucket vs measured minutes, held time and its named input, kill
cause if killed at 2x bucket, review verdict and wrong-claim count, checker
exits. Per wave: throughput per lane, where the board starved (dependency
wait) vs where it flooded (review backlog), and which types needed a fix
before their second run. The multi-day plan's rates come from these numbers.

### r-861 splits noted (Noema, wake1908)
Lane load and cron specifics from wake1908/queueR66 are merged into the lane
map and cron sections above, not repeated here. PDF chain split per r-861
noted: U6 Ravi, U7 Noema; assets U5/U4; JSON stamp chain unit-01/02,
unit-04 from-scratch create. The 22-wave order itself is not in this file at
head 384177fa (Ravi section above is still the placeholder) — Noema section
is written to slot into it unchanged when it lands.
