---
id: N-348
row: CTX-CODE-B088
beat: B088
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:25 EST"
attempts: 1
report: JOB-ctx-code-b088-n348.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:22"
end: "17:25"
branch: muse/sz-jobs
---

# N-348 CODE B088 observe (read-only text, no code run)

ARC intended: ARC-12 language space / dictionary — a definition must land on the same direction, covered headword so viewer guesses 'boat' first (B088.md hadi_direction DICTIONARY); B088 itself only reads the definition ("A vessel made to travel on water.") then plants "Each word brings its own direction." Summing/landing is B089 ("Together, they point back…"), not B088. 13-arrow rule in force for local views.

Preflight: PASS for text — `plans/context/B088.md` read (STABLE: not in live video; narration raw src:none; gaps W unread/C unkeyed/H memory-only); scene JSON `J0118-values-merge/work128/sc/section-zero/b088-092b.json` and `J0125-p086v082/frag_new/b088-092b.json` read as text. No code/player run; picture claims text-only, not frame-verified. N-285 W was SKIP/blocked (0 claims), so no duplication from it.

3 load-bearing claims, 0 duplicates vs B088.md/N-285:
1. **JSON has no picture for B088 — voice over an empty fragment.** Both copies: `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]`, `motifs:[]`. The visual note promises "Reveal the definition word by word as it is read. Give its words their individual direction symbols after the second sentence starts" — zero nodes/cues/labels implement word reveal, per-word symbols, or the second-sentence trigger, and no 13-arrow local space is represented. Decision: integrating as-is ships Ravi placeholder voice (4.44s) with no definition text, no direction symbols; PLAN must author nodes+cues keyed to measured word/second-sentence onsets or explicitly inherit a named prior subtree — neither recorded.
2. **Two copies disagree on the clock by 6.547s; neither keys the pulses.** J0118: B088 647.466–652.506, voice 647.566–652.006, no `voices` map. J0125 frag_new: 640.919–645.959, voice 641.019–645.459, adds `voices:{hadi:null,ravi:ravi-b088,previous:null}`. Same 5.04s duration, shifted; no cues in either, so definition-word and "Each word…" onsets are unkeyable and picking the wrong copy misplaces the stretch. Decision: name one authoritative copy/clock before PLAN; add measured cues from placed Ravi take.
3. **Covered-headword guess and comment #33 are unresolved in the build field.** DICTIONARY intent: covered headword, viewer guesses 'boat' first — JSON visual note never mentions a headword, cover, or guess hold, and no label/node exists for it; status simultaneously says Doc verdict "Strong" and open Hadi comment #33 ("a vessel made to travel on water" confusing — deferred, out of scope), purpose "draft: needs Hadi". A builder following the note reveals the definition with nothing to guess against, and may sum the symbols early, collapsing B089's landing. Decision: record #33 ruling, stage covered headword + guess hold before/at definition reveal, keep symbols individual-only in B088 (no bracket/sum/landing until B089).

Gaps: authoritative copy/clock, placed Ravi word onsets, C cut frames, #33 ruling, player frames (13-arrow count, label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-348,B088,CODE,17:22,17:25,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
