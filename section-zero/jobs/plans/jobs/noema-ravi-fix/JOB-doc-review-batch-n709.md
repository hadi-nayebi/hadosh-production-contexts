---
id: N-709
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-709 DOC Ravi review queue — oldest unreviewed, one-pass batching

Read-only grep of `JOB*.md` in this directory only; no project code run,
no JSON/STATS writes, never self-review (reviewer: ravi).
Snapshot: 609 `JOB*.md`; 565 `status: done-unreviewed` + 7
`done-partial-unreviewed`; 0 clean `plan_ready: yes` (354 plain
`plan_ready: no`, rest annotated/absent). Distinct from N-696
(`JOB-doc-ravi-triage-n696.md`, severity order): this is age order +
how to clear the queue in one pass per batch, not per file.

## Oldest unreviewed (by mtime, head of queue)

| Order | File | id / beat |
|---|---|---|
| 1-4 | `JOB-ctx-w-b005.md` … `JOB-ctx-w-b008.md` | N-109…N-112 / B005…B008 |
| 5 | `JOB-r021-r022-schema-claim.md` | N-113 / ALL |
| 6-14 | `JOB-ctx-w-b050.md`, `b051`, `b052`, `b053`, `b057`, `b060`, `b064`, `b065`, `b067` | N-114…N-131 / B050…B067 |
| 15+ | `JOB-ctx-code-b051.md` (N-135/B051), then CODE B050/B053/B054/B056/B057… interleaved with `JOB-review-b049-057-w.md` | CODE mirrors of the same beats |

Queue shape: filename prefixes among unreviewed — `JOB-ctx-w-*` 222,
`JOB-ctx-code-*` 129, `JOB-doc-*` 164. Frontmatter `kind:` present on
only 234/565 unreviewed (DOC 110, W 107, CODE 17); 331 unreviewed lack
`kind:` entirely, and 133 carry `beat: ALL`.

## Claims (max 3, 0 duplicates)

1. **Age order and beat order coincide at the head, so oldest-first
   review is also a contiguous-beat review — no cherry-picking needed.**
   The 14 oldest unreviewed are N-109…N-131 covering B005–B008 then
   B050–B067 (`JOB-ctx-w-b005.md`…`JOB-ctx-w-b067.md`, table above),
   immediately followed by CODE jobs for the same B050s beats
   (`JOB-ctx-code-b051.md` N-135 onward). Ravi can verdict B005–B008
   and B050–B067 as two beat-blocks, W+CODE together, instead of
   opening 565 files in spawn order.
2. **Per-file review is arithmetically impossible; batch verdicts with
   a signed exception list are the only one-pass option.** 565
   unreviewed vs 29 `done` in the whole directory, and 331/565 lack
   `kind:` so they cannot even be routed by frontmatter. A batch
   verdict (accept / reject-as-duplicate / reject-no-primary-source)
   applied to a named file list, with Ravi signing only the exceptions
   he pulls out, clears a batch in one decision; requiring an
   individual signed review per file guarantees the queue grows faster
   than it drains, as N-696 claim 3 already flagged for DOC.
3. **`beat: ALL` DOC (133 unreviewed) should be reviewed last and
   mostly in bulk-reject, because they cannot close a beat gap.**
   Beat-scoped W/CODE jobs at least map to a fragment Ravi can check;
   ALL/DOC jobs (`JOB-doc-*.md`, 164 unreviewed) restate queue state.
   Reviewing them before the beat blocks spends Ravi's pass on meta
   while B005–B067 primary claims stay unverified. Exception: DOC
   items N-696 ranks 1–9 (hard-fail/integration) jump the queue by
   severity — age order governs the rest.

## Batching proposal (one Ravi pass per batch, in this order)

| Batch | Contents (named list generated at review time) | Verdict form |
|---|---|---|
| 0 | N-696 top-10 hard-fail/integration items | Individual rulings (severity overrides age) |
| 1 | Oldest W+CODE pairs B005–B008 (N-109…N-112 + CODE mirrors) | Per-beat verdict; W claim checked against CODE same beat |
| 2 | W+CODE B049–B068 block (N-114…N-131 W, N-135+ CODE, `JOB-review-b049-057-w.md`) | Per-beat verdict; one signed sheet for the block |
| 3 | Remaining `JOB-ctx-w-*` / `JOB-ctx-code-*` by beat decade (B001–B035, B036–B070, B071–B111) | Batch accept/reject + exception list |
| 4 | 331 no-`kind:` unreviewed | Bulk: reject-unroutable unless cited by a Batch 1–3 job; no individual reads |
| 5 | `JOB-doc-*` / `beat: ALL` remainder | Bulk-reject as meta except items Ravi explicitly pulls; stop spawning DOC until Batches 1–2 signed |

Rules for every batch: reviewer ≠ owner (Ravi signs, Noema never
self-reviews); verdict sheet lists every filename in the batch so
clearance is auditable; `plan_ready` flips only on Ravi's signature,
never on batch creation; duplicates found inside a batch are counted
on the sheet, not re-spawned as new jobs.

Blocker: none for Ravi to start Batch 0/1 — files are named above.
Blocker for Noema: cannot clear own queue; spawning more DOC before
Batch 1–2 are signed repeats the decay N-696/N-694 named.
