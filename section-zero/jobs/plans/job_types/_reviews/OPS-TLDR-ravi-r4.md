# OPS-TLDR review r4 — Ravi, 2026-12-15
type: OPS-TLDR v5
Noema-written (ASSIGNMENT row 88, phase 2), reviewer Ravi stream rev-4; convergence round (r-821): r3 change lines (written against v3) rechecked + regression of both checks. Planted inputs in ~/workspace/scratch/revpile/OPS-TLDR/ (activity records good/over/idle/idle-empty/noniso/fakecommit/emptyaudio, a.mp3/empty.mp3, reports rep/rep-long/rep-nobr/rep-tier, note TL-1). Deliverable 1 run via runrepo.py with cwd ~/workspace/section-zero/repo (needs a git checkout with FETCH_HEAD; good item commit = the mirror's FETCH_HEAD 65809c1e); deliverable 2 via ~/workspace/scratch/revpile/w4run.py from ~/workspace/section-zero/polish.

## Prior change lines vs v5
r3 activity checker: DONE — deliverable 1 refuses active>elapsed (over.json exit 1), idle <80% with queue left (idle.json 10/25 exit 1), non-ISO stamps (noniso exit 1), commit not in git at remote head (fake 40-hex exit 1 via cat-file + merge-base --is-ancestor FETCH_HEAD), empty audio (emptyaudio exit 1); good exit 0, idle with queue_remaining 0 exit 0 by design.
r3 report check: DONE — deliverable 2 anchors [TLDR on line 1, tier MINIMAL|STANDARD|FULL, wc -l <= 5: rep exit 0, 7-line report exit 1, no bracket exit 1, tier LOUD exit 1.
r3 landed verification: DONE — step 1 runs git fetch then merge-base --is-ancestor per <prev_commits> sha against FETCH_HEAD, names a not-landed commit in the report and re-lands before new work.

step 1: Start stamp to activity_record, git fetch + merge-base check of prev_commits, re-land path named, target_files resolved — runs in a git checkout.
step 2: Continuous work block >=20 min until 80% active or queue empty, each item committed and stamped, ceremony excluded — runs.
step 3: Report last <=5 lines with [TLDR · TIER] and active/idle minutes, tts speak audio to the recorded path, seal with readback — runs.

deliverable 1: activity record jq + audio + commit ancestry — planted-fail: good 21/25 exit 0; active 30 > elapsed 25 exit 1; 10/25 with queue 3 exit 1; stamp "14:00" exit 1; bbbb… commit exit 1; zero-byte audio exit 1.
deliverable 2: report line-1 prefix/tier/length + note non-empty — planted-fail: 3-line STANDARD report exit 0; 7 lines exit 1; missing [TLDR prefix exit 1; tier LOUD exit 1.

standards: structure S1 (decisions in files/JSON, report is the last line of real work) — exists in STANDARDS.draft.json; the 80% bar and 5-line cap are Hadi rulings carried in the type as contract, not per-video standards.
deps: OPS-COMMS (other lead inbox), OPS-INSTANCE-CREATE (queue state), OPS-PLAN-DAY and OPS-PLAN-HOUR (approved plan) — all exist in ASSIGNMENT.md; prev_commits come from the previous run of this type.

## Four lenses
category: lead wake contract, 25 min bucket 30 kill 60, one lead one cron — fits; retire-vs-keep stays a declared HELD decision.
video-agnostic: clean; no film names, paths all instance fill.
compartment: none — ops, correct.
information flow: ops; activity is proven from git ancestry and stamps rather than self-report, and the report comes last.

verdict: accept
