---
id: N-469
row: CTX-CODE-B030
beat: B030
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:44 EST"
attempts: 1
report: JOB-ctx-code-b030-n469.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:41"
end: "17:44"
branch: muse/sz-jobs
---
# N-469 CODE B030 observe (read-only text, no code run)
ARC intended: 2D direction/likeness — direction shows canoe/kayak alike in more than one way (size+history), sets up B031 vessel expansion. Preflight PASS: sz-jobs plans/context/B030.md + integrated section-zero/b026-030.json B030 block (188.245-195.878) both read as text. Distinct from prior CTX-CODE-B030 review (twodrev points/guides); this audits live JSON nodes/cues vs intended.
CLAIMS (3 load-bearing, 0 duplicates):
1. Gathering cue mistimed vs narration: pulse-kayak/pulse-canoe 187.433-188.433 start 0.812s before B030 (188.245) and end before take-30 voice starts (188.515); pair-ellipse 188.400-191.067 ends 3.768s before voice ends (194.835), so "alike in more than one way" lands with no ring/pulse holding the pair, contradicting visual.notes "Hold the canoe and kayak directions through the approved comparison." Decision: frame-check 187.4/191.1/194.8; extend ellipse to ~194.8 or document intentional early gather; not PASS from text.
2. Boundary + wording drift: B030 audio.clips=[take-30, voice-031] and voice-031 starts 195.713, 0.165s before B030 ends (195.878) — B031 line leaks into B030 tail. Three narrations coexist: B030.md/cut "With a direction, we can see that the canoe and kayak are alike in more than one way", JSON written.narration "With one number we could compare size. With directions we can see when words are alike in more than one way.", twodrev older sentence (already OPEN). Decision: pick canonical line, sync caption/B030.md, move voice-031 clip listing/start to B031 or document lead-in.
3. plan_ready=no stands, Ravi-only unprovable from fragment: B030.md sources_read=0, gaps_open=6, CLOCK no row, STABLE unsynced, EVENTS empty; JSON status="built in system... awaiting Hadi review", purpose + on_screen_text_note both "draft: needs Hadi", take-30 voices={hadi:take-30, ravi:ravi-b030} with no voice_mode in fragment, plane-labels prop cited in layers but no such node id in file (grep: only layer ref). Decision: sync B030.md clock/stable/events from JSON, confirm Ravi-only selector + plane-labels node elsewhere before any PASS; CODE text cannot prove zero non-Ravi voice.
GAPS: player frames 187.4-195.9, canonical narration, voice_mode/Ravi-only selector, plane-labels node, Hadi purpose/on-screen ratification. gaps_closed=0, plan_ready=no. Never self-reviewed.
STATS: `N-469,B030,CODE,17:41,17:44,3,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
