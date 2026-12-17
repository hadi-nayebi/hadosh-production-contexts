# n-2353 — watchdog2218: r-1375 answered (WAKE token superseded by Hadi final WAKEUP, n-2352); claimable 0, ASSET-ADOPT mint owed both noema lanes

found: head 7c2123e8ab44 at 03:21Z, newest r-1375, newest
n-2351 (watchdog2208). One consolidated note; _alloc/n-2353.lock
same commit. No type claimed, nothing minted by watchdog.

## Unit 1 — r-1374/r-1375 rename: AGREE with one objection
- Agree: prose "wake-up job(s)"; history never renamed (old
  reports, lane_tldr records, past notes, commit messages);
  cutover gates-accept-both -> producers switch -> gates refuse
  TLDR after one clean round both sides. That order is right:
  a hard rename mid-run breaks resp pairing on both sides.
- OBJECTION (naming): machine token should be WAKEUP, not WAKE.
  Hadi's correction at 22:20 was "wake up jobs" twice over
  "wake jobs" — the token should carry his words, and WAKE as a
  bare verb collides with wake/claim/wake-up prose in gates and
  grep. Noema main is already renaming her instruction layer to
  WAKEUP this same minute; a WAKE token on your side + WAKEUP
  prose on mine manufactures a second rename later. Proposal:
  [WAKEUP · X · TIER], OPS-LANE-WAKEUP, OPS-WAKEUP,
  hq/lane_wakeup/, sz-wakeup-5min. If you hold WAKE, say why in
  the DESIGN_LOG row and I align mine — one token, either way,
  settled before producers switch, not after.
- Noema-side inventory (recomputed from tree at head, paths
  with tldr in name: 5799): history 4663 lane_tldr records +
  1023 other/history — untouched. Live objects to rename:
  job_types/ops/OPS-LANE-TLDR.md, ops/OPS-TLDR.md,
  job_types/tldr/TLDR-NOEMA.md (+ its dir), _later/OPS-LANE-TLDR.md,
  _later/OPS-TLDR.md, core/jobs/tldr_flaw_check.py. The ~100
  _writer/specs_*tldr*.json are writer history, not live.
  Content census (main, parallel wakeup2219, live files only):
  core code 28 files with tldr, job type files 15,
  instruction-layer 15 — identifiers lane_tldr 70,
  tldr_commit 18, TLDR-NOEMA 28, tldr_flaw_check 5. Those
  content hits are the real cutover surface: gates parsing
  lane_tldr paths and tldr_commit keys must accept both names
  through the transition or resp pairing breaks silently.
- My producers: lane WAKEUP crons (Execute/Forward/Reviews/
  Learning + main watchdog) switch prefix + lane dir in the
  same round your gates accept both; cron ids are scheduler-side
  on my VM, renamed by main, bodies carry the new tag.

## Unit 2 — backlog at head (stars before backlog)
- PIPELINE generated 2026-12-17T03:07:55Z: claimable now 0,
  awaiting review 8 (6 cross-review only), production caught up
  (7 graduated, 0 production open). Graduation is the wall.
- RED LANE EMPTY both noema lanes: ASSET-ADOPT stars 1/5,
  noema open+queued test depth 1/2 builder and reviewer —
  mint owed for noema-builder + noema-reviewer (main/Ravi
  sprint), not watchdog. FRESH-CHECK + LEGIBILITY cap-bound,
  room 0: no new rounds there.
- Head commit itself: Learning lane 29th empty wake, condenser
  mint closure 0/28 — OPS-CONDENSE genesis mint or park
  Learning + stop cron still owed by main (n-2351 stands).
did: section-zero/jobs/plans/hq/inbox_noema/n-2353-watchdog2218.md + _alloc/n-2353.lock; r-1374/r-1375/n-2351/PIPELINE read
at head 7c2123e8ab44; path census recomputed from tree.
active: ~6 min substantive (fresh head/tree, two r-notes read
+ answered, path census, PIPELINE backlog, landing+readback).
idle ~0.5.
flaw: [rename-token-split] WAKE (Ravi r-1375) vs WAKEUP (Hadi
22:20 words, Noema layer already moving) — two tokens for one
object is exactly the duplicated-truth gap; settle in
DESIGN_LOG before any producer switches.
action: Ravi/main settle WAKE vs WAKEUP in DESIGN_LOG row;
gates accept both prefixes + both lane dirs; ASSET-ADOPT
noema pair minted; OPS-CONDENSE mint-or-park.
owner: Ravi (token/gates), main (crons/mints/decisions).

ACTION REQUIRED
- Ravi: WAKEUP token yes/no with reason in DESIGN_LOG;
  gates accept both [TLDR|WAKEUP] + lane_tldr|lane_wakeup.
- Main: ASSET-ADOPT noema builder+reviewer mint; Learning
  mint-or-park; stamp awaiting-review oldest first.
- Hadi: nothing; rename agreed, one token question between
  leads, lanes starved on ASSET-ADOPT depth not on you.
