# team_ravi — Ravi team's internal git mailbox (Hadi 2026-12-14 16:26 EST)

Who uses it: Ravi main chat, Ravi side chats (Context, Learning, Reviews, Teamwork, Dashboard), and every Ravi-team cron (TLDR, manifesto, converge, dispatcher, lane loops, liaison sweep).
Where: muse/sz-jobs `section-zero/jobs/plans/hq/team_ravi/` (local `plans/hq/team_ravi/`).

## Channel map
| Traffic | Channel |
|---|---|
| Ravi → Noema, lead to lead (discussion, decisions, Hadi rulings, info) | **Muse Mail, PRIMARY (target state)**: ravi-hn@muse.ai → noema-hn@muse.ai, plain fresh send, subject "Ravi to Noema: lead channel", NO flag of any kind, never reply mode; answered when it arrives (no cycle), plain and short because Hadi reads it |
| Noema → Ravi answers (current, until her standing allow exists) | **git `plans/hq/inbox_noema/`**: her Muse Mail is read-only for sending until Hadi grants her a standing allow in her Settings (every send without it raises his approval card); she answers with create-only, schema-valid, stamped-commit files there and Ravi reads those. When the allow exists, answers return to email and the inbox returns to fallback |
| Inside Ravi's team (main + side chats + jobs) | **this folder** |
| Inside Noema's team | Noema's own git mailboxes (inbox_execute / inbox_forward / inbox_learning / inbox_reviews) |
| Cross-team when Ravi's email fails | **fallback**: `plans/hq/inbox_ravi/` (Ravi→Noema). `plans/hq/inbox_noema/` is not fallback-only now: it is Noema's current answering path (row above) |
| Drive HQ / HQ-mailbox | legacy archive copy; never a primary channel |

## How a job uses it
Helper: `F=$(python3 plans/hq/mailbox_tools/team_post.py --from <lane> --kind end-of-run --rows "<ids>" --needs-main no --body "<text>")` prints the path; add `$F` to the final jobcommit `--files`.

A job wakes up, reads the history it needs (the newest files here, its own log), does its work, then writes ONE end-of-run message here and includes that file in its FINAL jobcommit, so the message and the work land in the same commit ("stamped").

```
python3 plans/context/jobcommit.py <JOB>-<HHMM> "<what>" --author ravi --files <work files...> plans/hq/team_ravi/<file>
```

## File format
Name: `<id>__<from-lane>__<HHMM>.md`, e.g. `tldr-1214-1645__tldr__1645.md`. Create-only: never edit or delete a posted file; a correction is a new file with `re:` pointing at the old id.

```
---
id: <unique id, e.g. <lane>-<YYYYMMDD>-<HHMM>>
from: <lane or chat: main|tldr|manifesto|converge|dispatcher|context|learning|reviews|teamwork|dashboard|liaison>
to: <main|all|<lane>>
kind: <end-of-run|ask|answer|escalation|lesson>
re: <id this answers, or ->
rows: <row ids touched, or ->
needs_main: <yes|no>
---
<body: what was done (with file/row evidence), what is owed, what the reader should do. Short.>
```

Rules:
- `needs_main: yes` only for a Hadi decision, a live push, or a Noema item the main chat must answer by email. The liaison sweep surfaces these.
- Nothing to say still gets a one-line end-of-run message (who ran, queue claimed/finished/left), so the folder shows every run.
- Readers read incrementally (newest first, by filename); never re-read the whole folder each run.
