# REV-DASH-V2: right-way review of DASH-CONSTRAINT and DASH-V2

Reviewer: review worker 756e13eb, Dec 25, 2026, about 02:20 EST. Read-only apart from this report and jobsdb.
Skills read: worker_review, worker_ops.

## Verdicts

| Job | Verdict | Why, in one line |
|---|---|---|
| DASH-CONSTRAINT | **shortcut** | WIP counts unstarted `scheduled` jobs as work in progress (Kanban: WIP = started, not finished), and the render rate uses a 20-frame window that swings ±70 min on the finish. |
| DASH-V2 | **shortcut** | The audit loop is the right shape, but ESTIMATE reads the same noisy 20-frame window with no hysteresis, so it orders false corrections to Hadi. Findings also carry no recurrence or root-cause tracking, which an internal audit requires. |

Both redos are small and targeted (about 10 min each). Everything else reviewed is the right way and stays.

## How the professions do it (independent research)

- **Production coordinator's daily report / hot sheet (VFX):**
  - Owns the tracking database as the single source of truth.
  - Runs dailies and follows up on notes.
  - Reports what moved, what slipped, and risks for tomorrow.
  - Leads with delivered, due, late and blocked shots, not headcount.
  - Sources: torchora.com VFX Production Coordinator spec (https://www.torchora.com/job-specification/vfx-production-coordinator); Stereo D coordinator posting, "nightly production updates", dailies, tracking (https://www.entertainmentcareers.net/jobseeker/jobdetails.asp?id=161654); PictureFlow tracker, "The show, this morning: delivered, due this week, late, open notes" (https://treatment.pictureflow.pro/apps/tracker).
- **Kanban WIP:**
  - WIP is "the number of work items started but not finished" (Kanban Guide, Vacanti & Coleman, quoted at https://learn.curiouspandas.dev/learn/agile/flow/).
  - Backlog and Ready are buffers, not WIP. Limits go on the in-progress columns (https://easykanb.app/blog/wip-limits-explained; https://blacklightagile.com/2026/08/06/limiting-wip-in-kanban/; https://pmlyceum.com/pmp/guide/agile/kanban/).
- **Internal process audit (ISO 19011 / ISO 9001 APG):**
  - Each finding is built from a criterion, evidence and a nonconformity.
  - The fix has three parts: a correction for the instance, cause analysis, and a corrective action that prevents recurrence.
  - Closure needs verified effectiveness, and recurring findings must be detected and escalated as systemic.
  - Sources: ISO 9001 Auditing Practices Group, "Nonconformity – review and closing" (https://committee.iso.org/files/live/sites/tc176/files/documents/ISO%209001%20Auditing%20Practices%20Group%20docs/Auditing%20General/APG-ReviewNonconformity2015.pdf); ISO 19011 follow-up guidance (https://trustedinstitute.com/concept/iso-27001-lead-auditor/managing-an-iso-iec-27001-audit-program/audit-follow-up-and-verification-of-corrective-actions/).

## What is the right way (keep)

1. **Constraint strip first** (constraint BUSY/IDLE, slot busy %, render frames/rate/ESTIMATE, WIP, last watchable). This is the coordinator's "what moved, what is at risk" report plus the Theory of Constraints focus. It is an addition only; no existing panel was removed or reshaped.
2. **Drift check as code.**
   - The pattern matches an internal audit: 15 rules = audit criteria; findings carry evidence; each finding becomes a binding "DO NOW … Done when …" order (corrective action with an effectiveness test).
   - The existing "last report's orders" check provides follow-up verification.
   - Each rule is proven on a known-good and a known-bad case. Rerun here: `test_drift.py` 15 rules / 30 cases ALL PASS, every order uses DO NOW; `test_constraint.py` 17/17 PASS.
   - A broken rule becomes a RULE-ERROR finding, so failures are never silent. That is right.
3. **Comprehensive ledger recheck** back to row 1 (Dec 22): stale rows (open, but all linked jobs finished) and debt rows (no job). This matches the coordinator's database-integrity duty.
4. **promises.json / chat_scan.py.**
   - Tracking Ravi's own promises and told estimates as items with a due time is exactly a coordinator's follow-up log.
   - chat_scan's created_at-first db query and its voice-note classification (presentation events starting "Voice note") are evidence-based.
5. **Cadence by runtime.**
   - It is measured: 71 deliveries, median 5.0 min, last runs 11–13 min.
   - It sets the interval so runtime is about 50–60% of it (20/40/80), as Hadi asked at 01:56.
   - It self-adjusts from the median of the last 8 runs.
   - It is the right way within Hadi's explicit formula. See flag F4 on where the lag really sits.
6. **Cron body diff.**
   - Hadi's rule texts are preserved word for word; only the three min-three phrases are replaced by his 01:55 approved wording, plus the idle times and the new sections.
   - Directive language holds.
   - The one-phone-screen rule stays: the test image is 1080×2019.
   - Cosmetic flaw: a doubled `;;` in step 10, already noted by DASH-V2. Fix at the next body edit.

## Shortcuts (redo)

### S1. Render rate / ESTIMATE window (DASH-CONSTRAINT and DASH-V2)
`constraint_panel.render_progress` and `drift_check.render_progress` both use the last 20 frame mtimes. Measured on the live render at about 02:18 (213 complete frames):

| Window | s/frame | Finish (EST) |
|---|---|---|
| last 20 | 8.48 | 04:55 |
| last 40 | 8.67 | 04:58 |
| last 60 | 9.05 | 05:06 |
| last 120 | 8.51 | 04:55 |
| whole run (212 intervals) | **8.47** | **04:54** |

- A rolling 20-frame rate has ranged from **6.11 to 9.89 s/frame** during this render.
- The 25-frame block means also swing with content: 6.84 s at frames 77–101, 9.42 s at frames 202–213.
- With about 1,140 frames left, a 20-frame window can move the finish by roughly ±70 min between two dashboards. The ESTIMATE rule (15-min slack) will then order Hadi corrections that are noise.
- Ravi's 02:12 correction to "~5:07" came from a 40-frame window (9.1 s/frame). The whole-run mean says about 04:54, 13 min earlier and within slack. No new correction is due, but the told time now leans late.

**Right way:**
- One shared function in constraint_panel, imported by drift_check, so the strip and the drift rule show one number.
- Point estimate = whole-run mean since the first complete frame (frames already done represent the content mix best; a 120-frame window agrees within 0.05 s).
- Show a range from the 10th–90th percentile of 60-frame window rates. Label it ESTIMATE.
- The ESTIMATE rule orders a correction to Hadi only when the whole-run finish differs from the told time by more than 15 min **on two consecutive runs** (hysteresis), never from a single window.
- Count "done" the same way in both: complete PNG over 1 kB. constraint_panel uses >0 bytes, drift_check >1 kB, so a non-empty placeholder would split the counts.

### S2. WIP definition (DASH-CONSTRAINT; it feeds drift WIP and MIN3)
- `constraint_panel.wip` counts `running` + `scheduled` in-focus jobs.
- Under Kanban, scheduled jobs whose dependencies are not done are backlog. Scheduled jobs whose dependencies are done are Ready, a buffer. Neither is WIP.
- Effect tonight: allowing U2 into focus read as "15 open vs cap 6". Ravi then marked 12 unstarted Unit 2 jobs `held` to quiet it. That misuses `held`, which means parked to a later unit turn, and it hides real backlog from the Ready view.
- **Right way:**
  - WIP = running + code-done-awaiting-review + waiting_blender_admission. These are started and unfinished; blocked items count, per Kanban.
  - Cap 6 applies to that set.
  - Ready (scheduled, dependencies done) is shown as its own count, and that is what the MIN3 refill pulls from.
  - Then restore the 12 Unit 2 jobs to `scheduled` (prev_status is recorded on each).
- Note: Hadi's 01:55 wording says "never more than WIP cap 6 open focus jobs". "Open" read as started-not-finished is the Kanban meaning. Ravi will confirm this is his intent when telling him; it is not a new rule.

### S3. Audit findings lack recurrence and cause (DASH-V2)
- `drift.json` is overwritten each run, and `drift-state.json` keeps only the unsure baseline.
- A finding that reappears run after run (e.g. LEDGER stale rows, FOCUS) is re-ordered identically, with no count, no age and no cause. ISO 19011 / APG requires telling systematic from one-off, a corrective action on the cause, and verified effectiveness.
- **Right way:**
  - Key each finding as rule + subject. Store first_seen, last_seen and run count in drift-state.json.
  - On the 2nd consecutive run, the order changes from "fix the instance" to "DO NOW: Ravi write the cause and the corrective action that stops <rule> recurring for <subject> into jobs.json (cause, fix fields). Done when the finding is absent on the next run."
  - The strip shows "repeat ×N" for recurring findings.
  - Close a finding only when it is absent on the run after its fix (effectiveness).

## Flags (not shortcuts; recorded for Ravi)

- **F1. FOCUS false positive.** drift_check flagged RENDER-S1 "running outside focus ['U1','U2']" while its unit is U1. DRIFT-FOCUS-BUG is already assigned to another worker, so I did not duplicate it.
- **F2. Headline is still not output.** The coordinator's report leads with deliverables: units locked of 14, frames rendered, next watchable item and its time. The strip has frames and the last watchable item, but no "units locked N/14" and no "next watchable at ~time". This is a compact addition Hadi has effectively asked for (PRO-SCORECARD, H129/H131). Add it when the strip is next touched; it is not a reshaping.
- **F3. VOICE rule and 300-character bodies.** chat_scan keeps `left(body,300)`, so an mp3 link at the end of a long reply is invisible to the regex. The rule then relies on the separate voice presentation event within 120 s. This is correct in today's store, but a reply whose voice note is delivered later than 120 s would read as missing. Measure the real gap distribution before tightening.
- **F4. Where the 11–13 min goes.** DASH-V2 measured the worker's own run as a median of 2.9 min (max 9.1). Most of the delay comes after the worker finishes, before the main agent delivers it. Raising the interval obeys Hadi's formula, but the root cause is the delivery queue, not dashboard work. Hadi's 02:11 proposal (split the dashboard into several role jobs at their own intervals) addresses that directly: smaller jobs finish sooner and each can deliver or stay silent on its own. Record delivery lag separately from work time in each run record.

## Redo jobs registered (scheduled, unit U1, ops)

- **DASH-FIX-RATE-WIP** (est 10): S1 shared whole-run-mean rate + percentile range + one done-count rule; S2 Kanban WIP definition + Ready count; restore the 12 Unit 2 jobs to scheduled; tests: known-good passes, old 20-frame swing and backlog-as-WIP fail.
- **DASH-FIX-ESTIMATE-RECUR** (est 10, depends on DASH-FIX-RATE-WIP): ESTIMATE hysteresis (2 consecutive runs, whole-run finish); finding recurrence keys, first_seen and count, escalation to a cause/corrective-action order on the 2nd run; tests for both.
- Re-review after both: REV-DASH-V2 reruns (or a new review lists both in `reviews`).

Lesson for the worker_ops skill (Ravi to add; this job changes no skill): *"A rate that drives a promise to Hadi is the whole-run mean with a percentile range, shared by every panel, and a correction is ordered only after two consecutive runs beyond the slack. WIP is started-but-unfinished work; backlog and Ready are counted separately, never parked as held."*
