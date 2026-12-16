# Catalog gap reviews (Hadi 2026-12-16 12:40, DESIGN_LOG D30)

Hadi: "every 10 graduated jobs you have to think whether you have to invent a new job based on the experiences that you have had … you can add at least one job. Or zero. You don't have to add a job. If the gap is visible then you add and fill the gap with the job."

- Trigger: every time the graduated count reaches a multiple of 10 (10, 20, 30, …). `core/jobs/pipeline.py` prints `CATALOG GAP REVIEW DUE (graduated=N)` at the top of PIPELINE.md until `plan/gap_reviews/GAP-<N>.md` exists.
- Who: both leads, each from their own side's graduated runs (production + test), lessons (`plan/LESSONS_BY_TYPE.md`), redo/kill rates and hand steps that no type covers.
- Output: `GAP-<N>.md` with each lead's read, the gaps found (each with run evidence: instance ids where work happened outside any type, or a type had to stretch), and the decision: 0 or more new types.
- A new type is ADDED TO THE LIST, never worked straight away: written by its owner, cross-reviewed under the convergence rule, accepted into ASSIGNMENT.md, then it joins NEXT-TO-TEST and earns its five stars like every other type.
- Zero is a valid answer when no gap is visible; the review is still written so the decision is on record.
