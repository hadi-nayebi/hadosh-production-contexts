---
id: N-273
row: CTX-W-B076
beat: B076
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:13 EST"
attempts: 1
report: JOB-ctx-w-b076-n273.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:11"
end: "17:13"
branch: muse/sz-jobs
---

# N-273 W B076 primary observe

ARC: ARC-9 house tour (B06x–B077), second tour duplicating boat side on house side, src: hadi-chat 2026-12-11 16:35 ARC-9 (HADI_ARC_20261211-1635.md); 13-arrow rule IN FORCE, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW. Shared-house beat only — materials separation is B077, must not leak here.

Primary preflight REACHABLE, read text only, no code run: `assets-intake/computer/notes.py` '66', `shot_clock.py`, `review-clock.json`, `review-word-timing.json` beat 66, `home_space.py` HOMES/local_house; `plans/context/B076.md`, `HADI_ARC_20261211-1635.md`, final_script B076 8:38.7 dur 6.9 (cut): "We can read the house map the same way. A timber cabin and a stone manor both share the direction for house." voice66.wav present. B076.md: not in live video, gaps W unread (this pass closes), C frames unkeyed, H memory-only.

3 load-bearing claims, 0 duplicates vs B076.md:
1. **Numbering trap + wrong grounded line in B076.md — computer beat 66 = B076, not 67.** `review-clock.json` '66'=6.9s exactly matches final_script B076 6.9 (cut), and `review-word-timing.json` beat 66 line is verbatim final_script. Beat 67 is B078 (size/age/location/speed). Therefore B076.md's checked `grounded_line` "Most people think of a boat. Other words took us there…" cannot be B076 narration — it contradicts both primary sources; PLAN must not use it, and the CODE pass mapping behind it needs Ravi correction. Decision: build B076 from computer '66'/voice66, treat grounded entry as misfiled until re-keyed.
2. **12 homes vs 13-arrow rule — direct conflict to resolve before PLAN.** `home_space.py` HOMES = exactly 12 (4 wood / 4 brick / 4 stone), featured extremes timber cabin 48 sq m/75 yr and stone manor 284 sq m/135 yr, only those two labelled ("Two individual examples make the plane readable without listing twelve names"). ARC-13ARROW: local space ALWAYS 13 arrows, 2D→3D house map must "always end at 13", labels may vary, arrows never. Porting the primary 12-arrow map as-is would violate Hadi's rule; PLAN needs a 13th house arrow (or explicit Ravi/Hadi ruling that house map is exempt) while keeping only cabin/manor labels. Do not silently ship 12.
3. **Recall-and-hold, shared direction before materials.** `notes.py` '66': "Recall the cabin and the manor beside the wide map. Their shared house direction stays visible before the material differences are traced." `shot_clock.py` pose '65a':167.6 → '66':176.8 then frozen 176.8 through '66a'/'67' — arrival move into B076, then hold; no new camera move inside B076/B077. `home_space.py` already blends arrows toward material INK (wood/brick/stone) and tiers by material later in local_geometry — that separation belongs to B077 ("materials set them apart"); in B076 keep one shared house direction readable, cabin/manor props beside map, material colour/tiering suppressed or minimal. Pulses (house map / cabin / manor / share / house) measured on placed Ravi take, primary clock is shape only.

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B076.md gaps[1]), 13th-arrow decision open, grounded-line misfile unresolved, live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-273,B076,W,17:11,17:13,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
