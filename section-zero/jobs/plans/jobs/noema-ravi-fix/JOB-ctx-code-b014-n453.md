---
id: N-453
row: CTX-CODE-B014
beat: B014
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:42 EST"
attempts: 1
report: JOB-ctx-code-b014-n453.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:39"
end: "17:42"
branch: muse/sz-jobs
plan_ready: no
---

# N-453 CODE B014 observe (read-only text, no code run, json_writes=0)

ARC: ARC-2 1D (one number, flat stickers) — B014 label trade proves "twice" follows the number position, not the word, setting up B015 verdict. 13-arrow rule n/a (pre-local-space). Not a GAP; ARC tag itself absent from sources (claim 3).

Preflight: PARTIAL PASS, not SKIP. Read plain text: `sz-jobs/section-zero/jobs/plans/context/B014.md` (plan_ready: no, sources_read: 0, gaps_open: 2, TEACHES C011-015-4, RELIES C011-015-3, SETS UP B015), prior N-435 W B014, and beats[B014]/audio_runs/signals in `hidden_files/ravi-fix/integrated/section-zero/b011-015.json` (local integrated copy). Live polish fragment/root absent on host, so claims are of the copy read; Ravi confirms on live head. Duplicates checked vs B014.md + N-435 (primary cue-clock, exchange mechanics/margins, Hadi verification non-transfer): none repeated, 0 duplicates.

## Claims (max 3)

1. **Ravi-only not strict for B014 in this JSON — default asset is the Hadi take.** audio_runs voice-14: `asset: "swap-voice-14"`, `voices: {hadi: "swap-voice-14", ravi: "ravi-b014"}` (ravi-b014 = `assets/audio/voice/placeholder-ravi/B014_ravi.wav`, sha256 present), beats[B014].audio.voice points at `assets/opening/assets/trade-labels/voice-14.wav`. Contrast B015 same fragment: `asset: "ravi-b015"`, `hadi: null` — strict. Any path using `asset`/fallback plays non-Ravi = hard FAIL in Ravi-only (zero tolerance). Fix for PLAN/Ravi: make B014 strict like B015 or prove root forces ravi with no fallback. — src: integrated b011-015.json audio_runs[audio-3][voice-14] vs [voice-15]; beats[B014].audio
2. **Swap sync unverifiable from fragment: only one pulse, at the last word.** Beat 66.812–74.945, voice-14 66.945–74.075 (0.133s lead, 0.870s tail); sole B014 signal pulse-canoe-b014 @72.125 "about caNOES?" (re-measured on NEW Ravi takes). No pulses/markers for "Watch"/"trade"/"Now a canoe"/"twice a yacht" — the exact words the lift, exchange, seating, and rule-light must hit — and fragment `"cues": {}`, `"tracks": {}` with anchors defined in root only. Do not claim swap-to-word sync from this fragment; PLAN needs root anchors + player check against placed Ravi take. — src: integrated b011-015.json beats[B014], signals[pulse-canoe-b014], cues/tracks
3. **Beat metadata/visual omit the load-bearing opening move and ARC intent.** beats[B014]: `motifs: []`, purpose "Trade two labels — draft: needs Hadi (purpose = Doc beat title…)", on_screen_text_note "draft: needs Hadi", status awaiting Hadi review; visual.notes "Exchange the canoe and galleon positions… yacht held above four", single teaching layer "the canoe card joins; canoe and galleon lift and trade places while the numbers stay put". Neither states canoe must first be restored over 2 (B013 survivors had it off tray; primary shot cue, N-435) before trading to 8 — "card joins" could be staged as a fresh entrance, breaking the same-label-moved reading the ARC-2 proof depends on. B014.md likewise has no ARC tag. — src: integrated b011-015.json beats[B014].purpose/.visual vs N-435 claim 2; sz-jobs B014.md CONCEPTS

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects flagged, none resolved
- defects: 3 (non-strict Ravi-only default; swap sync unverifiable in fragment; restoration move + ARC tag missing)
- plan_ready: no — live-head JSON/root absent, B014.md plan_ready: no, Hadi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-453,B014,CODE,17:39,17:42,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b011-015.json copy (live polish fragment/root absent on host)`
