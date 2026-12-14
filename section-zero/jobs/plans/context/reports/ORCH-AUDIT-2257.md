# ORCH-AUDIT-2257 report (2026-12-13 23:10 EST)

Hadi 22:57: side chats audit Ravi's orchestration; every repeated mistake gets a deterministic gate.

## Gates (planted tests)
- M-01 pdfscore.py: PDFSCORE-TEST PASS (bad: fresh FAIL with consolidation claiming done, fresh PASS on older PDF sha, unstamped, no narration; good: stamped+narrated+fresh PASS same sha → real-99; gate refuses 'U04 v7 real-99', 'Unit 6 is at 99', 'U5 v6 100%')
- M-02 numbers_gate.py: NUMBERS-GATE-TEST PASS (bad: 'waiting-review 175', 'backlog 166→159', stale NUMBERS; good: 'backlog 166→145' vs 145)
- M-03 claim_gate.gate_consumer: CONSUMER-GATE-TEST PASS; wired into jobcommit.py (exit 12). Live planted scratch row FIX-PLANT-CONSUMER-2257 (consumer overflow, report tested dispatcher view) → REFUSED exit 12, scratch files removed.
- M-04 strategy.py unclaimed_deadlines → ESC-UNCLAIMED action: STRATEGY-TEST PASS

consumer-check: python3 plans/context/numbers_gate.py (run on RAVI_MISTAKES.md, whose instance text quotes the old wrong claims → correctly refused)
NUMBERS-GATE REFUSED: U04 claimed "real-99" but pdfscore says stamped score 85.0 fresh stale (other PDF) ()
NUMBERS-GATE REFUSED: U05 claimed "100" but pdfscore says held≤79 score 79.0 fresh unverified (no fresh_status json with sha) (visuals not stamped → cap 79)

## Live numbers (NUMBERS.json)
t 2026-12-13 23:01 backlog 125 oldest_h 3.6 mode SURGE esc_unclaimed 21
pdf {'U01': (100.0, 'approved'), 'U02': (100.0, 'approved'), 'U03': (100.0, 'approved'), 'U04': (99.0, 'real-99'), 'U05': (79.0, 'held≤79'), 'U06': (79.0, 'held≤79'), 'U07': (79.0, 'held≤79'), 'U08': (79.0, 'held≤79'), 'U09': (79.0, 'held≤79'), 'U10': (75.8, 'held≤79'), 'U11': (72.0, 'held≤79'), 'U12': (66.0, 'held≤79'), 'U13': (66.0, 'held≤79'), 'U14': (66.0, 'held≤79')}

## Crons (cron_update full body → readback, schedule/timeout/delivery unchanged)
- sz-reviews-git-memory: 🔍 ORCHESTRATION AUDIT primary block first; report ≤7 lines with 🔍 line; strategy rec quotes NUMBERS.json; PDF scores via pdfscore.py (30m, 3600 s, Reviews chat)
- sz-teamwork-audit: 🔍 ORCHESTRATION AUDIT secondary block (covers what Reviews didn't); 🔍 report line; STATE records orch-audit id (30m, 3600 s)
- sz-tldr-5min: 🧭 (c) reads orch-audit + adopt/reject, (d) ESC-UNCLAIMED act, (f) 🪞 own mistakes + gate rows; 🔢 ONE NUMBERS SOURCE + numbers_gate PASS before delivery; HONESTY/NUMBERS point at pdfscore.py (15m, 5000 s, main chat)

## Also
- trend_dash.py F1 reads pdfscore.py, F3 backlog reads NUMBERS.json
- LANES.md § OWN-MISTAKE GATES + ORCHESTRATION AUDIT
- L-696 already existed (MANIFESTO-2300); Ravi Applied-by addendum with the gates + HQ lesson message; Noema r-436 (count 1664, dl 20 min) to run the same audit on her own orchestration

## Findings while building
- U04 v7: at 23:01 pdfscore said real-99 (fresh_status_v7 v16 PASS on PDF sha 9877f229); at 23:12 the storyboard PDF had been rebuilt (new sha) after that check, so pdfscore now says 85, fresh 'stale (other PDF)' — exactly the M-01 case: no 'real-99' until a fresh check covers the PDF that will be sent.
- U05–U10 have no fresh_status json carrying a sha → their fresh check is 'unverified'; scores capped 79 anyway.
- ESC-UNCLAIMED first live run: 21 pending rows with deadline past or ≤30 min and no claim (incl. 20435/20475 noema dl17:15/17:30, 10398/10512/10618 dispatcher dl19:30–20:00, 30352 main dl22:45).
