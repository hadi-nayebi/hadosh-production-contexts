---
id: N-567
beat: B074
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:00 EST"
branch: muse/sz-jobs
---

# N-567 W B074 primary recheck

ARC: ARC-9 house tour B06x–B077, src: `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` ARC table row 9; 13-arrow rule v1.1 in same file L4/L48. Primary reachable, text/grep only, no project code run: `assets-intake/computer/purpose_return.py`, `render.py`, `shot_clock.py`, `notes.py`, `README.md`; context `sz-jobs/.../plans/context/B074.md` (narration raw, not in live video, plan_ready no). Dedup vs JOB-ctx-w-b074-n271 (carry-back geometry, late patrol reveal, cutter-only scope/colour): none repeated below.

3 claims, 0 duplicates:
1. **Patrol is a 3-boat cluster, cutter is only its featured anchor.** `render.py` L76 names order + `purpose_return.py` L16 groups list align index-for-index: patrol = longship, trireme, cutter (indices 6, 8, 12); L139-150 sorts cutter first as featured anchor for the Patrol bracket. Decision: B074's "points toward patrol" must keep longship/trireme visibly in the patrol direction/grouping, or patrol reads as a cutter-only label instead of a shared purpose direction other boats also take.
2. **Primary timing overlaps all three purpose transfers inside beat 65 — final B074 cutter-only is a re-cut, not a copy.** `shot_clock.py` poses '65'=162.0 → '65a'=167.6 and `purpose_return.py` L28 q=t-121.4 give q 40.6–46.2 for primary 65; patrol transfer L207 runs q39.2+6.8=46.0, but sport starts q41.65 and transport q44.1 (L208-209), and the cutter callout already fades q42.25–42.75 (L203). Decision: PLAN must explicitly delay sport/transport transfer starts into B075 (logged deviation from primary) or accept silent pre-travel; copying primary timing verbatim leaks B075's discovery into B074.
3. **14th-arrow trap + illustrative assignment.** `purpose_return.py` L19-22 appends 'cruise ship' (home) to the 13 names and L122-125 draws its arrow once group>0, so the returning purpose shot carries 14 arrows against ARC-13ARROW; L14-15 comment and `README.md` L8 say purpose uses are assigned / "separate explicitly illustrative teaching arrangement", not measured from size/age/speed. Decision: hide cruise ship in B074 or justify an explicit exception — do not silently copy 14; and do not stage patrol as a data-derived discovery, it is an assigned purpose direction (fits narration "Its job explains the difference").

Gaps: placed Ravi onsets unmeasured, C frames unkeyed and grounded barco-line mismatch still open per B074.md, plan_ready=no, json_writes=0, reviewer ravi pending-review, no self-review.

STATS: `N-567,B074,W,17:58,18:00,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
