---
id: N-459
row: CTX-CODE-B020
beat: B020
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:43 EST"
attempts: 1
report: JOB-ctx-code-b020-n459.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 4}
start: "17:39"
end: "17:43"
branch: muse/sz-jobs
plan_ready: no
---

# N-459 CODE B020 observe (read-only text, no code run, json_writes=0)

ARC: ARC-2 1D last beat (?–B020, one number, flat stickers) handing to ARC-3 2D (B021–, tilt/lift) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1 iterating, conflicts OPEN. B020 serves the hinge: "What could we add to represent the galleon's size and era independently?" poses the second-number need (C016-020-5, sets up B021 two numbers/plane per B020.md). 13-arrow rule n/a (pre-local-space). Not a GAP.

Preflight: PARTIAL PASS, not SKIP. Read as plain text: `sz-jobs/.../plans/context/B020.md` (stub, plan_ready: no, passes_done: 0, sources_read: 0), HADI_ARC file, CPT-B016-B020 report line for C016-020-5, and beat B020 + signals/audio_runs in `hidden_files/ravi-fix/integrated/section-zero/b016-020.json` (local integrated copy 2026-12-11 15:07). Live polish fragment/root not on this host, so claims are true of the copy read; Ravi must confirm on live head. No prior W/CODE B020 job file exists locally; duplicates vs B020.md stub: none, 0 duplicates.

## Claims (max 3)

1. **The hinge question is not readable from the beat's own fields: no ARC tag, draft purpose, and neither dimension is labelled on screen.** beats[B020] 114.612–123.578, unit U02, motifs [M05], purpose "The next question — draft: needs Hadi (purpose = Doc beat title…)", on_screen_text_note "draft: needs Hadi". Narration asks to represent "size and era independently", yet on_screen_text is only [canoe, yacht, galleon, c. 1600] — no "size"/"era" labels and no 2/4/8 numerals (B019 still carried "4"), so era survives only as a date and size only as rail position. Visual layer meanwhile adds leaf/key cards ("meaning, key") that appear in neither narration nor on_screen_text. ARC-2→3 assignment above is this worker's proposal for Ravi, not asserted settled. — src: integrated b016-020.json beats[B020].written/.visual vs HADI_ARC ARC-2/3 rows; sz-jobs B020.md CONCEPTS
2. **Ravi-only is not strict for B020 in this JSON, and the Ravi take's fit in the voice window is unverifiable from the fragment.** audio_runs voice-20: `asset: "closing-voice-20"`, `voices: {hadi: "closing-voice-20", ravi: "ravi-b020"}` (ravi-b020 = `assets/audio/voice/placeholder-ravi/B020_ravi.wav`, sha256 present, no duration field), beats[B020].audio.voice points at `assets/opening/assets/closing-question/voice-20.wav`. Any path using `asset`/fallback plays a non-Ravi clip = hard FAIL in Ravi-only mode. Timing: voice 114.745–121.825 inside beat 114.612–123.578 (0.133s lead, 1.753s tail — the open-question hold); pulse-galleon-b020 @118.845 was re-measured on the NEW Ravi take, but with no Ravi duration recorded, whether that take fills/overflows the 7.080s window cannot be checked here. Fix direction for PLAN/Ravi (not done here): strict ravi default like B015, or prove root forces ravi with no fallback, plus record take duration. — src: integrated b016-020.json audio_runs[audio-4][voice-20], assets[ravi-b020], signals[pulse-galleon-b020]
3. **Fragment + stub cannot verify B020 motion or close its context: cues/tracks empty, anchors external, cited concept source absent at cited path.** Fragment-level `"cues": {}`, `"tracks": {}`; nodes run to anchor `closing-cut` defined only in the root scene (_readme: joined by $include, paths relative to ROOT), and the single teaching layer (leaf/key fold, keeper latch over size key, ribbon from date tag, question left open) has no word pulses for "size"/"era"/"independently" — only the galleon pulse. B020.md compounds it: `gaps_open: 0` with `passes_done: 0, sources_read: 0, plan_ready: no` reads as closed when nothing was read, and its cited src `plans/knowledge/concepts/b016-020.md` does not exist in sz-jobs (the C016-020-5 line lives in `plans/context/reports/CPT-B016-B020.md:33`). PLAN needs root anchors + player check; do not claim sync or context closure from these files. — src: integrated b016-020.json _readme, cues/tracks, beats[B020].visual; sz-jobs B020.md frontmatter/CONCEPTS vs CPT-B016-B020.md:33

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects flagged, none resolved
- defects: 3 (unlabelled hinge dimensions/no ARC tag; non-strict Ravi-only default + unverifiable take fit; fragment-unverifiable motion + misleading stub gaps_open)
- plan_ready: no — live-head JSON/root not on host, B020.md stub plan_ready: no, Hadi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-459,B020,CODE,17:39,17:43,4,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b016-020.json copy 2026-12-11 15:07 (live polish fragment/root absent on host)`
