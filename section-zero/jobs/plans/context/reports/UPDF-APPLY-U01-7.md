# UPDF-APPLY-U01-7 (row 7180) — B007 WORDS pulse peak

- DONE (JSON only): signal `pulse-words-b007` {pulse, at cue `say-words-b007`=25.485,
  amount 0.125, attack 0.08, release 0.35} added in b006-010.json (peak 25.565 =
  WORDS onset 25.585 − 20 ms); `b8-words` base scale keys
  [[25.590,1],[25.767,1.125],[26.017,1]] replaced by {base:1, add:[pulse-words-b007]}
  and `b8-words-shadow` 0.98 → {base:0.98, add:[pulse-words-b007]} in b001-005.json
  (target-file correction: the b8-words node lives in b001-005, signal/cue in
  b006-010; mirrors b8-numbers/pulse-numbers-b007).
- Base: no local copy of the landed 7176 files existed, so pristine was rebuilt from
  work/u04-staging by replaying row 7172 cues, row 7170 writing fold and row 7176
  computer/book/tray fold; result hash-equal to staging rem
  (b001-005 3169432ad867, b006-010 9af3b65ffb44) — the 7176 fold is included, not reverted.
- Queued once: `1797137766992-UPDF-APPLY-U01-7` (stage_writer enqueue --base-from
  pristine); spool b001-005 42da2030351c != base 3169432ad867, spool b006-010
  19b24486b93f != base 9af3b65ffb44. 0 GitHub calls, live untouched.
- CHECK sample 0.01 s (player smoothstep envelope): pristine peak 1.1249 at 25.77 s →
  root peak 1.1249 at 25.57 s sampled, exact peak 1.125 at 25.565 s (single maximum);
  numbers peak 26.185, gap 0.620 s exact (0.615 sampled) ≥ 0.5.
- CHECK validator --no-smooth: sorted-identical pristine vs root (5 errors / 37
  warnings both sides in this root copy), 0 new errors.
- Evidence: plans/jobs/UPDF-APPLY-U01-7/ (edit_pulse.py, check_pulse.py, check.txt,
  validator-7180-*.txt, fold replays).

## STATS
STATS new_items=0 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=2 plan_ready=no

## CLAIMS
1. WORDS pulse peak 25.565±0.01, single maximum, numbers ≥0.5 s later: src plans/jobs/UPDF-APPLY-U01-7/check.txt
2. Enqueued with spool != base on both files, bases = staging rem incl. 7176 fold: src stage queue entry 1797137766992-UPDF-APPLY-U01-7
3. Validator 0 new errors: src plans/jobs/UPDF-APPLY-U01-7/validator-7180-root.txt, validator-7180-pristine.txt
