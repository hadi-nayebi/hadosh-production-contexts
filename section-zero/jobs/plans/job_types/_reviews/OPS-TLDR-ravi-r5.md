# OPS-TLDR review r5 — Ravi, 2026-12-15
type: OPS-TLDR v6
Noema-written, reviewer Ravi stream tldr1522c-5; convergence round (r-821/r-828): r4 verdict was accept with no change lines, so this round is regression of both deliverable checks verbatim plus broken-edge check. Planted inputs in ~/workspace/scratch/tldr1522c/ops-tldr/ (run.py extracts both checks from front matter and substitutes placeholders; deliverable 1 run with cwd ~/workspace/section-zero/repo so FETCH_HEAD resolves, good item commit = FETCH_HEAD 7594c3af6cf266733ab6701e7ebf0c4c85b88566; deliverable 2 run from ~/workspace/section-zero/polish so plans/core/jobs/note_check.py resolves, scratch note dir created and removed after).

## Prior lines vs v6
r4 had no change lines (accept on v5). v6 delta is deliverable 2 / step 3: the hq note is now proven by note_check.py (header, exact instance line, result >=3 words) instead of mere non-emptiness — regression below shows the stronger check passes good input and refuses missing/short/wrong-instance notes, no regression.
Broken edge: every named producer exists in ASSIGNMENT.md (OPS-COMMS row 90, OPS-INSTANCE-CREATE row 85, OPS-PLAN-DAY row 83, OPS-PLAN-HOUR row 84) and plans/core/jobs/note_check.py exists and runs inside deliverable 2 (good note exit 0, missing note exit 3) — no consumer names a missing producer, proven by the runs below.

step 1: start stamp written to activity_record, git fetch then merge-base --is-ancestor per prev_commits sha against FETCH_HEAD, not-landed commit named and re-landed before new work — runs in a git checkout.
step 2: continuous work block >=20 min looping until >=80% active or queue empty, each item committed and stamped, ceremony excluded from items — runs as written.
step 3: report last <=5 lines with [TLDR · TIER] prefix and active/idle minutes, tts audio to recorded path, hq note header/instance/result lines proven by note_check.py, seal with readback — runs.

deliverable 1: activity jq (elapsed/active/80%-or-empty-queue/ISO stamps/40-hex commit/audio path) + non-empty audio + commit ancestry of FETCH_HEAD — planted-fail: good 21/25 exit 0; active 30 > elapsed 25 exit 1; idle 10/25 queue 3 exit 1 (queue 0 exit 0 by design); stamp "14:00" exit 1; bbbb… fake commit exit 1; zero-byte audio exit 1.
deliverable 2: report line-1 [TLDR prefix, MINIMAL|STANDARD|FULL tier, <=5 lines, plus note_check.py on the submit note — planted-fail: 3-line STANDARD report with good note exit 0; 7-line report exit 1; missing bracket exit 1; tier LOUD exit 1; prefix on line 2 exit 1; missing note exit 3; result "done" (under 3 words) exit 3; wrong instance header exit 3.

standards: structure S1 (every decision lives in JSON/assets, report is last line of real work) — exists in STANDARDS.draft.json; the 80% bar and 5-line cap are Hadi rulings carried in the type as contract, not per-video standards.
deps: OPS-COMMS (other lead inbox), OPS-INSTANCE-CREATE (queue state), OPS-PLAN-DAY and OPS-PLAN-HOUR (approved plan) — all exist in ASSIGNMENT.md; prev_commits come from the previous run of this type.

## Four lenses
category: lead wake contract, 25 min estimate bucket 30 kill 60, one lead one cron — fits; retire-vs-keep stays a declared HELD decision.
video-agnostic: clean; no film names or numbers, all paths instance fill.
compartment: none — ops wake, correct.
information flow: ops; activity proven from git ancestry and stamps rather than self-report, report and note come last.

verdict: accept
