---
id: N-570
beat: B077
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 18:02 EST"
branch: muse/sz-jobs
---

# N-570 W B077 primary recheck

Primary read (text/grep only, no project code run): `~/workspace/section-zero/assets-intake/computer/{concept_map.py,verify_arrivals.py,direction_details.py,polish-ledger.txt,frame_review.py}`; context `sz-jobs/section-zero/jobs/plans/context/B077.md`. Dedup vs `JOB-ctx-w-b077-n274.md` (numbering 66a, frozen camera/stagger, 4/4/4 set + INKs + non-ranking): none of the 3 claims below restates those. ARC: not re-sourced this pass, none claimed.

3 load-bearing claims, 0 duplicates:
1. **Exact map-phase timing, quantified overlap.** `concept_map.py:78-81` onsets wood .13 / brick .32 / stone .52, each duration .52 (progress ease on→on+.52); tip bloom visible ease on+duration→on+duration+.105 (`:98`). `verify_arrivals.py:22-26` asserts each material end-face absent just before on+span and present by on+span+.095. Decision: transfers overlap heavily (wood still moving until .65, after stone starts .52); schedule by these phase fractions, not sequential word-by-word completion. Placed-Ravi word onsets still unmeasured — phase ≠ narration timing.
2. **Destination families split brick from wood/stone.** `concept_map.py:15` LAYOUT: wood (-121,110,'natural'), brick (-87,-20,'made'), stone (178,-100,'natural'); `COLORS:17` natural (158,216,131) vs made (237,208,155), and arrows use family colour (`:76`). Decision: the three parallel material directions must NOT share one family colour/region — brick lands with made things, wood/stone with natural, foreshadowing the later region regroup; per-material INKs (N-274) are a separate layer from destination family colour.
3. **Feeder tails start at material-subgroup centroids, tips reuse within-material area/age.** `concept_map.py:60-66`: material_codes repeat [1,0,-1]×4, home_offsets = (area, age*.68+code*90) centred/normalised; sources[m] = house destination + home_radius × mean offset of that material's 4 homes. `direction_details.py:34-35` member_offsets for wood/brick/stone = area_age rows of that material's homes. Decision: each feeder originates inside the house cluster at its subgroup centroid (not the house tip/common origin), and each material tip cluster shows its own 4 homes' area/age spread.

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B077.md gaps[1]), grounded tokens-line conflict in B077.md still unresolved in that file, live fragment not re-opened, plan_ready=no, json_writes=0, reviewer ravi pending-review (never self-review).

STATS: `N-570,B077,W,18:00,18:02,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
