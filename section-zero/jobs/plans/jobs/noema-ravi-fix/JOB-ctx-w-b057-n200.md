---
id: N-200
row: "0057"
beat: B057
family: W
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 16:53 EST"
attempts: 2
report: JOB-ctx-w-b057-n200.md
review: {reviewer: ravi, ok: ?, wrong: ?, effective: pending-review, sourced_items: 6, minutes: 1}
start: "16:52"
end: "16:53"
branch: muse/sz-noema-ctx
---
# B057 W observe — primary read (supersedes N-121 blocker)
PRIMARY READ: assets-intake/computer/ Direction-section-transcript.txt:19, Direction-review.srt:96-103, review-word-timing.json beat '52', notes.py:20-21, render.py:202, voice52.wav (ffprobe 5.400s). Computer beat 52 = film B057 (offset +5); do not confuse with computer beat 57 (house concept = film B062).
CLAIMS (max load-bearing, primary-cited):
1. Narration exact, primary: "Our workshop map had a limit. The houseboat and the cutter came close on size, age, and speed." transcript:19 = SRT 70.207-75.647 = word-timing start 70.107. Film placed 373.485-379.782 (N-121) — clocks differ, never mix.
2. Word onsets (computer clock, for pulse retime): houseboat 72.157, cutter 72.767 (0.61s apart), size 73.807, age 74.357, speed 74.857. src review-word-timing.json beat 52. Pulse peak = onset-20ms in film clock after offset mapping; verify against Ravi take, not assumed.
3. Picture intent primary: "Recover the workshop speed view. Identify houseboat and cutter at their neighboring tips. Reveal size, age and speed in sequence on the recorded words. End before purpose regrouping." notes.py:20-21. Labels houseboat offset (-82,36), cutter (81,38) render.py:202.
4. "age" is primary spoken word (transcript/SRT/timing all age) — plaque "History" mismatch is film-side defect, not source drift. Decision needed: re-take "history" or relabel plaque "Age"; until decided plan_ready=no.
5. Voice primary voice52.wav 5.400s exists locally now; film Ravi placeholder 5.400s (N-121) matches duration. Ravi-only identity still needs listen/audit, not duration.
6. Continuity: next computer beat 53 holds pair + measurement references (notes.py:22) = film B058 purpose setup; B057 must end before regrouping.
GAPS: history-vs-age decision (owner Ravi/Hadi); pulse onsets on Ravi film take unverified; purpose/on_screen_text draft (N-121); live fragment not re-verified this job.
HADI: none B057-specific in primary read; none invented.
EFFECTIVE TEST: primary blocker from N-121 closed (gaps_closed=1); decision-changed: age is source truth, History plaque is defect. Pending Ravi review, never self-review.
STATS: N-200,B057,W,16:52,16:53,1,6,6,0,0,0,1,pending-review,ravi,0,0,1,no,y
