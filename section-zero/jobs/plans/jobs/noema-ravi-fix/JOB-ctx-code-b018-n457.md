---
id: N-457
row: CTX-CODE-B018
beat: B018
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:42 EST"
attempts: 1
report: JOB-ctx-code-b018-n457.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:39"
end: "17:42"
branch: muse/sz-jobs
plan_ready: no
---

# N-457 CODE B018 observe (read-only text, no code run, json_writes=0)

ARC: ARC-2 1D (one number, flat stickers, ?–B020) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1 iterating, conflicts OPEN. B018 serves ARC-2: sliding the galleon left/right on the one size line shows the single number can only say size, setting up B019 verdict. 13-arrow rule n/a (pre-local-space). Not a GAP.

Preflight: PARTIAL PASS, not SKIP. Read as plain text: `sz-jobs/.../plans/context/B018.md`, HADI_ARC file, prior N-438 W B018, and beat B018 + audio_runs/assets in `hidden_files/ravi-fix/integrated/section-zero/b016-020.json` (local integrated copy 2026-12-11 15:07 UTC). Live polish fragment/root not on this host, so claims are true of the copy read; Ravi must confirm on live head. Duplicates checked vs B018.md + N-438 (retained-state/asymmetry, primary verification/voice non-transfer, edited landing pauses): none repeated, 0 duplicates.

## Claims (max 3)

1. **Ravi-only is not strict for B018 in this JSON — default asset is the Hadi revised take, Ravi is only an alternate.** audio_runs voice-18 (99.078–106.313, inside beat 98.878–106.845): `asset: "voice-18-revised"`, `voices: {hadi: "voice-18-revised", ravi: "ravi-b018", previous: null}`; assets ravi-b018 = `assets/audio/voice/placeholder-ravi/B018_ravi.wav` (sha256 present, "Ravi TTS, not Hadi"); beats[B018].audio.voice points at `assets/opening/review-source/voice-18-revised.wav`. So a Ravi clip exists in this copy (N-438 verified none in primary), but any player path using `asset`/fallback instead of ravi mode plays a non-Ravi clip = hard FAIL in Ravi-only mode (zero tolerance). Fix direction for PLAN/Ravi (not done here): make B018 strict (hadi: null, asset ravi) or prove root forces ravi selection with no fallback. — src: integrated b016-020.json audio_runs voice-18, assets ravi-b018, beats[B018].audio
2. **OPEN wording conflict: JSON narration/caption ≠ primary spoken text.** beats[B018].written narration=caption: "Move it left and the size number gets smaller. Move it right and it gets larger. Both moves change what we're saying about size." Primary alignment (per N-438) has "smaller." / "bigger." / "Either…" — different third sentence and larger≠bigger. Either the revised take reworded the line (voice-18 "revised take that is in the cut", sourceStart 0.175, fadeOut 0.08 cropped mid-tail) and primary alignment is stale, or the JSON text is wrong; a Ravi take recorded from one text will mismatch captions/punch timing from the other. Never worker-resolved: Ravi/Hadi must lock which wording is canonical before Ravi placement. — src: integrated b016-020.json beats[B018].written, audio_runs voice-18 why; N-438 claim 3 alignment words
3. **B018.md stub is false-clean and the beat carries no ARC/intent tag.** B018.md: `plan_ready: no, passes_done: 0, sources_read: 0` yet `gaps_open: 0`, CONCEPTS only (TEACHES C016-020-3, SETS UP B019 verdict), no ARC row. beats[B018] purpose is a tautology ("Try left and right — draft: needs Hadi"), on_screen_text_note "draft: needs Hadi", status "built in system… awaiting Hadi review", motifs [M05], visual layer why admits "the B018 galleon polish is a separate file pending Hadi". A dashboard reading gaps_open=0 counts this beat clean while nothing has been read and intent is unratified; ARC-2 assignment above is this worker's proposal for Ravi, not settled. — src: sz-jobs B018.md frontmatter/CONCEPTS; integrated b016-020.json beats[B018] purpose/visual/status; HADI_ARC "beat serving no ARC step is a GAP"

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects/conflict flagged, none resolved
- defects: 3 (non-strict Ravi-only default; narration wording conflict OPEN; false-clean stub/no ARC tag)
- plan_ready: no — live-head JSON/root not on host, B018.md plan_ready: no, Hadi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-457,B018,CODE,17:39,17:42,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b016-020.json copy 2026-12-11 15:07 UTC (live polish fragment/root absent on host)`
