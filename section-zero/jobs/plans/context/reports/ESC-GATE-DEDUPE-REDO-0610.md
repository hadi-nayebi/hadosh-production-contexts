# ESC-GATE-DEDUPE-REDO-0610 (row 44851) — one planted rec-dedupe block

STATS: json_writes=0 gaps_closed=0 plan_ready=no; grep planted=1 def=1 pass_print=1 asserts=12; consumer --test exit0 one PASS line.

CLAIMS:
- (1) plans/context/hq_append.py:322 is the single 'GATE-REC-DEDUPE-0447 planted' header/block; the remaining second GATE sub-header comment (ex-line 331, at-field/bare-lane variants) was merged into that header and removed, keeping all 12 rec_dedupe_refusal asserts (dup and wrong-supersedes 'totally-unrelated' refused; superseding and exact prior id in re pass; other-lane, after-10m, non-rec, at-field/bare variants pass). Gate logic unchanged.
- (2) Exactly one 'def rec_dedupe_refusal' and one PASS print in the file.
consumer-check: python3 plans/context/hq_append.py --test
  hq_append --test PASS collision/own/duplicate/missing (learn0227-1214) + body-idempotence (ESC-HQ-IDEMPOTENT-0330) + adoption exact-id lane+time-refused/exact-rec-orch-pass (GATE-ADOPTION-ID-0416) + rec-dedupe dup-refused/superseding-pass (GATE-REC-DEDUPE-0447 learn0517-1214) exit0
