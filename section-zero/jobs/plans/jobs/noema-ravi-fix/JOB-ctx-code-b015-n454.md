---
id: N-454
row: CTX-CODE-B015
beat: B015
family: CODE
stage: observe
status: done-unreviewed
owner: noema
updated: "2026-12-11 17:42 EST"
attempts: 1
report: JOB-ctx-code-b015-n454.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 3, minutes: 3}
start: "17:39"
end: "17:42"
branch: muse/sz-jobs
plan_ready: no
---

# N-454 CODE B015 observe (read-only text, no code run, json_writes=0)

ARC: ARC-2 1D (one number, flat stickers, ?–B020) — `sz-jobs/section-zero/jobs/plans/context/HADI_ARC_20261211-1635.md` v1.1 iterating, conflicts OPEN. B015 serves ARC-2: generalises "twice" from a named pair to anything over eight, then strips labels so the 1D number relation stands alone before B016 size order. 13-arrow rule n/a (pre-local-space). Not a GAP.

Preflight: PARTIAL PASS, not SKIP. Read as plain text: `sz-jobs/.../plans/context/B015.md` (plan_ready: no, sources_read: 0, gaps_open: 2, CONCEPTS C011-015-5 only), HADI_ARC file, prior N-227 W B015 + JOB-b015-token, and beat B015 + audio_runs/signals in `hidden_files/ravi-fix/integrated/section-zero/b011-015.json` (local integrated copy, cf. N-452 base 2026-12-11 15:07 UTC). Live polish fragment/root not on this host, so claims are true of the copy read; Ravi must confirm on live head. Duplicates checked vs B015.md + N-227 (primary narration/clock, visual action, teaching hinge, Hadi voice-recipe flag) + token job (quoted-"twice" token): none repeated, 0 duplicates.

## Claims (max 3)

1. **B015 is the fragment's only strict Ravi-only clip, but its beat descriptor still names the old Hadi-path file.** audio_runs voice-15: `asset: "ravi-b015"`, `voices: {hadi: null, ravi: "ravi-b015", previous: null}`, ravi-b015 = `assets/audio/voice/placeholder-ravi/B015_ravi.wav` with sha256 — strict, no fallback asset. Every neighbour B011–B014 instead defaults `asset` to its Hadi take with Ravi only as alternate, so the fragment as a whole is NOT Ravi-only strict. Worse for auditability, beats[B015].audio.voice still reads `assets/opening/assets/arithmetic-first/voice-15.wav`, a path no audio_run plays; a beat-level text audit therefore reports a non-Ravi file for the one strict clip. Fix direction for PLAN/Ravi (not done here): align descriptor with ravi-b015 and make B011–B014 strict like B015, or prove root forces ravi selection with no fallback. — src: integrated b011-015.json audio_runs[audio-3][voice-11…15], assets[ravi-b015], beats[B015].audio
2. **This copy's B015 timing diverges from the live timing already recorded, so sync cannot be verified from it.** Here voice-15 runs 74.912–83.032 inside/against beat 74.945–83.412: it starts 0.033s *before* the beat and ends 0.380s before beat end (8.12s clip). JOB-b015-token recorded the live fragment's voice-15 as 75.037–80.986 (Ravi speed 130, speech ~5.95s) — a ~2.1s shorter clip at a different start. Either the copy is stale or live was retimed after it; in neither case do this copy's pulse/onset relations transfer. In-copy only: pulse-8-b012-15 @78.762 "over EIGHT", re-measured on NEW Ravi takes B012–B015, peak=at+0.15. PLAN/Ravi must re-audit onset, "twice" token time, and beat tail on live head/player; do not claim sync from this fragment. — src: integrated b011-015.json beats[B015], audio_runs voice-15, signals pulse-8-b012-15 vs JOB-b015-token Observe
3. **Beat metadata cannot carry its ARC/intent check, and the JSON narration is a different second sentence than the primary.** beats[B015] 74.945–83.412, unit U02, `motifs: []`, purpose "Anything over eight — draft: needs Hadi (purpose = Doc beat title…)", on_screen_text_note "draft: needs Hadi", status "built in system… awaiting Hadi review", single `teaching` visual layer; B015.md likewise has no ARC tag (only TEACHES C011-015-5). Written narration/caption: 'That "twice" belongs to the numbers, not to the words.' — where N-227's primary transcript/PDF second sentence is "The arithmetic relationship was there before we put a single word on the line." Which sentence is intended is a Hadi/Ravi decision (conflict stays OPEN, not worker-resolved); until ratified, caption, token, and pulse timing all hang on an unratified line, and ARC-2 assignment above is this worker's proposal. Fragment-level `"cues": {}`, `"tracks": {}` with node anchors (e.g. `bare-suppose`, `bare-numbers`) defined only in root further block fragment-only motion verification. — src: integrated b011-015.json beats[B015].written/.visual, cues/tracks, _readme vs HADI_ARC ARC-2 + N-227 claim 1; sz-jobs B015.md CONCEPTS

## Assessment

- claims: 3; sourced_items: 3; new_items: 3; duplicates: 0
- gaps_closed: 0; decision_changed: 0 — defects flagged, none resolved
- defects: 3 (stale Hadi-path descriptor + non-strict neighbours; copy-vs-live timing divergence; missing ARC tag/draft purpose + unratified second sentence)
- plan_ready: no — live-head JSON/root not on host, B015.md plan_ready: no, Hadi review pending. Never self-reviewed; reviewer ravi, pending-review.

STATS: `N-454,B015,CODE,17:39,17:42,3,3,3,0,0,0,3,pending-review,ravi,0,0,0,no,y,noema,noema,done-unreviewed,muse/sz-jobs,integrated b011-015.json copy (live polish fragment/root absent on host)`
