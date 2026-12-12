---
id: N-369
row: CTX-CODE-B109
beat: B109
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:28 EST"
attempts: 1
report: JOB-ctx-code-b109-n369.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:25"
end: "17:28"
branch: muse/sz-jobs
---

# N-369 CODE B109 observe (read-only text, no code run)

ARC intended: final beat — attention learned by predicting next word (named, not taught), then step back out of the computer; ending choice is Hadi's (B109.md hadi_direction ENDING: B108/B109 wording Ravi-drafted, Hadi to judge in context; P096 A/B/C alternates unpicked). CUT-FLOOR: camera = cut's moves only.

Preflight: PASS for text — `plans/context/B109.md` read; scene JSON `J0118-values-merge/work128/sc/section-zero/b102-107.json` B109 entry read (B108-B109 appended there, filename kept), second copy `J0125-p086v082/frag_new/b102-107.json` compared as text; `J0107-voice-timeline/timeline.json`, `P062-full-video/final_script.json`, P096 ending docs grep-read. No code/player run; picture claims text-only. B109.md STABLE: not in live video.

3 load-bearing claims, 0 duplicates vs B109.md:
1. **No picture exists for the film's final beat — the exit shot is one unimplemented sentence.** Whole fragment `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]`. Visual note: "Threads settle; the camera pulls back out of the CRT to the workshop." The threads are B108's, equally unimplemented; no CRT/workshop node, plate, or inherited subtree is named, and a pull-back is a new camera move that CUT-FLOOR only permits if sourced from the cut (P096 docs call it a B048 rhyme; the JSON does not). Decision: PLAN names the source plate/move (B048 reverse or cut move), thread-settle keyed to "again and again", pull-back keyed to "step back out", end pose + music settle specified — or B109 ships as Ravi placeholder voice (822.878–833.358) over nothing, as the last thing the viewer sees.
2. **The JSON silently pre-empts Hadi's ending pick.** It locks one B109 (822.778–836.258, Ravi placeholder, "no Hadi take of the current wording") while P096 A/B split it into B109a/B109b with different wording and picture (prediction loop + shrinking error; "Words became numbers…") and C shortens it — none picked, and B109.md says Hadi judges wording in context. P096 docs also still claim "no b108-109 fragment exists; B108/B109 script-only, no starts," false against this JSON. Decision: mark JSON B109 as default-proposal only pending Hadi's A/B/C pick; correct P096 observe state; do not record voice/picture against unpicked wording.
3. **Three clocks disagree; runtime math built on them is stale.** J0118 B109 start 822.778/end 836.258 (13:56.3); J0125 copy 816.231–829.711 (6.547s earlier, same 13.48s span); J0107 timeline start 812.288 — 10.49s before J0118, ≈ one B108 line, so timeline and fragment cannot both place the voice. `final_script.json` still budgets B109 `dur:8.4` vs measured 10.480s line + 3.00s gap. No cues in either copy, so "predicting"/"step back out" onsets are unkeyable. Decision: name one authoritative copy/clock, re-sum total runtime from measured takes before any cap claim, add measured word cues from the placed take.

Gaps: Hadi ending pick + wording ratification, exit-shot source plate/move, authoritative copy/clock, placed-take word onsets, current-cut frames (C pass), player frames (end pose, settle), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-369,B109,CODE,17:25,17:28,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
