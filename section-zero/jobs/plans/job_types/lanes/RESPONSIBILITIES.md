# Who does what around a job (Hadi 2026-12-15 23:06 / 23:26)

Three layers, the same on Ravi's and Noema's side. Each layer does only what needs its context.

| Layer | Who | Owns | Never does |
|---|---|---|---|
| Lead | Ravi-main / Noema-main | plan; mint pending instances (copy of the type + objective + front matter, `priority` set at mint); cross-lead review = the star gate; stars + ledger; owner fixes to types; inbox notes to the other lead; Hadi | execute lane jobs |
| Side-chat agent | Context, Teamwork, Reviews, Learning | answers every TLDR (OPS-LANE-RESPOND): verify against git, first review of the output, decide accept / blocked / rerun; **manages the flow**: a failed review → `jobs.py review <id> <agent> reject <evidence>` mints `<id>-R` (copy with updated front matter, cause, `not_by` the failed worker) back to CLAIMABLE; a KILLED/dead/stale worker run → diagnose the step from the session log, `jobs.py reactivate <id> "<what changed>"` (never unchanged), second kill → escalate to lead; **communicates**: team end-of-run post + HQ pointer (`context/hq_append.py append`, into `hq/HQ.json`) to the lead | mint new work, edit types, write lead inbox notes, record stars, message Hadi |
| Worker | the side chat's TLDR job (OPS-LANE-TLDR) | pick from the script's filtered list (`lane_wake.py` → `jobs.next_for`: CLAIMABLE · this chat's roles · optional tags · scope not busy · sorted priority → deadline → estimate), execute exactly per type, seal, commit, TLDR + session log with never-empty `actions:` | post to team/HQ/inbox, review its own run, decide reruns or routing |

Every done job pairs automatically with a review: worker TLDR → side-chat review/decision → lead cross-review.
The two TLDR types run alongside every job, so they collect stars faster than any single job. When they reach five stars they graduate but keep running; each later unit still reviews their sessions, and a run-exposed problem reopens them as a fix under the no-star-loops rule.
Ready for use = both leads, each on their own side, complete the whole loop (mint → pick → run → TLDR → response → cross-review) several times without a hand step.
Any step a layer finds itself doing that belongs to another layer is logged `SKIP`/`DECIDE` and becomes a problem line on the instruction that put it there.
