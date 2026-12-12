---
id: N-710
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

# N-710 DOC primary package inventory

Scope: read-only grep of `JOB*.md` in this directory only; no project code run. Snapshot: 610 JOB files; frontmatter status 566 done-unreviewed, 29 done, 7 done-partial-unreviewed, 3 done-partial, 2 pending, 2 `?`, 1 blocked. Early `assets-intake/oned/`-absent records are superseded by later present records and are not counted as current holes. Never self-review; reviewer ravi.

## Claims (max 3)

1. **Present packages are only `oned/`, `glaze/`, `computer/`, with bounded coverage:** oned = film B001–B020 only; glaze = documented window B021–B037 (checkpoint ceiling Beat 37); computer = own Beats 45–76, film-mapped B049–B086. Sources: `JOB-doc-primary-map-n607.md` claims 1–3; `JOB-doc-source-inventory-n408.md` claim 2 (`assets-intake/` holds only computer/glaze/oned); `JOB-ctx-w-b097-n590.md`, `JOB-ctx-w-b098-n591.md`, `JOB-ctx-w-b105-n598.md` (same only-three statement in late rechecks).

2. **Absent packages leave two holes:** B038–B048 needs `flower/` (B039–B043) and `workshop/`/`pair/` (B043–B048); B087–B111 needs `comment/` (B087–B089), `grounded/` voice80–93, `five/`, `continuity/`, and `overlay/` (B091) — all recorded absent/unsynced, and glaze/computer are wrong-package substitutes there. Sources: `JOB-doc-primary-absent-n702.md` claims 1–2; `JOB-ctx-w-b042-n537.md`, `JOB-ctx-w-b046-n541.md`, `JOB-ctx-w-b088-n581.md`, `JOB-ctx-w-b091-n584.md`, `JOB-ctx-w-b098-n591.md`, `JOB-ctx-w-b106-n599.md`.

3. **Still BLOCKED/SKIP per job docs:** frontmatter has exactly 1 `status: blocked` — B088 (`JOB-ctx-w-b088-n285.md`, comment/ + review/spec.json absent; confirmed `JOB-doc-pending-blocked-n701.md`). SKIP is encoded in titles, not status: title-SKIP/BLOCKED beats are B042, B044–B048, B070, B088–B094, B096–B111 (latest rechecks N-537, N-541, N-563, N-581–N-584, N-586, N-589–N-594, N-596, N-597, N-601, N-603, N-604; census `JOB-doc-skip-census-n606.md`). B039–B041, B043, B095 are not title-SKIP but sit in the absent/partial-primary holes in claim 2 — not counted as SKIP here. Phantom/no-primary B069/B070, B110/B111 must stay SKIP, not be filled from secondary text (`JOB-doc-primary-absent-n702.md` claim 3).

Blocker: sync flower/workshop/pair + comment/grounded/five/continuity/overlay (or Ravi primary citations) before PLAN for affected beats; until then plan_ready=no, gaps_closed=0.
