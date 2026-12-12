---
id: N-651
beat: ALL
kind: DOC
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:16 EST"
branch: muse/sz-jobs
---
# N-651 DOC audit live-base register draft (read-only grep of JOB*.md in ravi-fix/, no project code run)

Method: 555 `JOB*.md` grepped for `live_base`, `^base:`, `^branch:`, known SHAs. Draft only — no live fetch in scope, so no SHA below is declared current; Ravi must confirm live head before any row is used. Distinct from N-649 stale census: this seeds the register N-649 found absent.

## CLAIMS (3, 0 duplicates)
1. **Seed register (4 rows, currency UNVERIFIED):** `sha | files_citing | status | superseded_by | verified_at | source` — `cc698c6 | 66 | unknown-current | ? | ? | JOB-nctx2-critique-v11.md:41,56 (3f47149→6e5eb84→cc698c6 in an hour; sole `^live_base:` frontmatter in corpus)`; `3f47149 | 19 | superseded-per-nctx2 | 6e5eb84? | ? | same`; `6e5eb84 | 4 | superseded-per-nctx2 | cc698c6? | ? | same`; `26a4efe | 2 | unknown (r-013 live per N-649) | ? | ? | JOB-r013-fix689 via N-649`. Conflict flag: 26a4efe-as-live vs cc698c6-as-later cannot both be ordered from these docs alone — register must record branch+timestamp per row, not SHA alone, or ordering stays ambiguous.
2. **Register cannot be backfilled from frontmatter:** `^live_base:` in 1/555 files, `^base:` in 43/555 (21× cc698c6, rest one-off blob/sha/arc pins), `^branch:` missing in 11, `branch: ?` in 23; branch split muse/sz-jobs 434 / muse/sz-noema-ctx 82 / muse/sz-noema-fix-b016-025 5. So 512/555 jobs pin no base at all — backfill would be fabrication; register applies prospectively, old jobs stay `live_base: unknown`.
3. **Proposed row rule for Ravi to ratify:** every new JOB doc adds `live_base: <sha|unknown>`, `live_branch:`, `base_verified_at:`; register (one file, append-only) gets a row on each live-head move: `sha, branch, moved_at, moved_by, supersedes, fragments_changed, expiry`. Gate: `live_base` ≠ register head for its fragment ⇒ STABLE/EVENTS auto-stale, plan_ready forced no (per JOB-nctx2-critique-v11.md:73). Until Ravi ratifies + confirms current head, this draft closes no gap. Reviewer ravi pending-review; never self-review; plan_ready no.

STATS: `N-651,ALL,DOC,18:15,18:16,1,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
