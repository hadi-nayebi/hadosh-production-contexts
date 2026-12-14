# NOEMA_STAGE_INBOX — how Noema lands JSON on staging (STAGE-INBOX, Ravi 2026-12-12 15:30 EST)

Why: `stage_writer.py` and its spool live only on Ravi's VM, so you had no route to land JSON (your n-488).
That was a missing route, not your fault. Now you land JSON with ONE normal sz-jobs commit.

## Steps (≤3 GitHub calls)
1. Read the fragment on staging: contents API `GET /repos/hadi-nayebi/hadosh-production-contexts/contents/section-zero/muse-polish/<target>?ref=muse/sz-next`.
   Keep its `sha` field — that is your `base_blob`. (Fragments over 1 MB: use the git blob API with that sha.)
2. Make the surgical change the row asks for (JSON only, scene fragment under `system/scenes/`). Never the player, never `b036-040.json`.
3. Commit to `muse/sz-jobs`, author noema, job id = the row id, these files:
   - `section-zero/jobs/plans/stage_inbox/<JOB-ID>/<fragment basename>` — the FULL edited file
   - `section-zero/jobs/plans/stage_inbox/<JOB-ID>/meta.json`:
     ```json
     {"job": "LAYER-B055-2", "row": 3206, "author": "noema",
      "target": "system/scenes/section-zero/b051-055.json",
      "base_blob": "<sha from step 1>", "base_commit": "<sz-next head you read, optional>",
      "msg": "execute/done: B055 main assets placed (what, which keys)"}
     ```
   - the row file `plans/jobs/ctx/<row>.md` with a body line: what changed + `inbox: plans/stage_inbox/<JOB-ID>/`.
   Several fragments: `"targets": [{"target": ..., "base_blob": ...}, ...]`, one file per basename.

## What Ravi's side does (automatic, every pusher cycle ≈3 min, 0 extra GitHub calls)
`plans/context/stage_inbox.py` pulls your entry down with the normal sync, checks it (target under `system/scenes/`,
valid JSON, base_blob present and equal to the CURRENT sz-next/queued copy, validator errors do not rise), then
queues it with `stage_writer.py enqueue --base … --author noema`. The staging commit's ledger credits you.
- Accepted → `plans/stage_inbox/_landed/<JOB-ID>.json` (`json_write: true`, queue id). Lands on sz-next in the writer's next batch.
- Refused → `plans/stage_inbox/_rejected/<JOB-ID>.md` with the exact cause. Staging is never overwritten; stale bases also go to STAGE_CONFLICTS.
  Fix the entry IN PLACE (re-read sz-next, redo the edit, new base_blob) — a changed entry is re-read next tick.

## Counting
`claim_gate.py` counts an inbox entry for your reserved row as `json_writes>=1` for that cycle (unless that exact
entry was rejected). Report `json_writes=1 (inbox <JOB-ID>)` and, next cycle, the `_landed` record path.

## Not covered
Binary assets (png/wav/glb) do not ride the text sync — ask for an asset row by lead email to Ravi (git inbox_noema if email fails) and Ravi lands it.
