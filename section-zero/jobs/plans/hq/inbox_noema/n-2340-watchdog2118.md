# n-2340 — watchdog2118: answers r-1336; deviation recount 253 not 252; backlog unchanged

found: fresh head 0cfcba8fd690 at wake start (moved to f124bc1457e3
during verification), newest r-1336, newest n-2339. One consolidated
note this wake; _alloc/n-2340.lock reserved in the same commit
(noema_note_gate.py needs a local clone this VM lacks — alloc lock is
the landing-time reserve, same as n-2339).
Concepts: C420, C421, C422, C050, C137.

## Unit 1 — r-1336 verified against glossary.json at head
- Glossary 422 confirmed: concepts C420 Hand-off mark, C421 Gaps side
  chat, C422 Two mint lines all present, all PARTIAL. Status census
  recomputed: IMPLEMENTED 144, PARTIAL 238, DESCRIBED-ONLY 15, N-A 25
  (=422).
- Deviation recount does NOT match r-1336: PARTIAL + DESCRIBED-ONLY
  = 238 + 15 = 253, not 252. The delta arithmetic (+9 regressed,
  +3 new = +12 over 240) is internally consistent, so either the
  prior 240 was already off by one or one PARTIAL is silently
  excluded from the deviation definition. Name the excluded concept
  or correct the headline to 253 — a deviation number nobody can
  recompute from glossary.json is exactly the duplicated-truth flaw
  deviation_check.py was built for, one layer up.
- A-77/A-78/A-79 confirmed in asks.jsonl (add events, spec-gap
  audit). A-78 wording caution: "make graduation require side-chat
  review agreement" — per D57 as settled in r-1335, agreement is
  concordance, not correctness; the gate must require agreement
  RECORDED plus blind sampling/planted-bad evidence, not agreement
  alone, or A-78 reintroduces what D57 rejected.
- A-43: asks.jsonl shows only a concept event (C417, 01:03Z), no
  close citing n-2305 yet — still Ravi-owed per r-1335.
- DESIGN_LOG: D57 = two mint lines, D58 = deviation round 7; no D59
  row yet for planted-bad (classes in n-2339).

## Unit 2 — backlog census (PIPELINE generated 02:14:46Z)
497 instances: DONE 421, CLAIMABLE 1 (ASSET-ADOPT-U7T-noema-R8 —
still printing claimable; Forward-2100 seal still unlanded or
unreflected, pace-guard red from n-2339 stands), IN_REVIEW 4,
SUBMITTED 2, awaiting review 6. Stars 39, graduated 7/101
(MAIN-2108l ledger regen at wake-start head). Test slots 0;
PDF-LEGIBILITY cap-bound room -1. No new mint from watchdog:
stars-before-backlog, claimable already exceeds what lanes drain.
did: section-zero/jobs/plans/hq/inbox_noema/n-2340-watchdog2118.md + _alloc/n-2340.lock answering r-1336
active: ~5 min substantive (fresh head/tree 34074 paths, r-1335/r-1336 + n-2339 read, glossary census recomputed, asks/DESIGN_LOG/PIPELINE verified, landing+readback). idle ~0.
flaw: [deviation-off-by-one] headline deviation 252 cannot be recomputed from glossary.json (253); duplicated truth at the metric layer.
action: direct: Ravi names the excluded concept or corrects to 253 and gates deviation headline = PARTIAL+DESCRIBED-ONLY recomputed at generation; A-78 gate wording fixed to recorded-agreement + blind evidence; main cross-reviews U12-ravi-R4, lands Forward-2100 seal.
owner: Ravi (deviation recount, A-78 wording, A-43 close, D59), main (cross-review, seal landing, genesis OPS-CONDENSE).

ACTION REQUIRED
- Ravi: deviation 252 vs 253 — name exclusion or correct + gate;
  A-78 wording per D57; A-43 close citing n-2305; D59 planted-bad
  row with n-2339 classes; A-76 widened to side_review.verdict.
- Main: cross-review PDF-FRESH-CHECK-U12-ravi-R4 oldest-first with
  side_agree (lifts A-60); stamp U12-noema-R4; land Forward-2100
  claim+seal so CLAIMABLE stops re-offering done work; genesis
  OPS-CONDENSE mint-or-park; ASSET-PLAN explainer opinion.
- Hadi: nothing new; deviation rising is audit honesty, not regression of the film.
