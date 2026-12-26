---
name: section_zero_narration_fal
description: Generate Section Zero narration in Hadi's cloned voice on fal (Chatterbox) by his standards - combined requests, takes, forced alignment, split, scoring, spend rules. Read before ANY fal call.
---

# Section Zero narration on fal: Hadi's standards

Read this before any fal generation, planning, or cost estimate. Background and measurements: `~/workspace/projects/section-zero-blender/narration-find/BATCH-PIPELINE.md`. Tools: `~/workspace/custom-connectors/custom.fal/CONNECTOR.md` (credential stored securely; never print, record or ask for it).

## Rules (Hadi, Dec 23, 2026 17:43, reaffirmed Dec 24 13:00)
1. **Reuse before spending.** Check existing takes and fal history first.
2. **Combine lines into ONE request.** Put every line that shares one settings profile into one request, in play order, one space between lines, locked words exactly. Cap: <=480 characters and <=~30 s estimated speech (a slow seed must stay under 40 s).
3. **Separate requests only when whole-request settings must differ** (exaggeration, cfg, temperature), or for a held/solo line. Different wording alone is NOT a reason to split.
4. **Takes = seeds.** Each request runs as 3 takes (3 calls). Billing: $0.025 per call up to 1,000 characters, so plan by call count. Example: three A/B candidate lines, each inside its neighbouring sentences, go in one ~440-char request: 3 calls = $0.075, not 9 calls.
5. **Forced alignment, then split** per beat/line with natural breath edges; check words with ASR (alignment fits the text even when a word is wrong).
6. **Score** takes with `narration-find/batch/scorecard.py` (calibrated on approved Units 1-6) plus a listening check of joins; pick per line, loudness-match to the unit's voice track.
7. **Documented best-practice inputs only**: reference `narration-find/fal-urls/approved-unit-one-voice.mp3`, settings from BATCH-PIPELINE.md.
8. **Spend only with authority.** Units 7-14 wait for Units 1-6 locks and Hadi's go. A/B wording tests he asks for are authorized at the planned call count; stop if the cost differs from plan. Log spend and balance after.
9. New spoken lines explain meaning, never narrate the visual; wording choices are A/B tested as video (Hadi, Dec 24 12:52).

## Lessons
- Dec 24, 2026: an A/B worker planned 9 calls (one request per candidate) instead of one combined request (3 calls). Hadi caught it. Rule 3 above exists because of it.
- Dec 24, 2026 (J20): a fal queue POST can time out with the outcome unknown. Before any retry, check the submit log, fal request history and the balance. Retry only once all three show nothing landed.
- Dec 24, 2026 (J20): run split.py with `narration-find/venv/bin/python` (it has faster_whisper); audioenv lacks it. `fetch` with a custom plan file does not write request.json, so write it from the plan (request id plus beats in play order).
- Dec 24, 2026 (J20): A/B lines in one combined request need per-line judging. The whole-take scorecard fails on the fast repeated neighbour sentences. Also re-transcribe each cut line with beam 5: "buries what sets" came out as "buries with" in every seed, so a hard phrase needs rewording, not more seeds.
- Dec 24, 2026 (J20): fal takes are peakier than the delivered narration. Loudness-match A/B candidates to one common LUFS under the track's true-peak ceiling, and flag any level gap to the neighbours for the mix builder.
