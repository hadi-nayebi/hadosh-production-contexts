# Retroactive promote backup — 17:50 EST promote (U4-C2-PROMOTE-REDO)

The promote of `spec-c2/` over live `unit4-build/spec/` was executed at
17:50 EST Dec 26 2026 by U4-GEN-C2 following the old README plain-cp step,
with no live backup (REV-U4-C2-MERGE-PREP must-fix). This directory was
created retroactively by U4-C2-PROMOTE-REDO, after that promote:

- `live-spec/` — copy of current live `unit4-build/spec/` (post-promote;
  the pre-promote live spec is NOT recoverable from this directory).
- `spec-c2/` — copy of `work/u4-c2-merge-prep/spec-c2/` as promoted.
- `SHA256SUMS` — SHA-256 of every file here except itself; verify with
  `sha256sum -c SHA256SUMS` inside this directory.
- `identity-verify.log` — live JSON vs spec-c2 identity diff: 4 paths, all
  named DECISIONS-APPLIED bookkeeping (counts.pending, counts.spec,
  rows.NE-1.disposition, rows.NE-1.what), unallowed 0. Non-JSON
  TODO-FILL.tsv is live-owned and was not part of the JSON promote.

Do not re-promote from this backup; the C2 build runs on live spec.
Future promotes use `prep_c2.py --promote --backup <dated-dir>` (README).
