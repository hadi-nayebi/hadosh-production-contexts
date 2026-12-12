---
id: N-467
row: CTX-CODE-B028
beat: B028
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:43 EST"
attempts: 1
report: JOB-ctx-code-b028-n467.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:41"
end: "17:43"
branch: muse/sz-jobs
---
# N-467 CODE B028 observe (read-only text, no code run)
ARC intended: ARC-3 2D tilt/lift — canoe+kayak small with long histories, question "which way would their arrows point?" sets up B029 alike-arrows answer. Preflight PASS: sz-jobs plans/context/B028.md + integrated section-zero/b026-030.json B028 block (171.845-178.912) both read as text. Distinct from W wording jobs; this audits JSON nodes/cues vs intended.
CLAIMS (3 load-bearing, 0 duplicates):
1. Question/answer split is correct in JSON: narration/caption match intended exactly, layers bring canoe-set then kayak-set on size line rising into longer-history half + pulse-origin centre pulse as question asked, pulse-canoe-b028 at 172.515 (peak=onset-20ms, "a caNOE" 172.685); arrow-kayak/arrow-canoe nodes are explicitly "(B029)", so answer arrows are withheld from B028. Decision: keep split; player-check only that rise keeps endpoints distinct per visual.notes ("high and left... close together") and hulls clear Longer history plaque (J0027 rest 26px lower, 8px clearance claimed in why) — text cannot prove clearance.
2. Ravi-only voice not provable, default asset is Hadi line: voice-028 time 171.985-178.565 asset="line-b028", voices={hadi:line-b028, ravi:ravi-b028} with no voice_mode in fragment; audio.voice names assets/voice/lines/B028_canoe-and-kayak.wav, not placeholder-ravi/B028_ravi.wav (asset ravi-b028 exists, "Ravi TTS, not Hadi"). Decision: confirm root voice_mode=ravi selector before any PASS; one non-Ravi clip = hard FAIL, never conditional.
3. Context doc stale vs JSON, plan_ready=no stands: B028.md sources_read=0, gaps_open=4, CLOCK no B028 row, STABLE unsynced (gh.py 404), EVENTS empty, Hadi chat unread; JSON meanwhile status="built in system... awaiting Hadi review", purpose + on_screen_text_note both "draft: needs Hadi", on_screen_text=[] despite Longer history plaque existing in scene. Decision: sync B028.md clock/stable/events from JSON 171.845-178.912 and get Hadi purpose/on-screen ratification before plan_ready.
GAPS: player frames rise/plaque clearance, voice_mode selector, Hadi ratification, B028.md sync. gaps_closed=0, plan_ready=no. Never self-reviewed.
STATS: `N-467,B028,CODE,17:41,17:43,2,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
