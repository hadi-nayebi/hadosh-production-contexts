---
id: N-271
row: CTX-W-B074
beat: B074
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:13 EST"
attempts: 1
report: JOB-ctx-w-b074-n271.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:11"
end: "17:13"
branch: muse/sz-jobs
---

# N-271 W B074 primary observe

ARC: ARC-9 house tour (B06x–B077) returning to boats / purpose, src: `plans/context/HADI_ARC_20261211-1635.md` L32 (hadi-chat 2026-12-11 16:35 ARC-9); 13-arrow rule IN FORCE, src: same file L4/L48 (hadi-chat 2026-12-11 16:47 ARC-13ARROW). Patrol-answer beat answering B073's cutter question; sport/transport answer is B075, must not leak here.

Primary reachable (text only, no code run): `assets-intake/computer/notes.py` '65'/'65a', `shot_clock.py`, `review-clock.json`, `review-word-timing.json` beat 65, `frame_review.py`, `purpose_return.py`, `render.py` names, `identities.py` palette; `plans/context/B074.md`, `HADI_ARC_20261211-1635.md`, INTAKE_MAP (grounded voice64/65 = B073/B074; computer/voice65.wav present). final_script B074 same 8:22.1 dur 5.9 (est>cut): "At the same starting point, the cutter's step points toward patrol. Its job explains the difference." B074.md: not in live video, narration raw, gaps: W intake unread (this pass closes), C frames unkeyed, H memory-only, grounded barco line mismatch open.

3 load-bearing claims, 0 duplicates vs B074.md:
1. **Mechanism trap — final narration drops the carry-back that makes the answer readable.** Computer beat 65 = B074 (INTAKE_MAP voice65→B074), but `review-word-timing.json` beat 65 line: "Follow the step from boatness to the cutter. Carried back to the common origin, it points toward patrol." Final_script compresses this to "At the same starting point…" and adds "Its job explains the difference." Decision: PLAN must still picture the parallel copy of the boatness→cutter step carried back to the common origin, then read its direction as patrol from there — "same starting point" is that origin, not the cutter's tip. Labelling "patrol" at the cutter alone would teach the wrong geometry (a place, not a direction from the shared origin). `purpose_return.py` confirms the construction: patrol base point = `origin + pts[cutter]*2.` (patrol/cutter factor 2.), i.e. the cutter displacement doubled out from the origin.
2. **Near-realtime travel, answer lands late — unlike B073's hold.** `review-clock.json` '65'=5.833s ≈ final_script 5.9 (est>cut), and `shot_clock.py` poses '65':162.0 → '65a':167.6, i.e. 5.6 scene-seconds over ~5.8s narration (vs B073's 2.05 over 7.6). `frame_review.py` keys '65' at .66 as "Cutter and the patrol direction" — the patrol reveal is a late-beat arrival after following/carrying the step, not an opening label. Do not front-load patrol text; pulses (same starting point / points toward patrol / job explains) must be measured on placed Ravi take, primary pose clock is shape only.
3. **Scope trap — primary '65' note spans two final beats; B074 is cutter/patrol only.** `notes.py` '65': "Overlapping offsets lead from three boats to their purpose clusters" and '65a': "Keep the patrol path in view as sport and transport develop." Final_script splits this: B074 = cutter→patrol only, B075 = other boats→sport/transport. Decision: stage only the cutter offset in B074, keep its patrol path visible into B075, and do not reveal sport/transport clusters early or the B075 line has nothing to discover. Constraint while staging: `render.py` L76 names = exactly 13 boats (…houseboat, hovercraft, cutter) per ARC-13ARROW — arrows never drop even though only cutter is featured; cutter identity colour `identities.py` #bbd180, patrol group colour in `purpose_return.py` (230,183,94) is a different layer — do not recolour the cutter arrow patrol-gold and lose its identity.

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B074.md gaps[1]), grounded barco-line mismatch vs B074 narration still open (B074.md gaps[grounded]; needs C pass — not settled here), live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-271,B074,W,17:11,17:13,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
