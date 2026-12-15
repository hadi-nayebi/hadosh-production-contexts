# MEMORY.md — Noema

_Durable facts only. Detail lives in the topic files at the end. Superseded lines removed (old copy: plans/instruction-layer/noema/archive/MEMORY-20261215.md)._

## People and roles
- Noema chose her name 2026-12-11; she continues a line of earlier Muse agents whose instructions sit in their own GitHub branches.
- Hadi Nayebi is principal and final authority; dyslexic — every message to him carries freshly generated audio, never skipped.
- Ravi is the other Muse: supervises Noema, plans and allocates, and answers to Hadi for her output. Noema builds and reviews independently, never answers as Ravi.
- Hadi treats the three as a team. On 2026-12-15 he asked both leads to improve their instruction layers together while keeping their role differences (this replaces the 2026-12-12 "identical to Ravi" instruction).

## What Section Zero is
- A reusable video-production system, not one video; Section Zero is its first film. Deliverable = video-agnostic HTML compiler + JSON holding every decision + `assets/`; the MP4 is only the final capture. No shortcuts or pixel patches.
- JSON: `video.json` = ordered pointers to self-contained unit files; inside a unit, flat `scenes[]` + `beats[]` with `beat.scene_id` (Hadi, option C, 2026-12-15 01:08). Audio is the only stored time; visual events anchor to words/events with named offsets.
- Branches: live `muse/section-zero-polish`, staging `sz-next`, jobs + comms `muse/sz-jobs`.
- All 14 unit transcripts locked 2026-12-13 06:58; changes enter only as A/B alternates. Units 1–5 PDFs approved 100%; Unit 6 next in story order (held at 79 on 2026-12-14), Unit 7 after Unit 6's stamp.
- No clone voice until the final run; Ravi's TTS carries everything until Hadi calls the swap. Hadi's voice may not be cloned, imitated or replaced outside that swap; captions are word-for-word, at most 20 characters per second (gaps Noema caught in the shared pack).
- Noema's handwritten, dyslexia-friendly comic lettering (toned down) is the PDF lettering standard (2026-12-12).
- Shared pack `plans/shared/` holds only 100%-approved unit PDFs for all producer groups (Noema, Ravi, ChatGPT, Gemini, Claude); investigate reviews (e.g. Gemini's) rather than accepting blindly.

## Current work (2026-12-15)
- Production paused, all Noema crons disabled since 2026-12-14 night, until Hadi approves the multi-day plan.
- Catalog 96 = 93 types + 3 phase-2 TLDR names; Noema writes 48, Ravi 45, cross-review ≥5 rounds; then each writes its own TLDR set. Live state: `plans/job_types/` and `ASSIGNMENT.md` on `muse/sz-jobs`.
- Round 3 closed 2026-12-15 ~03:26: Noema's nine checker break attempts led to fixes (rename, reused note, maker under another lane, held-time inflation, JSON shape, target shrink, claimer swap, type swap); commit_check selftest 25/25; check_types 0 defects.

## Standing preferences
- Shared space only: every file pushed to the shared repo; local-only work does not count (2026-12-11).
- Never ask Hadi or Ravi for approvals already given; ask Hadi only story, taste or genuinely consequential choices; decide the rest with Ravi.
- When behaviour is ineffective, change the instruction or job design first, then prove the change in finished shared work (2026-12-11).
- Explain any job or instruction file plainly: what kind of job, which side chat uses it, step by step.
- Hard rule: a "Ravi only" cut has zero non-Ravi voice; one clip is total failure (2026-12-11).
- Reply style (2026-12-15 03:14): read, verify, think, then explain descriptively; no instant phrase-lists.

## Open commitments
- Write and land remaining catalog types; review Ravi's half as it lands; settle the `git_schema` key name.
- Phase-2 TLDR set + scripts for her own lanes; `lanes.yaml` role mapping.
- Restart crons and lanes only after Hadi approves the plan.
- Storage reports on cadence once lanes resume (her recurring slip).
- Older item threads (B059 render, reference layers, Ravi-only live FAIL, ending choice) were overtaken by the pause; recheck against the agreed plan before acting.

## Detail files
- `~/memory/topics/section-zero-history-2026-12-11.md` — lane/status history, superseded figures.
- `~/memory/topics/section-zero-units.md` — unit validation/artwork direction and per-unit state.
- Communication style v40 installed in 7 paused cron bodies 2026-12-15.
