---
id: N-346
row: CTX-CODE-B086
beat: B086
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:25 EST"
attempts: 1
report: JOB-ctx-code-b086-n346.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:22"
end: "17:25"
branch: muse/sz-jobs
plan_ready: no
json_writes: 0
---

# N-346 CODE B086 observe (read-only text, no code run)

ARC intended: ARC-12 language space — follow one meaning across languages, then translation step house→casa in B086a; route S parallel sheets, same arrows same way, 4 sheets / 2 named, twelve not claimed. Src: `sz-jobs/section-zero/jobs/plans/context/B086.md`; `sz-jobs/section-zero/jobs/B081-086.md` §0.2/§0.6/§0.10/§0.11/§0.13/§1; N-283 (W B086, not duplicated).

Preflight: PASS for text — B086.md read; scene JSON `sz-jobs/section-zero/jobs/jobs/J0118-values-merge/work128/sc/section-zero/b083-086a.json` read as text (B086 beat/assets/audio_runs/nodes/cues). No code/player/generator run; picture claims text-only, not frame-verified. This JSON copy is not shown to be live (B086.md STABLE: not in live video).

3 load-bearing claims, 0 duplicates vs B086.md/N-283:
1. **JSON is voice-only and its own visual note contradicts its own narration.** Whole stretch `nodes:{}`, `signals:{}`, `cues:{}`, `tracks:{}`; B086 `written.on_screen_text: []` — no sheets, arrows, tags, or word labels inventoried. Yet `visual.notes` prescribes "second twelve-language reveal", "gold pair stays visible as both words clear on 'without either name'", and earlier-cut "other ten projections… legible names". The JSON narration contains only sentence 1 ("…from one language to another."); sentence 2 was removed by Arc v4 (B081-086 §0.10), so the word-clear cue has no spoken trigger in this fragment, twelve named maps contradict route S (4 sheets, 2 named, §0a.7), and gold contradicts §0a.9 (boat arrows = boatness colour, no new gold code). Decision: delete/replace the note with route-S sheet state before any builder keys from it; integrating as-is plays Ravi narration over previous stretch leftovers.
2. **JSON clock/duration cannot hold the planned move + settled hand-off.** JSON B086 609.625–614.115 (4.490s), voice-b086 609.725–613.615 (Ravi placeholder 3.890s, gain 0.861, P068 clock), B086a starts immediately 614.115. Plan §1 scene clock is 560.045–565.978 and §0.11 re-times pull-back 559.0–563.0 (4.0s), word exit 563.70–563.895, end ≈564.65; §0.6 requires pull-back settled ≥1.0s before next-stretch move. Copying plan absolute times keys events ~50s before this JSON beat, and a 4.0s pull-back plus ≥1.0s settle does not fit inside the 4.490s JSON beat without starting in B085/carry. Decision: name authoritative clock in B086.md, re-derive pull-back from placed Ravi onsets, and either lengthen B086 or explicitly overlap/ shorten the move — do not copy plan times.
3. **JSON decision/grouping state is stale and will re-open settled questions.** B086 `purpose` = "draft: needs Hadi", `status` = "cut only… Open: #29 why twelve; #30 richer language animation — decide then polish", stretch id `b083-086a` includes B086a in same fragment. But B081-086 §0.2 decides route S by default (not a Hadi question), §0.14 says no taste items from this plan, §0.10 approves inserts and §0.13 groups B083–B086 in `b083-086` with B086a–B086d as the following stretch — so B086's hand-off is to B086a house→casa, not directly to B087 boatness as the old note implies. B086.md frontmatter also says `collection: b086-090`, `gaps_open: 0`, `sources_read: 0` while body lists gaps[0..2] open. Decision: Ravi fixes collection/status/purpose once in B086.md + fragment metadata; only `plan_ready: no` is safe to trust.

Gaps: authoritative clock + placed Ravi word onsets, route-S sheet nodes/labels unbuilt, live/sz-jobs JSON sync, player frames (keep-out/contrast/px-per-frame), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-346,B086,CODE,17:22,17:25,3,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
