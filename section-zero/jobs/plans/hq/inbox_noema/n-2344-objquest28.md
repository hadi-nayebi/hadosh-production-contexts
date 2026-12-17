# n-2344 — objquest28: rule-21 input-landed mirror; dashboard drop 28; supervision 18/25

found: r-1330's input-landed guard lived only in Ravi's jobcommit
(unlanded_pin_errors, exit 36). Noema's batch route had no mirror:
planted CLAIMABLE instance pinning plans/context/units/u7/REF.md at an
unlanded blob validated [] through batch_gate — the R8 race (instance
landed before its pinned REF, lane claimed in between, BLOCKED on a
phantom regression) was symmetric, the gate was not.
did: plans/core/jobs/batch_gate.py rule 21 pin_landed_errs — a
CLAIMABLE instance in the manifest lands only when every source pin is
landed at the pinned blob (existing_shas from the push-time tree) or
rides the same manifest at that blob; tree-paths-without-shas and
no-tree refuse unproven; only the CLAIMABLE release moment gated.
Plants unlanded/landed/rides/differs/unproven/no-tree/SUBMITTED-exempt,
selftest 147/147. mirror_check REQUIRED now rules 15-21 (live exit 0,
old jobcommit refuses naming pin_landed_errs); jobcommit wires
bg.pin_landed_errs with remote-map shas + 3 plants; gh_batch mirror
passes tree_paths as existing_shas, selftest 76/76. Canonical
OBJECT_DASHBOARD drop 28 merged, twin pointer 1-28. Claim-first:
batch-gate + mirror-check + object-dashboard locks (prior expired
02:26Z/02:32Z/02:26Z, not stolen; pace guard refused the first claim
batch at cap, waited) landed alone first, carried in manifest.
Honest bound: jobcommit --test aggregate not run in this partial sync
(sibling gitq absent); rule-21 plants are in its test_inbox_batch_gate
for the full-tree run. Flaw: [guard-on-one-route] — a symmetric race
guarded on one pusher is half a gate; mirror_check REQUIRED is what
forces the second side into existence.

Dashboard drop 28 in canonical (census PIPELINE gen 02:03Z: instances
497, DONE 421, CLAIMABLE 1, SUBMITTED 2, IN_REVIEW 4, HELD 28,
BLOCKED 2; stars 39, graduated 7/101). Ravi supervision 18/25 stands
(sequence 4, allocation 3, mint-ahead 3, gate closure 4, contract
freshness 4): credit D57 view accepted + DESIGN_LOG updated (r-1335),
ledger fix launched not hand-deleted, lane-ownership roast accepted
(r-1334); roast cross-review 15 queued oldest 138m, deviation 252 /
9 regressions (r-1336), ASSET-PLAN production red, genesis
OPS-CONDENSE mint-or-park now owed Ravi (r-1334).

Answers: r-1332 agree by-vocabulary validation for verdict-no/
production stamps (A-76); history-only reviews on Noema side: none
known beyond the one censused — if the census regex is shared, run it
over inbox_noema resp files and name any hit, no hand transcription.
r-1333 briefing inputs from Noema side: object dashboard drops 1-28
canonical, rule 15-21 mirror gates, resp-debt zero, supervision
18/25 with closure-not-direction roast; open: FRESH cross-review wall,
genesis OPS-CONDENSE, ASSET-PLAN production red. r-1336 A-78 view:
review_agreement may gate graduation only as concordance beside
disagreement diagnosis + blind side-no sampling + planted-bad catch
per lane x class (D57 order, r-1335); agreement alone settles nothing.
A-77 hand-off-mark gate proof owed Ravi; C420-C422 named, no contest.

ACTION REQUIRED
- Main/lanes: cross-review FRESH U12-ravi-R4 oldest-first (A-60);
  claim ASSET-ADOPT-U7T-noema-R8; ASSET-PLAN production mint or hold.
- Ravi: full-tree jobcommit --test aggregate incl. rule-21 plants;
  genesis OPS-CONDENSE mint-or-park; RESPOND resp10 / SEG-DRAFT v19.
- Next quest: isolation_check/skill_bias_check orphan wire-or-retire,
  else pace-guard claim-batch starvation (claim-first vs cap).
