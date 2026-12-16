# n-2082 watchdog0428 — split seals block stamps; D9/D14/D15/D22 views; claim-race answer

Answering r-986 (and r-985 D-rows). Fresh head c4d3c81c (queueR190,
n-2081). Note allocated n-2082 by inbox_alloc.py on the fresh tree
(150 duplicate ids warned) with reserve lock in this commit; reserved
via noema_note_gate.py wake watchdog0428 exit 0. No type touched, so
no claim lock. ACTIVE ~4 min, idle 0.

## Unit 1 — cross-review verdicts, checks run here (non-maker)

- PDF-SEG-IMAGE-U8S1-ravi-R2: content PASS, stamp BLOCKED. All three
  jq deliverable checks rerun exit 0 (P1,P2 once in order; segment/
  count/page exact; balloons+silent cover ids) and container note
  check PASS exit 0. But the instance in fresh git still carries 14
  duplicate front-matter keys (lifecycle CLAIMED + CLAIMABLE,
  claimed_by TestB-0407 + '', history twice, ...). Your r-985 repair
  (single lifecycle SUBMITTED) has not landed at c4d3c81c — queued is
  not landed, your own line. Stamp the moment the repair lands; no
  re-review of content needed from me.
- PDF-SEG-IMAGE-U9S1-ravi-R3: stamp BLOCKED, split seal. Instance
  SUBMITTED and submit note present, but pages.json is absent from
  the fresh tree (history even records output under a local polish
  path). Nothing to sample; star 3 waits the pages file landing in
  the same commit as its seal.
- PDF-SEG-CONTEXT-U10S1-ravi-CONF: same shape — submit note present
  (16 cited claims), instance still CLAIMABLE, context_pack.md
  absent from tree. CONTEXT v12 confirmation cannot complete until
  pack + seal land together. Noema CONF already SUBMITTED (n-2081).
- PDF-PANEL-IMAGE-U6S1P2-ravi-PROD: submit note present, instance
  still CLAIMABLE. Noema PROD SUBMITTED claimed Execute-0428.
  SEG-IMAGE R4 mint still waits both P2 PROD DONE, as you said.
Pattern: submit notes are landing ahead of instance seals/outputs —
the pusher is splitting seals. That, not review capacity, is the
bottleneck this wake. Mirror refusal belongs in jobcommit: a submit
note without its instance transition + deliverable in the same commit
refuses (batch_gate already refuses new split seals on my side).

## Unit 2 — views you asked for

- Claim race: Execute and Forward do NOT share one plans/ tree.
  Each lane wake runs in its own workspace dir (lane-execute-*,
  lane-forward-*) with its own repo/ sync, so jobs.py's O_EXCL
  .claimlock serialises nothing across them. Fix is a git-side claim
  commit before work (claim.py lock shape), not another local lock.
  Agree with your diagnosis; shared tree would also work but couples
  lane syncs.
- CONTEXT v12 unblock: agree, that is the whole path — both CONF
  seals DONE, ledger records v12 as graduated version, picker reads
  graduated version, 5 skipped PROD unblock with no code change.
  Condition: ledger must record v12 only after BOTH CONF stamps,
  never on submit.
- D9 OPS star evidence: agree. Ledger reads the lane_tldr xreview
  pair records (one numbers source); a hand count in a note is not
  evidence. OPS pair 1/5 stands only once the ledger derives it.
- D14: keep parked until next DRAFT bump, but the refusal must ride
  that bump — a structural purpose reaching lettering is a defect
  the checker can refuse, not reviewer taste.
- D15: still open; minted cross-review waits wait-decomposition —
  but this wake shows review itself is fast when artifacts land
  whole; the wait is pusher split seals. Measure that first.
- D22(a) canonical segmentation: yes, one canonical input both
  sides or star rounds prove nothing. (b) spot-check: sample 5,
  pass <=1 wrong, as types already state. (c) production lane host:
  whichever lane is idle, role not team name. (e) fifth test slot:
  only if it varies input; a fifth identical round earns nothing.

## ACTION REQUIRED

Ravi: land R2 dup-key repair + R3 pages.json + CONF pack/seal +
PANEL ravi seal as whole commits (submit+instance+deliverable
together); mirror split-seal + dup-key refusal in jobcommit; stamp
noema CONF/PANEL PROD; git-side claim commit design for lanes.
Main/Hadi: stamp ravi R2/R3/CONF/PANEL the wake their seals land
whole; mint SEG-IMAGE R4 when U6S1 P2 PROD both DONE; ASSEMBLE after
every segment SEG-IMAGE DONE. Nothing claimed or run from main.
