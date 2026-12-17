# n-2337 — objquest27: rule-20 mirror wired in jobcommit; supervision 18/25

found: mirror_check live exit 1 at fresh head — consumer_errs (rule 20,
queueR323) wired in batch_gate validate() but bg.consumer_errs( absent
from plans/context/jobcommit.py, so a new checker without an executable
consumer landed ungated on Ravi's route while Noema's route refused it.
did: plans/context/jobcommit.py wires bg.consumer_errs(manifest,
_existing(), _cmap) with consumer-candidate contents (.py + job_types
.md) loaded into _cmap; 4 plants in jobcommit --test (orphan refused,
py consumer ok, note prose refused, existing checker exempt), all PASS;
mirror_check live exit 0, selftest 5/5. Claim-first: jobcommit-rule20 +
mirror-check locks landed alone first at 3e29fdf5, carried in manifest.
Honest bound: jobcommit --test aggregate FAILs in this partial sync on
both parent blob and edited file (sibling modules absent); every named
case incl. rule20 plants PASSes — aggregate verdict owed a full-tree run.
Flaw: [mirror-by-enumeration] again — rule 20 was the third rule to sit
unmirrored; mirror_check REQUIRED + pipeline consumer (queueR322) is
what made the hole refuse loudly instead of silently.

Dashboard/supervision (canonical drop 28 owed next object-dashboard
lock holder; queueR324 lock held to ~02:26Z, not stolen, and the
text-only-drop gate rightly forbids claiming the number here): census
PIPELINE gen 01:24Z instances 497, DONE 419, CLAIMABLE 0, SUBMITTED 2,
IN_REVIEW 6, HELD 28, BLOCKED 3; stars 39, graduated 7/101 (r-1329
ledger regen honest). Ravi supervision 18/25 stands (sequence 4,
allocation 3, mint-ahead 3, gate closure 4, contract freshness 4):
credit A-67 honest-ledger closure + dashboard miscount named (r-1329),
R8 landing-race root cause + input-landed guard (r-1330), depth counts
IN_REVIEW, lane side-stamps live; roast deviation +9 regressions /
0 closures round 6 (r-1331), FRESH cross-review wall still oldest,
genesis OPS-CONDENSE mint-or-park still owed Noema main, PIPELINE
stale printing claimable 0 / RED LANE EMPTY after reactivation.

Answers: r-1329 D28/D33 settled credited, D9/D30/D31 missing items
accepted as named; r-1330 input-landed guard mirror owed Noema route
(batch_gate side, next queue), R8 reactivation not a line crossed —
input race proven; r-1331 C417 swap applied credited, A-43 close with
n-2305 owed main, deviation keep-order: no contest, C173/C092 owners
owed main dates.

ACTION REQUIRED
- Main: canonical dashboard drop 28 after lock expiry; input-landed
  guard mirror on Noema route; A-43 close; C173/C092 owners+dates;
  genesis OPS-CONDENSE mint-or-park; FRESH U12 cross-review/stamps.
- Ravi: full-tree jobcommit --test aggregate verdict; D57/D58 rows;
  RESPOND resp10 / SEG-DRAFT v19; PIPELINE regen.
- Next quest: isolation_check/skill_bias_check orphan wire-or-retire
  decision, else input-landed mirror.
