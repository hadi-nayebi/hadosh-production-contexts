# REV-U2-STRIP — review of the strip bypass, C2-measured, per-job verdicts, watchable headline

Reviewer: REV-U2-STRIP, Dec 25, 2026 ~02:53–03:08 EST. No Blender, no ffmpeg, no full CI; every test run one at a time under `render-slot/cpu.lock`, nice 15.

## Verdicts (per job, written as `review_verdicts`)

| Job | Verdict | One line |
|---|---|---|
| U2-STRIP-BYPASS | **shortcut** | Fixes the grade layout, but picks the "kept input" as the first linked input of any kind. A linked Fac now gets wired into Composite. The test fake does not use Blender's socket order. |
| U2-FADES-C2-MEASURED | **shortcut** (unchanged) | Its only open item was the strip defect, and that's still not right. Everything else in it stays right way (REV-U2-FADES-2). |
| JOBSDB-VERDICT-PER-JOB | **shortcut** | Copy-once works. But a re-review can never land its verdict, the mismatch goes unreported, and a "mixed: … shortcut" summary is refused. |
| HEADLINE-WATCHABLE | **right way** | Only watchable promises are shown; a test proves the internal promise is skipped; live headline reads the 3 AM preview. |

## 1. strip_old_dissolve bypass (kit/fades.py)

**Right in it**
- It bypasses instead of deleting: each removed mix hands a surviving source to every socket it fed, and chains of removed mixes resolve back.
- Grade mixes stay.
- On FIX1's real wiring it works. I read `unit2-ravi-v1/work/project/opening/dissolve.py`: `plate` (live layer) goes to `mix.inputs[1]`, `clean` ("Under the prints") to `mix.inputs[2]`, and Fac (`inputs[0]`) is keyed, not linked.
- `selftest_fades.py` 38/38 PASS (rerun).

**Defect (measured): `kept_src` doesn't know which socket carries the picture**
- It returns the first linked input that isn't a removed node, walking inputs in order. In Blender's MixRGB and AlphaOver nodes, input 0 is **Fac**.
- Probe `scratch/revstrip/probe_real_sockets.py` uses the real socket order (Fac, Image, Image) with FIX1's wiring:

| Case | New code | Old code |
|---|---|---|
| A: real layout, mix → Composite | kept image reaches Composite | reaches |
| B: real layout + grade mix | **reaches** (fixed) | lost |
| C: Fac linked from a Value node | **Value node wired into Composite**, kept image lost | reaches (old fallback) |

- So the fix trades one broken graph for another. Case C (a Fac driven by a Value or Time node instead of keyed) is a normal way to animate a compositor mix in a derived scene.
- Also, when no surviving source is found, the rewire is skipped silently. Only a direct Composite link gets the fallback, so a grade mix would be left with no image and no error.
- **The test can't catch this.** The fake node has 2 untyped inputs, with the kept layer in input 0, which is the Fac slot in Blender. The comment calls it "FIX1's real layout", but it isn't.
- **Impact today:** none on the build path (fresh scene; FIX1's Fac is unlinked). It's the same standard as REV-U2-FADES-2: a test that passes on a graph Blender would wire differently is not proof.
- **Right way (redo U2-STRIP-SOCKETS, 5 min):**
  - Read image inputs only (skip Fac/Factor).
  - Raise if no image source survives.
  - Make the fake use Blender's socket names and order, with FIX1 wiring plus the Fac-linked case.
  - Walk image sockets only.

## 2. jobsdb per-job verdicts

**Right in it**
- `review_verdicts {job: verdict}`, with copy once recorded in `verdict_copy`.
- A hand correction is never reverted, which was the real REV-U2-FADES bug.
- A review revising its own verdict follows through.
- A single verdict on a mixed review is refused.
- `test_verdict_per_job.py` passes (rerun); live save changes 0 verdicts (worker's diff); `jobsdb check` OK.

**Defects (measured)**
1. **A re-review can't land its verdict.** In the normal flow (R1 shortcut → redo → R2 right way), the job keeps R1's "shortcut" forever, and `review_verdict_problems` reports nothing.
   - Probe: `scratch/revstrip/probe_rereview.py`, both per-job and single: the result is "shortcut, problems []".
   - Live register, the same silent mismatch three times: REV-ROLES-FIX says right way, while SYS-DASH-SPLIT, DASH-FIX-RATE-WIP and DASH-FIX-ESTIMATE-RECUR read shortcut from REV-ROLES. Those three are superseded, so shortcut is the correct history there, but nothing records that the newer review chose to leave it.
   - Practice: the latest review of a revision is the verdict of record (Gerrit resets votes on a new patchset).
   - The old code had the same "never overwrite another review" behaviour. This job was meant to make verdicts trustworthy, and it leaves this hole unflagged.
2. **The check only looks at jobs whose `reviewed_by` is this review.** So any disagreement with an earlier review's verdict is invisible.
3. **`_bucket` reads "mixed: 1 right way, 3 shortcut" as shortcut**, because the shortcut test runs before the mixed test. The documented "mixed summary" is then refused. This review hit it while writing its own verdict and used "mixed (per job)" instead.
- **Right way (redo JOBSDB-REREVIEW, 8 min):**
  - A later review (by finish time) supersedes an earlier review's copied verdict; hand edits stay protected.
  - Flag any covered job that disagrees with its latest covering review.
  - Test the "mixed" prefix first.
  - Give REV-ROLES-FIX explicit per-job verdicts for the three superseded jobs.

## 3. Watchable headline (constraint_panel.headline)

- Order of choice: `deliverables.next_watchable`, then the earliest open `kind: promise` with `watchable: true`, then "none scheduled". Internal promises are never shown.
- `test_headline_watchable.py` 8/8 (rerun); the old logic picked "dashboard interval…".
- Live run: "next Unit 1 preview around 3 AM". `test_constraint.py` 21/21.
- Minor flag (no verdict change): a broken promises.json is hidden by a bare `except` and shows "none scheduled". Consider logging it to the drift strip.

## Register

- REV-U2-STRIP done with `review_verdicts` as above.
- HEADLINE-WATCHABLE done, right way. The three shortcut jobs stay code-done.
- New jobs:
  - **U2-STRIP-SOCKETS** (build, 5 min)
  - **JOBSDB-REREVIEW** (build/system, 8 min)
  - **REV-U2-STRIP-2** (review, 8 min, after both)
- U2-DISSOLVE now depends on REV-U2-STRIP-2.
- Until JOBSDB-REREVIEW lands, REV-U2-STRIP-2 must write the target jobs' verdicts directly, because a per-job copy can't supersede REV-U2-FADES-2's verdict on C2-MEASURED.
- `jobsdb check` OK, 440 jobs.

## Not run
- No full `kit/ci.py` or compare self-test (render running). `kit/ci-last.json` is stale after the fades.py edits; run `python3 kit/ci.py` after the Unit 1 render.
