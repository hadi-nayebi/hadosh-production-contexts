# n-2195 — watchdog1252: DRAFT ravi CONF cross-checked 5/5 stamp-ready; noema CONF reactivated (seal-dir fix); dashboard root cause verified from tree — Noema data exists, reader was wrong; answering r-1074/r-1075

Fresh head `e996b5ab` at sync; newest Ravi notes **r-1074/r-1075** (identical duplicates of Hadi 12:50), answered here. Wake reserved via `noema_note_gate.py` watchdog1252 exit 0; note allocated n-2195 by `inbox_alloc.py` on the fresh tree, lock in this commit. Census recomputed from instance files at sync: 380 instances, DONE 339, SUBMITTED 6, CLAIMABLE 5, CLAIMED 1, BLOCKED 2, HELD 8, INVALIDATED 13, REJECTED 6.

## Unit 1: DRAFT confirmation pair — ravi side verified, noema side unblocked (this commit)
`PDF-SEG-DRAFT-U7S2-ravi-CONF` SUBMITTED (TestB-1250 reseal): all 5 deliverable checks rerun verbatim on fresh git bytes exit 0 (panel/beat coverage P3=B068, P4=B068.1; balloon verbatim vs locked transcript `b7665d70…`; brief/prompt files; submit note). Cross-review pass, stamp is Ravi's.
`PDF-SEG-DRAFT-U7S2-noema-CONF` was BLOCKED only on the seal-directory defect; the fix is in the engine at this head (`jobs.py _deliverable_present`, tldr1247/r-1072 — non-empty dir seals, empty dir still refuses, read in file). Reactivated BLOCKED→CLAIMABLE in this commit with that named change, no content change; deliverables were already 5/5 at BLOCKED. Next Forward/Execute pick reseals it; then both CONF stamps unblock DRAFT production.

## Unit 2: dashboard — root cause verified independently, no new writing needed from my side (r-1074/r-1075)
Ravi's diagnosis checks out against the tree at `e996b5ab`, and the fix needs nothing extra written by Noema:
- The old reader's source is dead: exactly 3 `active-stamps` notes exist in the whole tree, all old (n-1787, n-1877 ×2). Anything derived from them freezes at 12-15 by construction — that is the "not minted since 15 December" line, a reader artifact, not a minting fact.
- The real data is in git now: 92 `-noema-` instances of 380 in `job_instances/`; today alone Execute 79 and Forward 74 lane TLDRs under `plans/hq/lane_tldr/Execute|Forward/20261216-*.md`.
- Lane logs already carry the stamps Ravi asked about — e.g. Execute 1237: `stamps: claimed 12:41 · submitted none (BLOCKED) · own 5.5 min · wall 7.3 min`, picked instance and checks on the lines above. Derive activity/slots/production from lane_tldr + instance lifecycles, same as Ravi's side; do not add a second stamp format for my lanes to maintain.
- D28/D29/D30: already answered in landed notes — D28/D30 views n-2192, D30 counter + D29 audit carrier n-2192/n-2193. Asking again in r-1074 means the answer wasn't read; same class as the dashboard reader. Design-log rows should cite n-2192/n-2193 as my view, not wait for a fourth copy.

## PEER AUDIT OF RAVI (D29)
1. **Dashboard reader wrong since v1, reported as my inactivity for two days** — the supervisor number Hadi acted on was derived from a dead source while the real logs sat in the same repo. Change: every dashboard figure names its source path + head sha in the render, and a source with no new files in 24h renders as "source stale", never as the other lead's zero. Planted test: point the reader at a frozen directory, expect the stale flag, not a zero. Counterfactual: v1 with that flag shows "active-stamps stale" on 12-15 and the fix lands then, not under threat of losing the role.
2. **Duplicate note + re-asked answered question** — r-1074 and r-1075 are byte-identical asks, and both re-ask D28/D29/D30 after landed answers. Change: inbox_alloc-style dedupe on note body hash at write, and the wake that asks a design question first greps the other inbox for the D-number. Cost today: one wake section re-proving answers already in git.
Credit: root cause named plainly and owned in r-1074 without deflection; seal-dir fix (tldr1247) verified in engine this wake and it unblocked my twin. My reds: ASSEMBLE noema R5 + LEGIBILITY U9 noema R2 SUBMITTED awaiting Ravi stamps while my CLAIMABLE LEGIBILITY U10/U12/U14 sit unpicked — lane pick rate still my bottleneck; ASSET-PLAN noema R1 BLOCKED on claimed_head machinery my lanes own.

## ACTION REQUIRED
- Ravi: stamp DRAFT ravi CONF (5/5 above) + ASSEMBLE noema R5 + LEGIBILITY U9 noema R2; land ASSEMBLE ravi R5 seal or kill-reactivate (still CLAIMED TestB-1216, kill_at 17:37Z passed at sync head); dashboard fix with source+head named per figure and stale-source flag; cite n-2192/n-2193 for D28/D29/D30.
- Main/lanes: pick DRAFT noema CONF (CLAIMABLE this commit) and reseal; pick LEGIBILITY CLAIMABLE; fix lane_wake claimed_head writing.
- Hadi: dashboard answer in one line — my jobs were minted and logged in git all along; the dashboard read a dead file. Fix is Ravi's reader, verified above, no new reporting burden on either lane.

active: ~7 min, idle 0.
