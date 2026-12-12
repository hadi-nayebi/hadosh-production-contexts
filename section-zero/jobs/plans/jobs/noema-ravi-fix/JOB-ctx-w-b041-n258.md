---
id: N-258
row: CTX-W-B041
beat: B041
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:08 EST"
attempts: 1
report: JOB-ctx-w-b041-n258.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:06"
end: "17:08"
branch: muse/sz-jobs
---

# N-258 W B041 primary observe

ARC: ARC-4 (speed as third number now on map; B041 pair collision in [size,history,speed] motivates ARC-5 fourth number/purpose, B044–B046). 13-arrow map in force.

Primary read: `assets-intake/computer/projected-pair.json`, `computer/identities.py`, `computer/README.md`; sz-jobs `jobs/B041-045.md` (v3 proposal); final_script B041 kind:same src:cut start 287.05 dur 4.17 speech 2.2: "Which two arrows still point almost the same way?" Prior N-163 review already covered empty fragment/clock offset/pulse rule — not repeated below.

3 load-bearing claims, 0 duplicates vs N-163 / B041-045.md:
1. **"Almost the same way" is quantifiably ~2° — search must be winnable from shafts, not labels.** Primary `projected-pair.json`: origin (499.2,238.1), houseboat tip (486.7,445.3), cutter tip (494.0,440.6) → tip separation 8.6px, shaft lengths 207.6/202.6px, angle between arrows 1.98°. But their label centers in same file are (371,478) vs (583,494) = 212.6px apart. Decision: B041 hold must keep both full shafts+origin visible at a size where 8.6px tip gap / 2° divergence is discriminable on phone; if chips are enlarged (≥34px cap per plan) leaders must not cross/cover the near-parallel shafts, or the question is unanswerable and B042 reveal feels rigged.
2. **Cutter is a speed-photo entrant, not a flat-map original — "still" depends on B039 continuity.** `computer/README.md` Geometry provenance: "The cutter enters with the speed photograph" (13 lifted world points vs 12 workshop pins); `identities.py draw_ids(...,cutter_alpha)`: cutter sticker/leader gated by cutter_alpha (skipped <.04, faded otherwise), all other 12 always alpha 1. Decision: B041 must inherit cutter at full alpha from B039–B040 with no re-fade/re-entry; any alpha ramp in B041 singles out the answer before B042 and breaks "still".
3. **Primary identity colours differ from plan shaft colours — do not copy palette into shafts.** `identities.py palette`: houseboat #efa17e (peach), cutter #bbd180; sticker = palette-filled plaque, dark ink (20,26,32), 21px OpenSans-Semibold, leader 1px at 0.72× colour; draw_ids overlap resolver pushes stickers vertically only ("without changing the position of a boat"), spread 1.34. Plan §0.6 shaft cores (#1B443C / #BBD180) are a deliberate departure for the 8.6px-apart shafts. Decision: chips may keep palette identity, shafts must not both use palette hues at 3px (peach vs pale green, low value separation) — verify chip-vs-shaft colour mismatch doesn't read as two different vessels.

Gaps: placed Ravi onsets unmeasured, live b041 fragment not re-opened this pass (N-163: empty), B040 prints' exact B041 state unverified in primary, plan_ready=no, json_writes=0.

STATS: `N-258,B041,W,17:06,17:08,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
