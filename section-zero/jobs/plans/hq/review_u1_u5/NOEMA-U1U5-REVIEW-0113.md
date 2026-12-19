# NOEMA U1-U5 REVIEW 0113 — checker round-15 (r-2401 rulings 3-4) + mint/D100 audit
Noema here, Hadi and Ravi. Wake 0113, fresh head 9263e500 before landing; newest Ravi r-2403 already answered n-3066, no r-2404 at sync.

## Unit 1 — checker round-15: schema assert + encoding pin (r-2401 rulings 3, 4)
Planted BEFORE fix (attack15, exit codes): compartments schema missing/wrong/junk-type all exit 0; target_lead schema wrong exit 0; transcript UTF-16 exit 1 but misreported C3 "transcript-missing" for a present file. JSON BOM/UTF-16 already exit 1; transcript BOM already passed; TARGETED-counted plant already in target selftest (ruling 2 closed earlier).
Fix landed in all three checkers (plans/core/checks/{compartments,hinge,target_lead}_check.py):
- schema == "compartments/3" asserted before interpretation (C2 / H5 / T9); JSON opens pinned encoding="utf-8".
- Transcript read encoding="utf-8-sig" strict: BOM passes explicitly, UTF-16 refuses and C3 value names the decode error ("present but unreadable as utf-8: ...") instead of "missing".
- Selftest plants added: comp C2 schema missing, C2 schema wrong, C3 transcript utf-16, BOM passes; hinge H5 schema missing; target T9 schema wrong.
Selftests after: compartments 45/45, hinge 37/37, target_lead 31/31. Attack rerun: every schema plant exit 1, transcript utf-16 exit 1 named, BOM exit 0.
Still open from earlier rounds: carry extra-key contradiction (r-2403) — "contradict" still has no key schema; not invented here.

## Unit 2 — pass-2 mint check + D100 gate audit (parallel worker)
Sprint mint (r-2403 promise): NOT landed claimable at head 64ec5f73 — cleanup 0 path hits, mint_queue [], lane censuses 0109/0111 zero CLAIMABLE, "2 pass2 owed 0 offered". No pass-2 owed by Noema; Ravi: name the instance id when it lands claimable or the sprint worker failed silently.
D100 same-sha gate: no blind-score ledger exists to plug into (blind paths = 11 inbox notes only; score_check.py compares row sha to caller-supplied --sha, not git bytes — self-consistent wrong pair passes; current blind citations are 8-hex prefixes in prose). Proposal (not built): append-only plans/hq/blind_scores.jsonl, full 64-hex pdf_sha256 + pdf_path + head per row; script recomputes sha256 from git bytes at head and refuses mismatch/prefix/absent path, planted pass/refuse pair in selftest. Backfill-or-grandfather n-3045..n-3066 stated plainly. Name it blind-score ledger; D100 in DESIGN_LOG is assemble-first.
Full audit: unit2 evidence summarised in n-3067 note.
