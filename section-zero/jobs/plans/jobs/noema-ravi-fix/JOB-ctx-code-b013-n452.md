---
id: N-452
row: CTX-CODE-B013
beat: B013
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:41 EST"
attempts: 1
report: JOB-ctx-code-b013-n452.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:38"
end: "17:41"
branch: muse/sz-jobs
plan_ready: no
---

# N-452 CODE B013 observe (read-only text, no code run, json_writes=0)

ARC: ARC-2 1D (one number, flat stickers, ?–B020) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1 iterating, conflicts OPEN. B013 serves ARC-2: "Eight is twice four" makes the 1D size relation explicit, then asks whether "twice" was in the word galleon — setting up B014 label trade. 13-arrow rule n/a (pre-local-space). Not a GAP.

Preflight: PARTIAL PASS, not SKIP. Read as plain text: `sz-jobs/.../plans/context/B013.md` (plan_ready: no, sources_read: 0, gaps_open: 2, CONCEPTS C011-015-3 only), HADI_ARC file, prior N-434 W B013, and beat B013 + audio_runs/signals in `hidden_files/ravi-fix/integrated/section-zero/b011-015.json` (local integrated copy 2026-12-11 15:07 UTC). Live polish fragment/root not on this host (`~/workspace/section-zero/` = assets-intake/ + sz-jobs/ only), so claims are true of the copy read; Ravi must confirm on live head. Duplicates checked vs B013.md + N-434 (primary cue anchors, survivor handoff, Hadi verification non-transfer): none repeated, 0 duplicates.

## Claims (max 3)

1. **Ravi-only is not strict for B013 in this JSON — default asset is the Hadi take.** audio_runs voice-13: `asset: "fold-voice-13"`, `voices: {hadi: "fold-voice-13", ravi: "ravi-b013"}` (ravi-b013 = `assets/audio/voice/placeholder-ravi/B013_ravi.wav`, sha256 present), and beats[B013].audio.voice points at `assets/opening/assets/twice-four/voice-13.wav`. Contrast B015 in same fragment: `asset: "ravi-b015"`, `hadi: null` — strict. So B013's Ravi clip exists but is only an alternate; any player path that uses `asset`/fallback instead of ravi mode plays a non-Ravi clip = hard FAIL in Ravi-only mode (zero tolerance), and a text audit of the beat alone reads as Hadi-voiced. Fix direction for PLAN/Ravi (not done here): make B013 strict like B015 or prove root forces ravi selection with no fallback. — src: integrated b011-015.json audio_runs[audio-3][voice-13] vs [voice-15]; beats[B013].audio
2. **Beat metadata cannot carry its ARC/intent check: purpose is a tautology, motifs empty, no ARC tag.** beats[B013] 59.512–66.812, unit U02, `motifs: []`, purpose "Twice a yacht? — draft: needs Hadi (purpose = Doc beat title…)", on_screen_text_note "draft: needs Hadi", status "built in system… awaiting Hadi review". B013.md likewise has no ARC tag (only TEACHES C011-015-3). The beat that first states the 1D doubling relation and poses the word-vs-number question is thus untagged in both JSON and context doc; ARC-2 assignment above is this worker's proposal for Ravi, not asserted settled. — src: integrated b011-015.json beats[B013] vs HADI_ARC ARC-2 row + "beat serving no ARC step is a GAP"; sz-jobs B013.md CONCEPTS
3. **Fragment alone cannot verify B013 motion timing: cues/tracks empty, anchors external, one teaching layer.** Fragment-level `"cues": {}`, `"tracks": {}`; nodes reference anchors (e.g. `size-suppose`, `rule-start`) defined only in the root scene (fragment _readme: joined by $include, paths relative to ROOT), and beats[B013].visual.layers declares a single `teaching` layer. Verifiable in-fragment: voice-13 time 60.078–66.308 inside beat 59.512–66.812 (0.566s lead, 0.504s tail), pulses pulse-4-b012-13 @60.488 "Look at FOUR" and pulse-8-b012-15 @61.193 "EIGHT is twice four" re-measured on NEW Ravi takes. Not verifiable here: rule unfold / card return times vs "twice"/"galleon"/"yacht?" words (no pulses for those words), and on_screen_text lists "2" with no canoe label — consistent with survivor numerals, but no beat-level field states that hold. PLAN needs root anchors + player check; do not claim sync from this fragment. — src: integrated b011-015.json _readme, beats[B013].visual/.written, signals pulse-4-b012-13/pulse-8-b012-15, cues/tracks

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects flagged, none resolved
- defects: 3 (non-strict Ravi-only default; missing ARC tag/draft purpose; fragment-unverifiable motion anchors)
- plan_ready: no — live-head JSON/root not on host, B013.md plan_ready: no, Hadi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-452,B013,CODE,17:38,17:41,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b011-015.json copy 2026-12-11 15:07 UTC (live polish fragment/root absent on host)`
