---
id: N-357
row: CTX-CODE-B097
beat: B097
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:28 EST"
attempts: 1
report: JOB-ctx-code-b097-n357.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:24"
end: "17:28"
branch: muse/sz-jobs
---

# N-357 CODE B097 observe (read-only text, no scene/player code run)

ARC intended: ARC-12 language space → sentences→paragraph (paragraphs are the main point, still weak per Hadi; book one line; prompt-direction planted in B097a, not here). Src: `sz-jobs/section-zero/jobs/plans/context/B097.md` narration + hadi_direction SENTENCES/ARC-LOCK; N-294 ARC line. 13-arrow rule in force for local views.

Preflight: PASS for text — B097.md read; scene JSON `sz-jobs/.../J0118-values-merge/work128/sc/section-zero/b095-099.json` read, second copy `J0125-p086v082/frag_new/b095-099.json` compared as text. No code/player run; picture claims text-only, not frame-verified. B097.md STABLE: not in live video. (N-294 W-primary blocker stands; this CODE row does not clear it.)

3 load-bearing claims, 0 duplicates vs B097.md/N-294:
1. **The JSON has no picture at all for B097 — voice over an empty fragment.** `nodes:{} signals:{} cues:{} tracks:{}`, `on_screen_text:[]`, `motifs:[]`, although `_readme` claims the fragment owns "the render subtrees / clips / signals / cues this stretch owns" and the visual note requires lantern sentence above the crossing, keeper's arrival below it, a sphere per sentence, and contributions merging into a single paragraph direction. None of that is executable or inherited from a named subtree. Decision: integrating as-is ships Ravi placeholder voice (763.626–771.626, J0118 clock) with no sentences, no spheres, no paragraph direction — the ARC's main-point step is invisible; PLAN must author nodes+cues or explicitly inherit a named prior-stretch subtree.
2. **Three-sentence accounting does not close, and "each sentence its own sphere" breaks the sum it must prove.** B097 narration speaks only two story sentences (lantern, keeper) plus the meta-line "The three sentences together…"; the third (the crossing, B095) is referenced by the visual note ("above the crossing") but no crossing card/node is named or inherited, so "each sentence" is uncountable in-build (2 spheres or 3?). Worse, separate spheres/origins make the three contributions non-comparable, so their merge into "a single paragraph direction" reads as three unrelated plots, not directions adding in one language space — exactly the weak paragraph step Hadi flagged. Decision: one shared plot/origin (or an explicit, labelled transform into it), all three sentence cards present with the crossing carried in by name, paragraph direction shown as their sum; record a Hadi ruling if separate spheres are truly intended.
3. **Two JSON copies disagree on clock by 6.547s, voice variant is unlocked, and no cues key the build.** J0118: B097 763.526–772.126, voice 763.626–771.626. J0125 frag_new: 756.979–765.579, voice 757.079–765.079 (same 8.000s take). Beat `audio.voice` notes "Hadi take of the same wording exists: assets-intake/grounded/takes/voice84.wav" while the placed asset is `ravi-b097` placeholder and no voice_mode lock field pins it — a Ravi-only-sensitive stretch with a documented swap path. `cues:{}` in both copies, so lantern/keeper/"three sentences" onsets are unkeyable. B097.md compounds it: `gaps_open:0 sources_read:0 plan_ready:no` while listing gaps[0..2], purpose "draft: needs Hadi". Decision: name one authoritative copy/clock, lock voice to ravi-b097 in this fragment, add measured sentence onsets from the placed take, fix gaps_open.

Gaps: authoritative copy/clock, placed Ravi sentence onsets, current-cut frames (C pass), grounded/ primary (N-294 blocker stands), player frames (13-arrow count, label legibility), plan_ready=no, json_writes=0. Never self-reviewed; reviewer ravi pending-review.

STATS: `N-357,B097,CODE,17:24,17:28,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
