---
id: N-270
row: CTX-W-B073
beat: B073
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:10 EST"
attempts: 1
report: JOB-ctx-w-b073-n270.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:08"
end: "17:10"
branch: muse/sz-jobs
---

# N-270 W B073 primary observe

ARC: ARC-9 house tour (B06x–B077) returning to boats / ARC-8 purpose, src: hadi-chat 2026-12-11 16:35 ARC-9; 13-arrow rule IN FORCE, src: hadi-chat 2026-12-11 16:47 ARC-13ARROW. Question beat only — patrol answer is B074, must not leak here.

Primary read (text only, no code run): `assets-intake/computer/notes.py` '64', `shot_clock.py`, `review-clock.json`, `review-word-timing.json` beat 64, `render.py` names, `identities.py` palette; `plans/context/B073.md`, `HADI_ARC_20261211-1635.md`, INTAKE_MAP/SOURCE_MAP (grounded voice64/65 = B073/B074; computer/voice64.wav present). final_script B073 same 8:14.5 dur 7.6 (cut): "The houseboat pointed us toward homes. The cutter has a different purpose. Where does the cutter's step point?" B073.md: not in live video, narration raw, gaps: W intake unread (this pass closes), C frames unkeyed, H memory-only.

3 load-bearing claims, 0 duplicates vs B073.md:
1. **Numbering/wording trap — computer beat 64 = B073, but its narration is not final_script's.** `review-clock.json` '64'=7.6s exactly matches final_script B073 7.6 (cut), and INTAKE_MAP maps voice64→B073. Yet `review-word-timing.json` beat 64 line: "Follow the boats into their local map again. The step toward the houseboat led us to homes. Where does the cutter's step lead?" Final_script drops the return-to-local-boats sentence and adds "The cutter has a different purpose." Decision: PLAN must still picture the return (notes.py '64': "Return from the common space to the local boats before the cutter question") even though final narration no longer says it, or "Where does the cutter's step point?" floats with no local map re-established after B071–B072 pull-back. Conversely "different purpose" is a hint only — do not picture/label patrol in B073; that reveal is B074 ("points toward patrol").
2. **Slow return + question hold, not a new move.** `shot_clock.py` poses: '64':159.95 → '65':162.0, i.e. only 2.05 scene-seconds stretched over 7.6s narration — camera mostly holds/settles while the question is asked. Do not invent a fast dolly/orbit for B073; pulses (houseboat/homes, cutter/purpose, step/point) must be measured on placed Ravi take, primary pose clock is shape only. Exit state must leave cutter step readable as an unanswered direction so B074 can follow it to patrol from the same starting point.
3. **13-arrow local boat set, houseboat/cutter as the featured pair.** `render.py` L76 names = exactly 13: canoe, kayak, galleon, yacht, runabout, coracle, longship, carrack, trireme, speedboat, houseboat, hovercraft, cutter — satisfying ARC-13ARROW (labels may be fewer, arrows never). Identity colours `identities.py`: houseboat #efa17e, cutter #bbd180; keep those, highlight houseboat→homes memory first, then transfer attention to cutter without moving/re-sorting the other 11. Re-sorting by purpose already happened earlier (ARC-8); B073 is recall + question, not a second regroup.

Gaps: placed Ravi onsets unmeasured, C cut frames unkeyed (B073.md gaps[1]), grounded/ primary folder not on this machine (only computer/ copy + voice64.wav read; grounded build.md/story-timeline unread), live fragment not re-opened, plan_ready=no, json_writes=0.

STATS: `N-270,B073,W,17:08,17:10,2,3,3,0,0,0,1,pending-review,ravi,0,0,1,no,y`
