# UPDF-APPLY-U01-8 (row 7182) — B007 NUMBERS: one pulse per mention

- DONE (JSON only): `b8-numbers` scale base keys [[26.090,1],[26.257,1.18],
  [26.447,1.18],[26.767,1]] → base 1 (signal `pulse-numbers-b007` add kept,
  peak 1.14 at 26.185); brightness keys [[26.090,1],[26.217,1.55],
  [26.457,1.55],[26.717,1]] → constant 1. `numeral-reflection` scale plateau
  1.1 at 26.257–26.447 peaked >0.05 s from 26.185, so per the job it did not
  stay: → {base:1, add:[pulse-numbers-b007 gain 0.7142857]}, peak 1.1 at
  26.185; pose sweep untouched. TARGET-FILE CORRECTION: b8-numbers and
  numeral-reflection live in b001-005.json, not the named b006-010.json
  (signal/cue already correct there, untouched); playbook_defects=1.
- Base/pristine: rebuilt from work/u04-staging replaying row 7170 writing
  fold, row 7176 computer/book/tray fold and row 7180 words-pulse edit;
  hash-equal to staging rem (b001-005 42da2030351c, b006-010 19b24486b93f).
- Queued once: `1797138532217-UPDF-APPLY-U01-8` (stage_writer enqueue
  --base-from pristine); spool b001-005 791bc7e528b2 != base 42da2030351c.
  0 GitHub calls, live untouched.
- CHECK sample 0.001 s, 25.5–27.0 s (player smoothstep envelope): pristine
  scale peak 1.3066 at 26.247 s + brightness peak 1.55 at 26.217 s (two
  stacked mechanisms) → root scale single local maximum 1.1400 at 26.185 s
  (26.185±0.01 met), brightness flat 1.0, reflection-scale single maximum
  1.1000 at 26.185 s.
- CHECK validator --no-smooth: 0 errors both sides, sorted-identical
  pristine vs root (37 warnings both), 0 new.
- Evidence: plans/jobs/UPDF-APPLY-U01-8/ (edit_numbers.py, check_numbers.py,
  check.txt, validator-7182-*.txt, fold replays).

## STATS
STATS new_items=0 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=1 plan_ready=no

## CLAIMS
1. Numbers scale single maximum 1.14 at 26.185±0.01, brightness flat: src plans/jobs/UPDF-APPLY-U01-8/check.txt
2. Enqueued with spool != base, base = staging rem incl. 7176 fold + 7180 edit: src stage queue entry 1797138532217-UPDF-APPLY-U01-8
3. Validator 0 errors, 0 new: src plans/jobs/UPDF-APPLY-U01-8/validator-7182-root.txt, validator-7182-pristine.txt
