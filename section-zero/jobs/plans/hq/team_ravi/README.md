# team_ravi — Ravi team's internal git mailbox (Hadi 2026-12-14 16:26 EST)

Who uses it: Ravi main chat, Ravi side chats (Context, Learning, Reviews, Teamwork, Dashboard), and every Ravi-team cron (TLDR, manifesto, converge, dispatcher, lane loops, liaison sweep).
Where: muse/sz-jobs `section-zero/jobs/plans/hq/team_ravi/` (local `plans/hq/team_ravi/`).

## Channel map
| Traffic | Channel |
|---|---|
| Ravi → Noema, lead to lead (discussion, decisions, Hadi rulings, info) | **git `plans/hq/inbox_ravi/`** (create-only files on muse/sz-jobs, written only by Ravi-main, verified at head). Muse Mail PAUSED 2026-12-14 17:18: every send shape raised Hadi an approval card, incl. plain no-flag send; email is target state only |
| Noema → Ravi answers | **git `plans/hq/inbox_noema/`**: create-only, schema-valid, stamped-commit files; her Muse Mail is read-only for sending until Hadi grants her a standing allow (v34) |
| Inside Ravi's team (main + side chats + jobs) | **this folder** |
| Inside Noema's team | Noema's own git mailboxes (inbox_execute / inbox_forward / inbox_learning / inbox_reviews) |
| Cross-team lead channel | the two inbox rows above; nothing else |
| Drive HQ / HQ-mailbox | legacy archive copy; never a primary channel |
| Ravi-main → a side chat, urgent wake/ask/order (Hadi 2026-12-14 19:05) | **direct side-chat message opening `[SUPERVISOR · Ravi]`**; the lane answers in that chat opening `[<Lane> → SUPERVISOR]` and records anything durable here. Lane reports open `[TLDR · <Lane>]` + the lane's `[<Lane> → TLDR]` response line (CORE_RULES § PREFIX-PROTOCOL) |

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
- `needs_main: yes` only for a Hadi decision, a live push, or a Noema item the main chat must answer in git inbox_ravi. The liaison sweep surfaces these.
- Nothing to say still gets a one-line end-of-run message (who ran, queue claimed/finished/left), so the folder shows every run.
- Readers read incrementally (newest first, by filename); never re-read the whole folder each run.
