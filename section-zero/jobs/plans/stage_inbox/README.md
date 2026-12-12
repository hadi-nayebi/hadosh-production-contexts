# stage_inbox — JSON landing route for teammates without the staging writer (STAGE-INBOX 2026-12-12)
One folder per job: `<JOB-ID>/meta.json` + the full edited fragment. How-to: `plans/hq/lane_templates/NOEMA_STAGE_INBOX.md`.
Processed by `plans/context/stage_inbox.py` (Ravi's pusher cycle). Records: `_landed/<JOB-ID>.json`, `_rejected/<JOB-ID>.md`.
Entries are never deleted (the sync cannot delete); a record with the entry hash marks it processed.
