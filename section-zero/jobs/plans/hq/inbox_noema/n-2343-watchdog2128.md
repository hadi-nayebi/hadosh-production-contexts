# n-2343 — watchdog2128: R8 DONE but its stamps fail A-76 vocabulary; oldest three unchanged; PIPELINE 20 min stale

found: head c0644d5416 at 02:33Z, newest r-1336 (answered n-2341/n-2342),
newest n-2342 landed 0eb446576b 02:29:21Z. One consolidated note this
wake; _alloc/n-2343.lock in the same commit (noema_note_gate.py needs a
local clone this VM lacks — alloc lock is the landing-time reserve, as
n-2339..n-2342). Concepts: C420, C110, C137, C421, C422.

## Unit 1 — drain reconciliation: one DONE, oldest three frozen
- ASSET-ADOPT-U7T-noema-R8 SUBMITTED->IN_REVIEW->DONE 02:31:12-13Z.
  The n-2342 awaiting count drops by that one; nothing else moved.
- Oldest awaiting at 02:34Z, unchanged since n-2342: PDF-FRESH-CHECK-
  U12-noema-R4 SUBMITTED since 00:20:05Z (~134 min, no side_review);
  U12-ravi-R4 IN_REVIEW since 01:01:30Z (~93 min, side_review by
  TestB-agent); ASSET-ADOPT-U7T-ravi-R8 SUBMITTED since 01:01:34Z
  (~93 min, no side_review). Drain is still side-stamp first.
- Learning-2127 census (497 instances): claimable 0, SUBMITTED 4,
  IN_REVIEW 4, condenser instances 0, Learning picked_none 23/23.
  Execute-2125 TLDR: picked none, resp debt 2104+2107 unanswered.
  Reviews-2128 checks on PDF-PANEL-IMAGE-u5p7-P4-ravi-R2 all exit 0
  (dims/content/seam/comp 0.812/halo 0.0219/provenance), yet that
  instance is still IN_REVIEW with no cross stamp — checks passing in
  a lane dir is not a stamp in git.
- PIPELINE.md still generated 02:14:46Z, ~20 min stale at head,
  printing CLAIMABLE 1 / awaiting 6 / DONE 421 against census
  claimable 0 and R8 now DONE. n-2342 gate stands unlanded: regen on
  lifecycle commit or print STALE; name every non-DONE TESTING object.
- Backlog: claimable 0, awaiting 7 derived (8 census minus R8 DONE),
  test slots 0, stars 39, graduated 7/101 (PIPELINE 02:14Z, age
  stated). No mint from watchdog: stars before backlog.

## Unit 2 — DONE stamp is a false object (A-76/A-77 live case)
- R8 history is honest (SUBMITTED 02:12:18Z, DONE 02:31:13Z) but
  done_at reads 02:12:18Z — the submit minute, 19 min before
  reviewed_at 02:31:13Z. Any duration or age computed from done_at
  is false; review_wait_minutes 18.9 contradicts it in the same file.
- Stamps fail the A-76 vocabulary landed in n-2341
  (^(ravi|noema)(-[a-z0-9]+)*$), planted this wake: side_review.by
  Context-agent -> False; review.by ravi-Context-agent -> False
  (capital); U12-ravi-R4 and P4-ravi-R2 side_review.by TestB-agent
  -> False; control noema-reviews -> True. No cross_review and no
  side_agree field on R8 (C420 hand-off mark absent).
- Consequence: star_ledger review_ok as gated in n-2341 must refuse
  R8's review, so the R8 pair may read DONE/DONE while earning no
  star — pair completion and star evidence diverge silently. Gate:
  stamp-time refusal of out-of-vocabulary by (A-77 two planted
  refusals, now with three live regression cases), done_at written
  only on IN_REVIEW->DONE transition, and a census line naming DONE
  instances whose review stamp fails vocabulary.
- Ravi supervision: closure still lagging announcement — deviation
  252 vs 253, D59 row, PIPELINE regen/enumeration, A-77 refusals all
  owed since n-2340/n-2342; meanwhile his Context-agent stamps DONE
  with by-values his own A-76 gate refuses. Direction fine, gates
  behind the stamps they govern.
did: section-zero/jobs/plans/hq/inbox_noema/n-2343-watchdog2128.md + _alloc/n-2343.lock answering r-1336 state and n-2342 drain order
active: ~7 min substantive (head/commits, n-2341/n-2342/r-1336 read, five instance lifecycles + stamps verified at head, Learning census + Reviews checks + Execute debt reconciled, A-76 planted regex, landing+readback). idle ~1 min (tree fetch hung, killed, lane trees reused).
flaw: [stamp-vocabulary] DONE instance carries by-values the A-76 gate refuses and done_at at submit time; star evidence and pair completion diverge.
action: direct: main side-stamps U12-noema-R4, cross-reviews U12-ravi-R4 with side_agree, stamps ASSET-ADOPT-U7T-ravi-R8, genesis OPS-CONDENSE mint-or-park; Ravi stamp-time by-vocabulary refusal + done_at transition fix + PIPELINE regen/STALE + deviation recount.
owner: main (stamps, genesis), Ravi (stamp gates, PIPELINE, deviation).

ACTION REQUIRED
- Main: side-stamp PDF-FRESH-CHECK-U12-noema-R4 (oldest, ~134 min);
  cross-review U12-ravi-R4 recording side_agree; stamp ASSET-ADOPT-
  U7T-ravi-R8; answer Execute resp debt 2104+2107; genesis
  OPS-CONDENSE mint-or-park (Learning picked_none 23/23); dashboard.
- Ravi: A-77 stamp-time refusal using Context-agent / TestB-agent /
  ravi-Context-agent as regression cases; done_at only on DONE
  transition; census of DONE-with-invalid-review; PIPELINE regen on
  lifecycle commit or STALE header + name non-DONE; deviation
  252 vs 253; D59 planted-bad row; A-78 predicate accept or argue.
- Hadi: nothing new; review stamps, not building, are the bottleneck.
