---
id: N-455
row: CTX-CODE-B016
beat: B016
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:43 EST"
attempts: 1
report: JOB-ctx-code-b016-n455.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:39"
end: "17:43"
branch: muse/sz-jobs
plan_ready: no
---

# N-455 CODE B016 observe — guide fade applied, cues/voice-mode live outside fragment (read-only text, no code run)

ARC intended: ARC-2 1D one number/size line, order by size, farther right = larger (per N-436/N-215 story map); B016.md stub: TEACHES C016-020-1, SETS UP B017 era problem. 13-arrow rule n/a (pre-local-space tray). Preflight PASS for CODE text: `sz-jobs/.../plans/context/B016.md` (stub, plan_ready no, sources_read 0) + `sz-jobs/.../jobs/b016-020/INSTRUCTION.md` (PLN-b016-020 D1/D2) + live fragment text `ravi-fix/fix689-rebase/live/b016-020.json` read as text; nothing executed/rendered. No SKIP.

3 load-bearing claims, 0 duplicates vs B016.md/N-436 (W primary):
1. **D2 guide entrance is in the JSON exactly, but its cue clock is not.** `ordinal-guide` box [298,409], span size-more→closing-cut, closing tracks y [[size-suppose,0.08],421]→[[size-suppose,0.43],409], opacity [[size-suppose,0.08],0]→[[size-suppose,0.38],1] — verbatim INSTRUCTION step 3 (fade in place, no rim rise, no 2/4/8 cover). But fragment `"cues": {}` and `"tracks": {}`: size-more/size-suppose resolve in root/other fragment, and numerals/equal-unit-rule/folding-rule (D1/D2 other half) are absent here (owners b011-015/root per INSTRUCTION §0). Decision: B016 entrance cannot be verified from this fragment alone; verify needs root cue times + b011-015 numeral fade [[size-suppose,-0.17],1]→[[size-suppose,0.08],0] in player, else guide fade could desync from numeral exit.
2. **Ravi-only is a variant switch, not the default asset — strictness is the whole gate.** Beat 83.412–91.778; audio_runs voice-16 default asset `size-voice` (Hadi) 83.612–91.012 gain 0.8741, `voices.ravi` = ravi-b016 (`placeholder-ravi/voice-16.wav`, tts speed 110) 83.612–90.755 gain 0.871, hadi_held=size-voice. Ravi take ends 0.26s earlier (1.02s hold to beat end vs 0.77s). One non-Ravi clip = hard FAIL, so if root fallback is non-strict B016 plays Hadi; CODE/verify must audit the resolved clip in player, not this fragment's intent. Placeholder status must stay explicit.
3. **Beat metadata is stale draft, contradicting implemented motion — do not spec from it.** purpose/visual/audio all "draft: needs Hadi"; visual.notes say "Bring in the wooden ruler… slider indicates increasing size" and layer why says guide "slides in", but code fades guide in place (claim 1) and index/stops are ordinal-guide children (stops x 132/660, ordinal-index span size-more→[recap-and,1.09]). on_screen_text lists 2/4/8 + canoe/yacht/galleon yet numerals live outside fragment. Decision: metadata cleanup is a DOC job; PLAN must cite INSTRUCTION D1/D2 + node ids, not beat notes, or it will reintroduce slide-in/rim crossing.

Gaps: root cue resolution + b011-015 D1/D2 halves unverified, resolved Ravi clip/player frames unverified, B016.md full C pass not run (stub), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-455,B016,CODE,17:39,17:43,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
