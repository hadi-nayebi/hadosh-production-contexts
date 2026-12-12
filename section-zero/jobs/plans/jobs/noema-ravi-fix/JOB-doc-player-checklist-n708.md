---
id: N-708
beat: ALL
kind: DOC
owner: noema
reviewer: ravi
status: done-unreviewed
plan_ready: no
gaps_closed: 0
duplicates: 0
json_writes: 0
---

# N-708 DOC — Player-verification checklist spec (ready to run when player access exists)

Scope: a runnable eyes/ears gate spec, not a verification result. No player was opened, no project code run, no JSON written in this job. Reviewer ≠ owner: Ravi reviews; Noema does not self-review or self-PASS.

## Claims (max 3, cited)

1. Identity-zero by validator is necessary but not sufficient for a film PASS: prior verify passed 41/41 Ravi / 0 non-Ravi on B001–B035 yet explicitly claimed no film PASS, with listen, pulses, captions, labels, music unverified and the strict audio patch not yet live in the player (JOB-VERIFY-ravi-zero.md).
2. Known player-only risks to check first: takes exceeding placed slots (e.g. B021, B022, B024, B027, B030 in the earlier package) with truncation/overlap behaviour unverified, and caption ≠ spoken divergence on changed-wording beats B007/B015/B027/B030, where B015 was caption-wrong in Ravi-only while the identity validator passed (JOB-INTEGRATE-ravi-zero.md; JOB-captions-b001-035.md).
3. Ravi-only is a zero rule, not a ratio: one non-Ravi/unknown clip (Hadi clone or any other voice) is a hard FAIL with no conditional/rough pass, and root fallback order must not allow a non-Ravi pick (JOB-INTEGRATE-ravi-zero.md; JOB-VERIFY-ravi-zero.md).

## Preconditions (all must hold before starting; else record BLOCKED, do not improvise)

- [ ] Exact build identified: commit/version, root JSON path, voice mode = Ravi only, strict mode on.
- [ ] Player access actually works (plays picture + audio); note device/browser and date/time.
- [ ] Clip inventory for the build in hand: every narration clip id, beat, expected voice = Ravi, expected spoken text (final_script / take text), caption text.
- [ ] Checker is not the builder of the build being checked.

## Gate A — Ravi-only clip audit (ears, every clip, no sampling)

- [ ] Play start-to-end in Ravi-only mode without skipping; log each narration clip as heard: beat, clip id, voice heard (Ravi / other / unknown / silent), start time in player.
- [ ] Any clip heard as non-Ravi, unknown, or substituted = hard FAIL for the whole build; record beat + timestamp; stop claiming progress, file defect. No conditional pass.
- [ ] Any expected narration clip silent/missing = FAIL; record beat + timestamp.
- [ ] Confirm no fallback: if a Ravi take were missing the player must silence/error, never fall back to clone/other (strict behaviour per JOB-VERIFY-ravi-zero.md — verify live, not by code read).
- [ ] Count reconciliation: clips heard = clips in inventory; non-Ravi heard = 0. Report as `heard N/N, non-Ravi 0` or the exact defect list.

## Gate B — Ears: timing, truncation, intelligibility

- [ ] No take truncated by its slot and no overlap masking the next line; check slot-risk beats first (claim 2), then all beats.
- [ ] Narration intelligible over music/effects at normal volume; no clipping/distortion; music present where intended, not drowning speech.
- [ ] Pulses/onsets land on the spoken words they mark (re-measure on Ravi onsets, per JOB-INTEGRATE-ravi-zero.md open item).
- [ ] No long dead-air gaps or doubled lines.

## Gate C — Eyes: picture, captions, labels

- [ ] Caption == spoken words verbatim for every beat, per mode; three-way check caption vs take text vs final_script, changed-wording beats B007/B015/B027/B030 first (JOB-captions-b001-035.md lesson).
- [ ] On-screen text/labels present, correct, legible (contrast, size, not clipped); tokens named in narration appear on screen when spoken (e.g. B015 "twice" class of defect, JOB-b015-token.md).
- [ ] Visuals match narration beat-by-beat; no empty shell beats, wrong/misplaced assets, or frozen frames.
- [ ] 13-arrow/local-space continuity where the arc requires it; no beat serving no arc step left unflagged.

## Verdict rules

- PASS only if Gates A+B+C all pass on the identified build, checked in the player, by a non-builder. Anything else = FAIL or BLOCKED with exact beat/timestamp/blocker; "rough/conditional pass" is not an allowed verdict.
- Report format: build id, mode, clips heard N/N, non-Ravi count, defects (beat, timestamp, gate), captions checked N/N, verdict, checker, reviewer.
- Hadi listen start-to-end remains the final gate after a checker PASS (JOB-INTEGRATE-ravi-zero.md); a checker PASS does not replace it.

## Open / not claimed

- plan_ready: no — this spec awaits Ravi review and a live player run; gaps_closed: 0.
- Whether strict mode, expanded B027/B030 wording, and captions are live in the current build is not established by this doc (see JOB-VERIFY-ravi-zero.md open items); Gate preconditions must establish it at run time.
