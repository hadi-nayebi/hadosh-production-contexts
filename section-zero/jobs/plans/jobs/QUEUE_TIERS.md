# Queue tiers — Section Zero build-now (Hadi 2026-12-11 20:07)

CONTINUOUS BUILD-NOW: while OBSERVE keeps growing context, workers apply
whatever existing context already supports as atomic ATOM jobs (one surgical
JSON/asset change per job). Slots are SHARED across tiers — never all on one
tier. Fill in tier order when a slot frees; keep ≥1 slot on T3 until B037–B039
are verified.

- **T0 SKEL** — beat unit in JSON + audio + caption on black, so the film
  expands now. Batches 4–6 beats, flexible, follow collection boundaries
  (Hadi 20:04, not a fixed 5). Branch `muse/sz-skeleton` (held; did not exist
  19:59 — the first SKEL job creates it; no SKEL claim before it has a head).
  Ravi checks by ear/phone and pushes live per batch.
- **T1 ATOM** — one surgical JSON/asset change per job, from context that
  already exists. One change, one commit, verifiable against the cut.
- **T2 RECIPE** — apply `plans/PLAN_READY_RECIPE.md` per beat
  (RECIPE-<row> jobs): CONDENSE → PLAN → EXECUTE → VERIFY for that beat.
  Source recipe is row 2668 (done-unreviewed 20:06, review 2669 in flight).
- **T3 VERTICAL PLAN/EXEC/VERIFY** — B036–B040 parity first (EXEC-B037
  running on `muse/sz-beat-B036-parity` @20f0e19), then B038/B039, then B040.
  One executor per parity branch. Never live without Ravi's phone+sound check.
- **T4 OBSERVE** — context passes (CLK/C/CODE/DOC/STYLE/CPT/AUD/ASSET/HAND),
  OBSERVE only, never scene JSON. Feeds T1/T2.

Row rule: next row = max(branch max, local max, queued claims) + 1.
Local max 2026-12-11 20:07 is **3111** (RECIPE-AUDIO rows in the 3xxx range
exist) — do NOT resume at 2670.

Owner rule: never claim `owner: noema` rows (B041–B048 are Noema's; 50/50
split NOEMA-5050-1906). Reviews of Noema's filed work are REVIEW-N rows,
ravi-owned, 1-in-3 sample.
