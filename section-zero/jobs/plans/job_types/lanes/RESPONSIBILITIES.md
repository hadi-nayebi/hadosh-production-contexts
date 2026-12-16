# Who does what around a job (Hadi 2026-12-15 23:06)

Three layers, same on Ravi's and Noema's side. Each layer does only what needs its context.

| Layer | Who | Does | Never does |
|---|---|---|---|
| Lead | Ravi-main / Noema-main | plan, mint pending instances, cross-lead review (star gate), stars + ledger, owner fixes to types, inbox notes to the other lead, Hadi | execute lane jobs |
| Side-chat agent | Context, Teamwork, Reviews, Learning | OPS-LANE-RESPOND on every TLDR: verify against git, review the output (first, same-team review), decide accept / blocked / rerun, team-channel + HQ posts, route findings to owners | mint jobs, write lead inbox notes, record stars, message Hadi |
| Worker | the side chat's TLDR job (OPS-LANE-TLDR) | pick one pending instance, execute it exactly per its type, seal, commit the instance, TLDR + session log with `actions:` | post to team/HQ/inbox, review its own run, decide reruns or routing |

Every done job pairs automatically with a review: worker TLDR → side-chat review/decision → lead cross-review.
Any step a worker or agent finds itself doing that belongs to another layer is logged `SKIP`/`DECIDE` and becomes a problem line on the instruction that put it there.
