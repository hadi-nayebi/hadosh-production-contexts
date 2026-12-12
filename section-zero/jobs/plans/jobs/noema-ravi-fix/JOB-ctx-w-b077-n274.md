---
id: N-274
row: CTX-W-B077
beat: B077
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:13 EST"
attempts: 1
report: JOB-ctx-w-b077-n274.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:11"
end: "17:13"
branch: muse/sz-jobs
---

# N-274 W B077 primary observe

ARC: ARC-9 house tour (B06x–B077), second tour on house side making bricks/materials, src: hadi-chat 2026-12-11 16:35 ARC-9 (`HADI_ARC_20261211-1635.md:32`); open question there: which concepts besides bricks (`:56`).

Primary read (text only, no code run): `assets-intake/computer/notes.py` '66a', `shot_clock.py`, `review-clock.json`, `review-word-timing.json` beat 66a, `home_space.py`, `Direction-section-transcript.txt:59`; `plans/context/B077.md`, `HADI_ARC_20261211-1635.md`, final_script B077. Preflight: primary reachable, voice66a.wav present. final_script B077 same 8:45.6 dur 6.9 (cut): "The materials set them apart. Follow those small differences and we find directions for wood, brick, and stone."

3 load-bearing claims, 0 duplicates vs B077.md:
1. **Numbering trap — B077 = computer beat 66a, not 66 or 68.** `review-word-timing.json` beat 66a line is verbatim final_script B077, `review-clock.json` ["66a",6.9] matches final 6.9 (cut), transcript 3:26 same line. Beat 66 is B076 (house map/timber cabin/stone manor), 68 is the later rotate-into-regions beat. Decision: B077.md's grounded "tokens/boatness ending" line cannot be this beat's narration — it belongs to a later language beat; do not plan B077 around tokens. Wording/duration here are settled cut, unlike that grounded conflict.
2. **Camera frozen; the move is staggered transfer, not a dolly.** `shot_clock.py` poses '66'='66a'='67'=176.8 (identical), and map_clock only advances 0→0.14 across 66→66a. `notes.py` '66a': "Stagger wood, brick and stone transfers from the house cluster. Several stages of the journey are visible at once." So PLAN: hold the B076 house-tip framing, stagger the three material transfers in narration order (wood, brick, stone) with overlapping stages; inventing a camera move would break cut parity. Pulse onsets must be measured on placed Ravi take.
3. **Exact 4/4/4 material set, nominal tiers — not a ranking.** `home_space.py` HOMES = 12 examples, 4 wood / 4 brick / 4 stone, MATERIALS=['wood','brick','stone'], INK wood (136,197,237) brick (170,146,227) stone (204,199,148). Its own comment: material codes "identify nominal groups; their numeric order has no semantic meaning" and tiers "are not ranks." Decision: keep all 12, colour by those INKs, separate into three material directions/tiers without implying stone> brick>wood hierarchy or re-sorting by size/age (that is B078).

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B077.md gaps[1]), grounded tokens-line conflict in B077.md unresolved in that file (claim 1 above is evidence against it, needs Ravi/C pass to purge), ARC-9 open concepts-besides-bricks, live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-274,B077,W,17:11,17:13,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
