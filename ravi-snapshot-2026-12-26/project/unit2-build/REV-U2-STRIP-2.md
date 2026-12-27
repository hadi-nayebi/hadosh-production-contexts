# REV-U2-STRIP-2 — re-review of the socket fix and the re-review verdict fix

Reviewer: REV-U2-STRIP-2, Dec 25, 2026 03:12–03:17 EST. No Blender, no ffmpeg, no full CI; every test run one at a time under `render-slot/cpu.lock`, nice 15.

## Verdicts (per job, written as `review_verdicts`)

| Job | Verdict | One line |
|---|---|---|
| U2-STRIP-SOCKETS | **right way** | Kept source is read from image inputs only, a missing surviving source raises, and the fake now uses Blender's real socket order/names/types. |
| U2-STRIP-BYPASS | **shortcut (superseded)** | Its first-linked-input bypass was the REV-U2-STRIP defect; U2-STRIP-SOCKETS replaces it. |
| U2-FADES-C2-MEASURED | **right way** | Its only open item was the strip defect; the bypass + socket redos close it, and the rest was already right way (REV-U2-FADES-2). |
| JOBSDB-REREVIEW | **right way** | A later review supersedes an earlier copied verdict, disagreement with the latest covering review is refused, and "mixed …" buckets as mixed. |
| JOBSDB-VERDICT-PER-JOB | **right way** | Its three REV-U2-STRIP defects are closed by JOBSDB-REREVIEW; per-job verdicts and hand-edit protection stand. |

## Independent method check

- Blender's Mix node inputs are Factor, then the two Image inputs; Alpha Over is Fac (float), Image, Image. Selecting the picture source by image socket (name not Fac/Factor and type RGBA when reported) matches the node definitions, and bypassing a removed node by reconnecting its former input to its former outputs is Blender's own Delete with Reconnect operation. Sources: Blender Manual, Mix Node (https://docs.blender.org/manual/en/3.0/compositing/types/color/mix.html); Blender source, Alpha Over node declaration (https://projects.blender.org/archive/blender-archive/src/commit/97746129d5870beedc40e3c035c7982ce8a6bebc/source/blender/nodes/composite/nodes/node_composite_alpha_over.cc); Blender 4.3 Manual, Editing / Delete with Reconnect (https://docs.blender.org/manual/ar/4.3/interface/controls/nodes/editing.html).
- Code-review practice: a vote belongs to the revision reviewed; when a new patch set arrives, non-copied votes become outdated and the reviewer must re-review and renew the vote, so the latest review of the current revision is the verdict of record. Source: Gerrit Code Review, Review Labels / Sticky Votes (https://gerrit-documentation.storage.googleapis.com/Documentation/3.15.0/config-labels.html).

## 1. U2-STRIP-SOCKETS (`kit/fades.py`)

- `image_input` skips `Fac`/`Factor` and requires type `RGBA` when the socket reports a type; `kept_src` walks image inputs only, resolving chains of removed mixes.
- A removed mix that feeds a surviving node but has no surviving image source raises `ValueError` naming the mix and its surviving destination, before any compositor node is removed. Grade mixes stay; bypass/chain behaviour is unchanged.
- The selftest fake uses real MixRGB/AlphaOver order (Fac VALUE, Image RGBA, Image_001 RGBA) with FIX1 wiring (live layer → input 1, "Under the prints" → input 2), plus Fac-linked direct and grade layouts, a "Fac Value not wired into Composite" check, the no-surviving-source raise case, and an image-only graph walk.
- Rerun: `kit/selftest_fades.py` **PASS 42/42**. Reviewer probe on the new code: A/B/C all "kept image reaches Composite: True"; on the pre-fix copy `unit2-build/scratch/strip-sockets/fades-before.py`: case C False, Fac Value wired into Composite. Known-good passes, known-bad fails.
- Flag (no verdict change): the raise happens after extra view layers and Clear plate copies have already been removed, so the function is not atomic overall — only the compositor graph is untouched. A caller that catches the error and keeps using the scene would hold a half-stripped scene. The build path discards the scene on error, so this does not block; validate-before-mutate is the cleaner shape if this guard is ever reused on a scene that must survive the error.

## 2. JOBSDB-REREVIEW (`jobsdb.py`, commit 9d501ee)

- Reviews apply in verdict order: finished time first (started/created/registered fallbacks), register order for timeless reviews. A review overwrites only a verdict still exactly as an earlier-or-same review copied it (`verdict_copy`); hand edits and legacy verdicts with no copy record are never overwritten.
- `review_verdict_problems` now checks every covered job against its latest covering review, not only jobs whose `reviewed_by` is that review; a disagreement refuses the write with the resolution named. `_bucket` tests the `mixed` prefix before the shortcut/right words.
- REV-ROLES-FIX now carries explicit per-job verdicts: the three superseded jobs read "shortcut (superseded)" there, ROLES-FIX and DASH-FIX-STRIP-COUNTER "right way", summary "mixed: 2 right way, 3 shortcut (superseded)". Live register: `review_verdict_problems` = [], and an in-memory no-op copy changes 0 verdict/provenance fields.
- Rerun: `test_verdict_rereview.py` **18/18 PASS** on the new code; against `scratch/jobsdb-rereview/jobsdb-old.py` 10 checks FAIL (the job proof said 9; the rerun count is 10 — a proof-text slip, not a code fault). `test_verdict_per_job.py` **10/10 PASS**.
- Note on landing this review: U2-FADES-C2-MEASURED's shortcut verdict is a legacy copy with no `verdict_copy` record, so by design the copy step will not overwrite it and the disagreement check would refuse the write. This review therefore aligns that one verdict explicitly in the same atomic register update (verdict, `reviewed_by`, and `verdict_copy` set to this review), which is the resolution the error message itself names. The other covered verdicts supersede through the normal copy path.

## Register

- REV-U2-STRIP-2 done with `review_verdicts` as above and summary "mixed: 4 right way, 1 shortcut (superseded)".
- U2-STRIP-SOCKETS, U2-FADES-C2-MEASURED, JOBSDB-REREVIEW, JOBSDB-VERDICT-PER-JOB → done, right way.
- U2-STRIP-BYPASS → superseded by U2-STRIP-SOCKETS, shortcut (superseded).

## Not run

- No full `kit/ci.py` (Unit 1 render running). `kit/ci-last.json` is stale after the `fades.py` edits; run `python3 kit/ci.py` after the render, before the Unit 2 dump.
