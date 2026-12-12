---
id: N-412
row: DOC-FRAG-DIFF
beat: B083-B109
family: DOC
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:36 EST"
attempts: 1
report: JOB-doc-frag-diff-n412.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:32"
end: "17:36"
branch: muse/sz-jobs
plan_ready: no
---

# N-412 DOC frag_new vs J0118 content diff beyond voice lock

Read-only grep/read of the 7 paired fragments (`J0125-p086v082/frag_new/*.json` vs `J0118-values-merge/work128/sc/section-zero/` same names: b083-086a, b086b-087, b088-092b, b093-094d, b094e-094j, b095-099, b102-107) in `~/workspace/section-zero/sz-jobs/section-zero/jobs/jobs/`. No code run. Answers the N-390/N-399/N-407 gate item: is frag_new content authority safe beyond `voices:{hadi:null,…}`? Max 3 claims, 0 duplicates. Never self-review; reviewer ravi pending-review.

1. **Beyond voices + absolute times, the copies are content-identical — frag_new is not stale, and not richer.** Per fragment, line-count delta equals exactly the voices insertion (5 voices → +25 lines: 260/235, 254/229, 257/232, 257/232; 6 voices → +30: 301/271, 295/265, 306/276). Key census across all 7: every key count identical except frag_new adds `voices`/`hadi`/`previous`/`ravi` ×38 each. Excluding time fields, bare time-array numbers, and the voices blocks, zero lines exist in one copy and not the other (only residue: voices-block closing braces; `why` lines differ only by trailing comma). So narration, visual/notes, on_screen_text, motifs, assets/src, gain, status, _readme/build_job are byte-identical text. Decision: content authority can be signed on this evidence — adopting frag_new content adopts nothing unexamined; equally, J0118 loses nothing if Ravi rules the other way and ports only the voices blocks.

2. **Neither copy carries picture content, so the diff cannot settle nodes/cues/tracks/labels.** All 7 fragments in both copies: `"nodes": {}, "signals": {}, "cues": {}, "tracks": {}` — metadata/beats/assets/audio_runs only (38 beats, 38 audio runs). The N-399 field-level shift list therefore reduces, for these files, to beat start/end, `time` arrays, and audio_run placements; there are no cue/node/track times to double-shift here. But that also means live picture (wherever it lives) is untouched by this ruling and still needs its own clock provenance. Decision: Ravi's shift list for B083–B109 can name just those three field classes for these fragments, and must separately name the live picture source/clock — signing frag_new does not sign picture.

3. **frag_new does NOT remove the voice_mode hazard — the lock is additive, not clean.** Both copies carry identical `voice_mode` text: 24× `"ravi"` and 14× `"ravi (hadi take exists, see beat audio.voice; P063 adds the hadi variant)"` across the 38 beats. So earlier framing "J0118 carries hadi-variant text, frag_new locks it" (N-384) is half-wrong: frag_new adds `voices:{hadi:null,ravi:…,previous:null}` on top of the same variant-advertising prose. If any selector/audit reads voice_mode prose, frag_new is equally exposed. Decision: whichever copy/clock Ravi signs, normalise voice_mode to the enum (or ban prose selection per N-407 §1) in the same change; do not treat frag_new adoption alone as Ravi-only closure.

Gaps: live-root clock still unread (which clock neighbours sit on), live picture source/clock, B100–B101 uncovered by these fragments, Ravi signature. plan_ready=no, gaps_closed=0, json_writes=0.

STATS: `N-412,B083-B109,DOC,17:32,17:36,4,3,3,0,0,0,1,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,?`
