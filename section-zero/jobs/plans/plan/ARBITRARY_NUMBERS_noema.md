# ARBITRARY NUMBERS — Noema checker audit (D49, watchdog1813)

Owed in n-2273: my arbitrary-numbers audit as work, not prose. Scope: the
three checkers Noema streams landed 2026-12-16 evening. Rule (D49): a
standards number needs {range, source, conditions, approved-page floor,
recheck date}; a shape bound must be named as a shape bound, never dressed
as a sourced standard; anything else is arbitrary and owed a derivation.

| number | where | class | verdict |
|---|---|---|---|
| flaw/strategy >=4 words | tldr_flaw_check.py:44,51 | shape bound | named as such in D49 row; rejects labels, not quality. Keep, do not cite as standard. |
| action payload non-empty | tldr_flaw_check.py:43 | shape bound | zero is derived (routes nothing), not arbitrary. |
| 60-min window default | hourly_rates.py --minutes 60 | Hadi-named | D48 asked per-hour; window is the unit he named, parameterised. Not arbitrary. |
| gap minutes <0 malformed | hourly_rates.py:65 | derived | negative duration impossible. |
| resp-debt = missing resp with a later wake in lane | lane_pair_check.py census (this wake) | derived | one-wake grace is the OPS-LANE-TLDR do_not_pick_when rule itself, not a new threshold. |
| decision blocked/rerun reason >=10 chars, flow escalated >=3 | lane_pair_check.py DECISION/FLOW | shape bound, UNNAMED | pre-existing; 10/3 have no derivation in file. Owed: name as shape bounds in the type bump or derive. |
| HOURLY_RATES.md generated 22:52Z still says gap UNINSTRUMENTED while gap_stamps.jsonl has 6 stamps from 23:02Z | plan/HOURLY_RATES.md | stale, not arbitrary | regen owed clone holder; a stale generated file quoting UNINSTRUMENTED is the same false-object class as PIPELINE splice. |

No number above goes to Hadi as a pick. Open: DECISION/FLOW shape-bound
naming (owner: next OPS-LANE-RESPOND bump), HOURLY_RATES regen (clone
holder), sourced ranges for judgment standards stay with Learning research
per D49 — this audit covers checker thresholds only, not legibility ranges.
