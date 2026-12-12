---
id: N-461
row: CTX-CODE-B022
beat: B022
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b022-n461.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:39"
end: "17:41"
branch: muse/sz-jobs
---
# N-461 CODE B022 observe (read-only text, no code run)
ARC intended: ARC-3 2D tilt/lift — second axis motivated by galleon history question; B022 poses, B023 answers (up=longer history/down=recent). Preflight PASS: sz-jobs plans/context/B022.md + integrated section-zero/b021-025.json B022 block (131.512-139.245) both read as text. Distinct from N-238 (W primary wording/labels); this audits JSON nodes/cues vs intended.
CLAIMS (3 load-bearing, 0 duplicates):
1. Cue order in JSON matches question logic, layer-list order does not: size-axis-galleon draw 131.737-132.187, galleon-circle time 132.287-134.447 (224x92 path, dark+amber strokes), size-column revealUp 134.517-135.550, ring from 134.500. But B022 visual.layers lists column layer before circle layer. Decision: trust node times, not layer order, in any retime; verify in player trace->orbit/ring->column, galleon x fixed (notes: width position fixed, point to depth).
2. Boundary leak to verify: history-axis node why="(B023)" but time starts 138.55, i.e. 0.695s before B022 ends (139.245) and 0.03s before voice-022 ends (131.48-138.58), while B022 on_screen_text=["Size"] only. If axis/labels are visible that early, B023's direction is pre-revealed inside the question beat. Decision: frame-check 138.5-139.3; either document as intentional lead-in in B022.md or shift axis start to >=139.245. Not PASS from text alone.
3. Context doc stale vs JSON, plan_ready=no stands: B022.md sources_read=0, gaps_open=4, CLOCK no row, STABLE unsynced, EVENTS empty; JSON meanwhile status="built in system... awaiting Hadi review", purpose + on_screen_text_note both "draft: needs Hadi", audio.voice names generic B022_think-about-the-galleon.wav while voice-022 voices={hadi:line-b022, ravi:voice-b022-ravi} with no voice_mode in fragment. Decision: sync B022.md clock/stable/events from JSON and confirm Ravi-only selector elsewhere before any PASS; CODE text cannot prove zero non-Ravi voice.
GAPS: player frames 138.5-139.3, voice_mode/Ravi-only selector, Hadi purpose/on-screen ratification, B022.md sync. gaps_closed=0, plan_ready=no. Never self-reviewed.
STATS: `N-461,B022,CODE,17:39,17:41,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
