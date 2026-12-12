---
id: N-272
row: CTX-W-B075
beat: B075
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:13 EST"
attempts: 1
report: JOB-ctx-w-b075-n272.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:11"
end: "17:13"
branch: muse/sz-jobs
---

# N-272 W B075 primary observe

ARC: ARC-9 house tour (B06x–B077) / ARC-8 purpose kinds inside a family, src: hadi-chat 2026-12-11 16:35 ARC-9; 13-arrow rule IN FORCE, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW. Preflight: primary reachable (`assets-intake/computer/` present, text-only read, no code run).

Primary read: `assets-intake/computer/notes.py` '65a', `shot_clock.py`, `review-clock.json`, `review-word-timing.json` beat 65a, `purpose_return.py` groups/colors, `render.py` L76 names; `plans/context/B075.md`, final_script B075/B075a/B076. B075.md: not in live video, narration raw, gaps W unread (this pass closes), C frames unkeyed, H memory-only. final_script B075 start 507.99 dur 5.5 (est>cut): "The other boats give us steps of their own. Some point toward sport, others toward transport."

3 load-bearing claims, 0 duplicates vs B075.md:
1. **Numbering trap — B075 = computer beat 65a, not 66.** `review-word-timing.json` 65a line is word-for-word final_script B075; `voice65a.wav` present; `review-clock.json` '65a'=5.27s vs final 5.5 (est>cut, so re-time to placed Ravi take, do not assume 5.5). Beat '66' is already the house-map recall (= B076). Anyone mapping B075→66 by arithmetic imports the wrong scene. B075a (kinds line, final dur 5.2, kind=new) has no computer counterpart at all.
2. **Purpose assignment is fixed data, and it smuggles a 14th vessel.** `purpose_return.py` L16 groups over `render.py` L76 13 names: sport = canoe/kayak/yacht/runabout/speedboat (5), transport = galleon/coracle/carrack/hovercraft (4), patrol = longship/trireme/cutter (3), home = houseboat (1); colors sport (168,121,214), transport (167,211,115), patrol (230,183,94), home (111,197,234). But L19-21 appends 'cruise ship' (home) — "joins the purpose comparison only" — making 14 vessels on screen. Decision for PLAN/Ravi: do not import cruise ship silently; ARC-13ARROW keeps exactly the 13 arrows, so either drop it (home stays houseboat alone, matching B073/B074) or get explicit ratification. Also note coracle→transport and longship/trireme→patrol are the primary's assignments, not to be re-sorted by intuition.
3. **B075 carries the flight out; inserted B075a breaks its timing.** `notes.py` '65a': "Keep the patrol path in view as sport and transport develop. Smaller, paler copies follow their own measured displacements." `shot_clock.py` poses '65a':167.6 → '66':176.8 = 9.2 scene-seconds inside 5.27s narration, then frozen at 176.8 through '66'/'66a'/'67' — i.e. B075 is the big move landing at the house-mean pose B076 recalls from (`purpose_return.py` docstring: "…and the flight to the house mean"). Final script inserts new B075a (5.2s) between B075 and B076 with no primary hold: PLAN must add a genuine hold/settled kinds tableau there, not stretch the 9.2-unit flight over ~10.7s, and exit B075 with patrol path still visible plus sport/transport copies readable for B075a's "smaller directions sort them into kinds."

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B075.md gaps[1]), cruise-ship keep/drop unratified, B075a hold undesigned, live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-272,B075,W,17:11,17:13,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
