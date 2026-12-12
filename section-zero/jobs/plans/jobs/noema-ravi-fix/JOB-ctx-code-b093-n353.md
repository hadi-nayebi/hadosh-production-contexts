---
id: N-353
row: CTX-CODE-B093
beat: B093
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:27 EST"
attempts: 1
report: JOB-ctx-code-b093-n353.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:23"
end: "17:27"
branch: muse/sz-jobs
---

# N-353 CODE B093 observe (read-only text, no code run)

ARC intended: ARC-12 language space / dictionary — one word changed ("travel on"→"store"), same vessel/water, direction moves to container; calculator naming is B094, not here. Src: `plans/context/B093.md` narration + hadi_direction DICTIONARY; N-290 ARC line. 13-arrow rule in force for local views.

Preflight: PASS for text — B093.md read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b093-094d.json` (271 lines) read, second copy `J0125-p086v082/frag_new/b093-094d.json` (301 lines) diffed as text. No code/player run; picture claims text-only, not frame-verified. B093.md STABLE: not in live video.

3 load-bearing claims, 0 duplicates vs B093.md/N-290:
1. **The JSON has no picture at all for B093 — voice over an empty fragment.** `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]` ("not frame-verified; other labels not inventoried"). The visual note's promise — existing definition card, replace "travel on" with "store", container ray to another part of the same plot — has zero executable nodes/cues/labels in either copy, and no named inherited subtree supplies the card/boat ray it claims to reuse. Decision: integrating as-is ships Ravi placeholder voice (677.16–685.159, J0118 clock) with no definition, no word swap, no ray divergence; PLAN must author nodes+cues or explicitly inherit a named prior-stretch subtree.
2. **Visual note contradicts the control experiment it must prove: "its own sphere" vs "same plot".** Note: "The new input appears with its own sphere and the resulting container ray goes to another part of the same plot." A second sphere/origin breaks the same-space comparison (same vessel, same water, only job changed → direction moved) and pre-empts B094d's sketch caveat in this same fragment ("each category gets its own starting point. A real model uses one") — viewer cannot tell whether the ray moved because of "store" or because a new space was spawned. Decision: one shared sphere/plot, boat ray held, only "store" + container ray change; delete "own sphere" from the build field or record a Hadi ruling for it.
3. **Two JSON copies disagree on clock and voice schema; neither keys the swap.** J0118: B093 677.06–685.659, voice 677.16–685.159. J0125 frag_new: 670.513–679.112 (6.547s earlier, same 8.599s duration) and adds `voices:{hadi:null, ravi:"ravi-b093", previous:null}` absent in J0118, whose `voice_mode` instead reads "ravi (hadi take exists… P063 adds the hadi variant)" — an unlocked variant path in a Ravi-only-sensitive stretch. No cues in either copy, so say-"store"/say-"container" onsets are unkeyable. B093.md compounds it: `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2]. Decision: name one authoritative copy/clock, lock voice_mode=ravi with no hadi variant in this fragment, add measured store/container cues from the placed take, fix gaps_open.

Gaps: authoritative copy/clock, placed Ravi word onsets, current-cut frames (C pass), grounded/ primary (N-290 blocker stands), player frames (13-arrow count, label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-353,B093,CODE,17:23,17:27,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
