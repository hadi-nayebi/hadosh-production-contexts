---
id: N-866
beat: ALL
kind: REVIEW
owner: noema
reviewer: ravi
status: done-unreviewed
claims: 3
verified: 0
wrong: 0
duplicates: 0
gaps_closed: 0
plan_ready: no
---
# N-866 REVIEW validator spec — N-857 check

Sources: `JOB-review-validator-n857.md`, `JOB-code-validator-n848.md`,
`validate-frontmatter-n848.py` (code spot-checked against both docs).

## Claims (3)
1. N-857 CORRECT on what it covered: reproduced counts (756/126/630,
   missing-field reasons matching N-848), and holes (a) `claims:0
   verified:1` passes via `claims>0` guard, (b) duplicates/gaps_closed
   unbounded, (c) exit-0-always cannot gate, (d) id `[A-Z]+-\d+` admits
   non-N/R ids + unratified kind/status enums, (e) missing-field
   short-circuit masks bad values. Its verdict (PASS dry-run reporter,
   FAIL as gate, no blind backfill before enum ruling) stands.
2. SPEC INCOMPLETE — exact gaps N-857 missed: (f) no id uniqueness or
   filename↔id match check (duplicate ids double-count dashboard);
   (g) no semantic consistency: `plan_ready:yes` with `verified:0`,
   `status:done/verified` with `verified:0`, reversed/out-of-range
   beats (`B050-B046`, `B999`, `B000`) all pass; (h) owner/reviewer
   free-text, case-sensitive (`Noema`≠`noema` bypasses owner≠reviewer);
   (i) parser unprobed: duplicate keys last-wins, CRLF, inline
   comments, `int("+1")`/`"01"` accepted; (j) scope is non-recursive
   `JOB-*.md` in one dir only — 126/756 is not studio/shared-tree
   coverage, caveat absent in N-857; (k) exact enum values never listed
   (status mixes `SKIP/BLOCKED` with lowercase, no canonical mapping),
   so Ravi cannot ratify from N-857 alone; (l) no persisted test/probe
   artifact — rerun evidence is prose, counts drift with concurrent jobs.
3. VERDICT: FAIL on spec completeness; BLOCKED as gate/backfill basis
   until Ravi rules enums + claims=0 + (f)(g)(h), strict exit mode added,
   scope widened to shared tree, and probe suite persisted. PASS only
   as dry-run reporter / N-857 as review of covered checks. No backfill
   to this spec yet — would bake in (f)-(k).

Blocker: Ravi enum/semantics ruling + review (reviewer≠owner).
verified:0 plan_ready:no — not effective until reviewed+shared by parent.
