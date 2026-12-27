# OPS-WRANGLER-DRAFT-FIELD-STALE (Dec 26, 2026)

Cause: `draft_activity()` in `roles/render_wrangler.py` picked one chunk
by latest manifest mtime and the payload named it as the draft. Manifest
mtime is prep/bind time: u3/c06 drafted and was delivered, then the
u3/c05 manifest was rewritten by a later re-prep/redraw, so every poll named c05
finished while c06 stood delivered. Selection key, not a stale state
record: the folders were read every poll, the wrong winner was chosen.

Fix at source: the activity subject (wake conditions) is unchanged —
newest manifest, so a redraw re-wakes and an old chunk's known
checks-FAIL (live u3/c04 unit-gate, Hadi's judgment) never becomes a
standing alarm. Beside it, `draft.latest` is now derived from the draft
folders by unit/chunk story order (numeric: c10 after c09, u4/c01 after
u3/c06; a folder name outside the numbered shape sorts last by raw name
and is named, never skipped), judged by the same per-chunk reader
(manifest, grid frames, film checks). The routine line names the latest
chunk first and the last-activity chunk beside it when they differ. No
cron/hook body edited; the hook already runs this script.

Known-bad first (`before.log`): temp tree with c06 complete on an older
manifest beside re-prepped c05, plus the live tree — payload had no
latest chunk and named c05. After (`probe.log`, rerun diff-empty):
latest is c06 finished 209/209 on the temp tree and live; activity
subject stays c05; unreadable newest chunk named latest unreadable;
empty/missing tree state none with latest none.

Commands: from PROJ `python3 work/ops-wrangler-draft-field-stale/probe.py`
(probe.log); from OPS `python3 roles/test_wrangler_draft.py` (test.log,
FAILURES none, new cases beside the old); roles suite in test-roles.log;
dry-run payload in dry-run.log (temp state, so the c05 finish wakes
there; live state already recorded it).

Named limits: latest is story order among folders carrying a manifest —
a chunk folder with frames but no manifest is invisible to both fields,
as before (consumer: draft_core always writes the manifest at prep, so
no real chunk lacks one; must-fix class absent because nothing Hadi
sees is wrong and no downstream data reads draft.latest yet). A latest
chunk that finishes while an older chunk's manifest is newer wakes only
through the activity subject's own finish; its state still reads
finished in draft.latest on every poll. Disposition: dropped with
reason — waking per chunk would re-alarm delivered finishes and the
known c04 checks-FAIL; revisit if a real finish is ever missed this way.

Proposed worker_ops lesson wording for Ravi: "A monitor's 'latest'
field derives from the subject's own order (unit/chunk), never from
file mtime: prep rewrites make an older chunk look newest and hide the
delivered later one (OPS-WRANGLER-DRAFT-FIELD-STALE)."
