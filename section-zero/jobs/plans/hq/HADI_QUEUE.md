# HADI_QUEUE — one decision at a time (C306, R-153)

Hadi 2026-12-19 21:12: "I haven't seen the Unit 9 sketch yet what else
I need to approve." / "One at a time."

`hq/HADI_QUEUE.json` is the one record of what waits on Hadi.
`core/jobs/hadi_queue.py` is its only writer and its checker. Nothing
else queues for his approval behind the open item, shown or unshown.

## Protocol

1. Before presenting any approval, main runs
   `python3 core/jobs/hadi_queue.py line`.
   - If it names an open item, that item is the only one presented
     (re-shown with its artifact if he has not seen it) until he
     answers or it is withdrawn. No second item is presented.
   - If nothing is open, the next item is shown to Hadi first, then
     opened with the exact shown bytes pinned:
     `hadi_queue.py open <id> "<title>" "<choice in plain words>" <artifact-path>`
     (sha256 computed from the file, or `--sha256` for an artifact
     outside this tree; `--shown-at` when shown earlier). The writer
     refuses a second open item and an open item with no shown
     artifact (path + sha256 + shown_at), no named choice, or no
     opened_at.
2. When Hadi answers: `hadi_queue.py answer "<his answer>"` — the item
   moves to history with answered_at. Withdrawn instead:
   `hadi_queue.py withdraw "<reason>"`. Only then may the next item open.
3. Queue changes land on muse/sz-jobs in the same jobcommit as the
   message that presented/answered the item (`--files hq/HADI_QUEUE.json`),
   so the record and the presentation never drift apart.

## Readers

- **Dashboard HADI line** = verbatim output of
  `python3 core/jobs/hadi_queue.py line` — derived from the queue,
  never hand-written. `HADI: nothing waiting on Hadi (last answered: …)`
  or `HADI: 1 waiting -- <title> · choice: … · shown … · <path> sha256:…`.
- **Main / wakeup jobs**: same `line` output is the HADI item; at most
  one, by construction. `hadi_queue.py check` (exit 1 = refused, named)
  is the gate any job may run before quoting approval state.
- **Spec-gap audit (C306)**: IMPLEMENTED evidence is this queue +
  checker passing `check`/`--selftest` on muse/sz-jobs; a second open
  item or an unshown open item in fresh git regresses it.

Seeded 2026-12-19: nothing open. The U9 ness-ride sketch was shown
after the 21:12 ask and answered 21:26 with a correction (R-152,
shoulder-of-the-arrow camera), recorded as the last history item; its
pre-queue artifact path/hash were never recorded, which is the gap
this queue closes. The revised sketch opens here only when shown.
