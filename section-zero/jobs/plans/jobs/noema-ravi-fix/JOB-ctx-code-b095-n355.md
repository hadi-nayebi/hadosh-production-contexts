---
id: N-355
row: CTX-CODE-B095
beat: B095
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:25 EST"
attempts: 1
report: JOB-ctx-code-b095-n355.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 2}
start: "17:23"
end: "17:25"
branch: muse/sz-jobs
---

# N-355 CODE B095 observe (read-only text, no code run)

ARC intended: ARC-15 directions keep producing — phrases → sentence (B095) → purpose/paragraph/book; sentence direction must carry the crossing, not boat-only. Src: `plans/context/B095.md` narration + SENTENCES/ARC-LOCK; N-292 ARC line. 13-arrow rule does not force 13 spheres in this language-space beat (N-292 claim 3).

Preflight: PASS for text — B095.md read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b095-099.json` (232 lines) read, `J0125-p086v082/frag_new/b095-099.json` (257 lines) diffed as text. No code/player run; picture claims text-only, not frame-verified. B095.md STABLE: not in live video, plan_ready:no.

3 load-bearing claims, 0 duplicates vs B095.md/N-292:
1. **The JSON has no executable picture for B095 — Ravi voice over an empty fragment.** `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]`, `motifs:[]`, despite `_readme` claiming this fragment owns the stretch's render subtrees/clips/signals/cues and status "cut only (rebuild as-is)". The visual note's plot-right + phrase-groups-left + sentence sphere/ray has zero nodes, labels, or named inherited subtree to supply any of it. Decision: integrating as-is ships placeholder voice (749.667–756.187, J0118 clock) with no phrases, no meeting point, no sentence ray; PLAN must author nodes+cues+labels or explicitly inherit a named prior subtree — "rebuild as-is" status must not be read as buildable.
2. **The one build instruction present encodes the defective staging, with no sequencing mechanism to save it.** Visual note: "a direction under each word and then one below each phrase" = 5 word directions ("The boat" + "crossed the lake") + 2 phrase directions + 1 sentence sphere/ray, while `cues:{}`/`tracks:{}` provide no reveal order and `on_screen_text:[]` ("not frame-verified; other labels not inventoried") doesn't even inventory the phrase-group text the note requires on the left. Built literally and simultaneously this is the D10 tiny-spheres failure N-292 flagged from the cut side; here the CODE side shows nothing in the fragment stages, caps, or labels it. Decision: PLAN must replace the note with a staged ≤3-new-elements build (phrase directions → sentence sphere/ray) with inventoried phrase labels and measured cues, or record a Hadi ruling keeping word-level directions.
3. **Copies disagree on clock and voice schema; neither keys the phrase-meet.** J0118: B095 749.567–756.687, voice 749.667–756.187 (6.520s + 0.60 gap). J0125 frag_new: 743.02–750.14 (6.547s earlier, same duration) and adds `voices:{hadi:null, ravi:"ravi-b095", previous:null}` absent in J0118, whose `voice_mode` instead reads "ravi (hadi take exists… P063 adds the hadi variant)" pointing at `assets-intake/grounded/takes/voice82.wav` — an unlocked variant path in a Ravi-only-sensitive stretch. No cues in either copy, so "crossed the lake" / "carry the crossing" onsets are unkeyable. B095.md compounds it: `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2]. Decision: name one authoritative copy/clock, lock voice_mode=ravi with no hadi variant in this fragment, add measured phrase-meet/sentence-ray cues from the placed take, fix gaps_open.

Gaps: authoritative copy/clock, placed Ravi word onsets, current-cut frames (C pass), grounded/ primary (N-292 blocker stands), player frames (sphere count, label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-355,B095,CODE,17:23,17:25,2,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
