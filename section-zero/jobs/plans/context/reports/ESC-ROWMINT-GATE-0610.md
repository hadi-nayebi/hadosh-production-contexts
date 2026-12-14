# ESC-ROWMINT-GATE-0610 (row 44931) — rowmint fresh-head collision gate

STATS: json_writes=0 gaps_closed=0 plan_ready=no; planted cases=4 pass=4; consumer --test exit0.

CLAIMS:
- (1) plans/context/rowmint.py: explicit `--row N` that exists locally or in `--head-dir`/`ROWMINT_HEAD_DIR` (fresh-head jobs/ctx) under a different id is REFUSED exit 9 naming the holder, no file written; auto-pick uses max(local, fresh head)+buffer and repicks past any taken number; duplicate-id scan covers fresh head (exit 7). Prior behaviour had no --row/--head-dir and `--test` exited 2 (usage).
- (2) `--test` plants a fresh-head-only row 500 (OTHER-ROW, absent locally): explicit mint refused exit 9; absent row 501 mints; auto-pick repicks past fresh-head-only 502 to 503; fresh-head duplicate id refused exit 7.
consumer-check: python3 plans/context/rowmint.py --test
PASS planted-collision-refused exit=9 REFUSED row 500 already exists as OTHER-ROW; not minting NEW-ROW-1 over it
PASS absent-number-passes exit=0 out=501
PASS auto-repicks-past-fresh-head exit=0 out=503
PASS fresh-head-duplicate-id-refused exit=7
rowmint --test: PASS (exit 0)
