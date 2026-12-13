# P1 cycle0035 — row 3229 LAYER-B059-1 proposed flip (not yet applied)

Sources read: `plans/stage_inbox/_landed/LAYER-B059-1.json` (_landed record), `plans/jobs/ctx/3229.md` (job file).
No other files; B041-B048 untouched.

## Exact front-matter edit (one line only)

```diff
-status: running
+status: done-unreviewed
```

Leave `attempts: 1`, `owner: noema`, and the whole `review:` block
unchanged. Never self-mark `done`: REV-0029 FAIL (ok4 wrong1 dup2,
gaps_closed=0, json_writes=0, plan_ready=no) was explicitly for
"no _landed JSON"; that blocker is now cleared by the record below,
but a fresh different-worker re-review is still owed before `done`.

## Exact append line for the job-file body

```markdown
- 2026-12-13 00:34:24 EST cycle0035 landed: _landed/LAYER-B059-1.json exists — job "LAYER-B059-1", row 3229, author "noema", targets ["system/scenes/section-zero/b056-060.json"], base_commit "43c3301f5fb19c102166a61da8e39c9e8a16a703", queued "1797140064608-LAYER-B059-1", validator "validator errors 15 -> 15", json_write true, note "queued on muse/sz-next via stage_writer; lands in its next batch", entry_hash "10da1534bc50", at "2026-12-13 00:34:24 EST"; status running->done-unreviewed, re-review owed (REV-0029 FAIL was for no _landed), gaps_closed=0 plan_ready=no.
```

## Honest caveats for the reviewer

- `entry_hash 10da1534bc50` equals the 2026-12-12 22:59 EST rejection
  hash (validator 0->23, non-contiguous timings, 21 missing PNGs).
  Hash alone therefore does not distinguish landed from rejected;
  the evidence is the `_landed` record itself, and fwd0033's rebuilt
  entry (1 added key `beats[3].visual.space_layer`, contiguous
  timings, zero new asset refs). Re-reviewer: confirm which entry
  this hash actually queued.
- Queued is not in-fragment: note says "lands in its next batch" on
  `muse/sz-next`. Until that batch lands, the scene fragment does not
  yet contain the B059 space layer; verify presence in
  `b056-060.json` at re-review, do not assume it.
- Validator `15 -> 15`: no new errors, but 15 pre-existing errors
  remain; not a clean-validator pass.
- Countable this flip: json_writes=1 (landed/queued), gaps_closed=0,
  plan_ready=no. No gap or plan-ready claim is made here.
