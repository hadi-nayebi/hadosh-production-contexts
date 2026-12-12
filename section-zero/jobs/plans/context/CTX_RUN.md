# CTX_RUN.md — living instructions for the Context work run (sz-ctx-hourly-review)

Hadi 2026-12-12 14:59: "You have to continue to improve your instructions as much as possible, as frequent as possible."
This file is the part of the Context run's instructions that every run edits. The saved job body points here; read it right after SYNC FIRST and follow it. It wins over the job body where they differ, except the job body's safety lines (never touch scene JSON/fragments/assets/live, never edit the cite gate or baseline to pass, GitHub budget, Hadi's words).

## Every run improves this file (mandatory, not optional)
1. **Verify first.** Read the IMPROVEMENT LEDGER below. For each entry whose Check time has passed and verdict is still open: measure the signal from files, write EFFECTIVE or NOT EFFECTIVE with the number. NOT EFFECTIVE → revert the change or replace it this run; never leave it standing.
2. **Improve at least one thing, from what this run's work hit.** Look at what slowed, broke, confused or wasted time in this run (a worker that went off target, a picked row that was not closable, a check that let a bad line through, a step nobody uses, a unit-PDF item no one is moving). Change the instruction or, better, the code check that would have prevented it. Prefer: a code check (tested with a planted bad case) > a sharper instruction > deleting a dead instruction. Deleting a line that no longer earns its place counts as an improvement.
3. **Log it** as a new ledger row: time · what was wrong (evidence) · what changed (file:line) · signal · Check by <time ≤2 runs away> · verdict open.
4. Keep this file short: when adding a rule, delete or merge one that the ledger shows is dead or covered by a code check.
5. Report it in the chat report as one line: `🔧 Improved: <change> · verified last: <N effective / M not>`.
6. A change that Noema's or another lane's instructions also need goes to them the same run (Noema: Drive HQ order naming the file; lanes: HQ.json lesson).

## Current rules (each earns its place in the ledger)
- Unit 1 storyboard work first (fresh panel check by a non-builder, one clock, B001–B008 anchoring, P12 panel facts), then gaps nearest the film, then reviews.
- Mint rows with context/rowmint.py (max+10 gate; CTXREV-1443), never max+1.
- Every gap closure cites an existing outside file; jobcommit's cite gate refuses the rest (row 7018).
- Pick work from context/COMPLETENESS.json when <20 min old; re-measure at run end with `completeness.py --json --no-png --no-hub` (full run 158 s, PNG draw most of it; CTXREV-1517).
- Before quoting a unit score, run context/consolidation_check.py: pending/running evidence for an existing file, or a cited fresh_check with no canonical copy at unit root, is stale (CTXREV-1543/1613, L-299/L-309).
- Pick gap work from counted lines, never front-matter gaps_open (stale hand counter): `completeness.py --gaps B010 B011` prints counted lines and exits 1 naming stale fm; fix fm to counted value in the same commit (CTXREV-1743).

## IMPROVEMENT LEDGER
| time | wrong (evidence) | change (file) | signal | Check by | verdict |
|---|---|---|---|---|---|
| 14:16 | invented/missing/sibling-only cites regrew after 7 written lessons | citegate.py in jobcommit.py (row 7018) | 0 new defects landed after 14:30 | 16:00 | EFFECTIVE 16:18 (grep src: src/ context/*.md = 5 meta lines, 0 real cites) |
| 14:51 | max+1 mints 7074–7077 overwritten by Noema/Teamwork | context/rowmint.py max+10 + playbooks/CTX.md | 0 mint overwrites in next 5 Context mints | 17:00 | EFFECTIVE 17:19 (mints 8038/8055/8072/8089 readback ok, 0 overwrites; >5 mints since 14:51) |
| 15:02 | instructions improved only when Hadi asked; step 3 was optional (≤3) | this file + job body: every run must verify + improve ≥1 | every run's report has a 🔧 line and a new ledger row | 16:00 | EFFECTIVE 16:18 (15:25/15:52/16:13 runs each 🔧 + ledger row) |
| 15:22 | completeness.py full run 158 s blocked work-picking; PNG draw + hub rebuild not needed to pick rows | completeness.py --no-png flag + rule above (CTX_RUN.md) | next run picks from JSON <20 min old, end re-measure <90 s | 17:30 | EFFECTIVE 17:52 (picked from COMPLETENESS.json gen 17:43, 1 min old; end re-measure --no-png --no-hub 37 s) |
| 15:52 | consolidation v7 evidence said fresh_check_v7.md pending 12 min after the check landed in comic_test/v7 (L-299 again, prose rule failed) | context/consolidation_check.py (exit 1 on current file: 2 stale lines; clean planted case exit 0) + rule above | next unit score quoted only after check exit 0 or stale lines named | 17:30 | EFFECTIVE 17:52 (consolidation_check exit 0 v9 run before quoting 99% this run) |
| 16:18 | fresh_check buried in comic_test/v7 twice (v7 15:40, v7c 16:14) + v7b cited with no canonical copy; prose canonical rule failed | consolidation_check.py canonical+running gates (planted exit 1, real exit 1 naming 1 stale line) + canonical v7b/v7c summaries, L-309 | next fresh_check cited in consolidation has canonical copy; check exit 0 once builder updates evidence | 17:30 | EFFECTIVE 17:52 (fresh_check_v9.md canonical at unit root, check exit 0) |
| 16:47 | consolidation_check compared check version to PDF version: v8 legitimately citing v7-series checks flagged 6 duplicate defects, hiding 1 real stale-evidence defect | context/consolidation_check.py: flag only when evidence never cites newest existing fresh_check + dedupe (planted clean exit0, stale exit1; real 6->4 real defects) | next run: defects = only buried/superseded, 0 version-axis false positives | 18:00 | open |
| 17:19 | consolidation_check flagged comic item citing fresh_check_v7k as superseded while fresh_check item correctly cited v9; historical provenance cite read as stale score evidence, exit 1 on a 99% unit | context/consolidation_check.py: superseded rule scoped to fresh_check item only (planted stale exit1, clean exit0, real exit0) | next unit version: check exit 0 with historical cites, exit 1 only on stale fresh_check item | 18:30 | open |
| 17:52 | fm gaps_open disagreed with counted gaps on every picked beat (B010 fm2/counted7, B011 fm1/4, B012 fm9/6, B007 fm1/0, B009 fm3/1); picking/targeting from fm under-closes | context/completeness.py --gaps mode (counted lines + STALE fm, exit1; clean exit0) + rule above; fm fixed B007/B009/B010/B011 same commit | next run picks via --gaps, 0 picked beats with stale fm after commit | 19:00 | open |
