# CTX-W-B018 report (row 0018, B018, owner ravi)

- Status before: pending (re-checked in plans/jobs/ctx/0018.md); claimed running, finished done-unreviewed.
- Neighbours read first: plans/context/B017.md (era-question, sets up B018 test) and plans/context/B019.md (verdict, recap/word-and-order after B018); consistent ARC-2, size line, left/right trial.
- Sources read: plans/playbooks/CTX.md, plans/context/INTAKE_MAP.md:3-8 (paths relative to ~/workspace/section-zero/assets-intake/, oned covers B001-B020, review/voice/18 revised take), plans/context/SOURCE_MAP.md:8 (B010-B020 oned authority, review/voice/18.wav), assets-intake/oned/timeline.json chapters/assets/cues/objects/tracks, assets-intake/oned/transcript.txt:35, assets-intake/review/spec.json:544, size-trials directory listing (11 files).
- Duplicates: grep for trial-left/trial-smaller/trial-impression/little-catch/2866/95.533/bevel-light/telescoping/spring-die/brass-shoe in B018.md before writing = 0 hits; existing TLDR-1935 chatgpt_sources rows are vague directory-level rows, new rows add file/object/timing/track specifics.
- Grep before: `grep -c 'pass: CTX-W-B018' plans/context/B018.md` = 0.
- Grep after: = 7 (6 rows under new ## PROPOSED at B018.md:167-172 + 1 GAPS line at :175), so >=3 under ## PROPOSED met.
- PROPOSED rows added: chatgpt_package (SOURCE_MAP omits size-trials name), chatgpt_files (11 size-trials files, timeline:3427), chatgpt_chapter_timing (beat-18 frames 2866+252, timeline:588), chatgpt_cue_timings (trial-start..trial-cut, timeline:419), chatgpt_objects (left/right marks, telescoping pickup, brass shoe, spring die, timeline:27297), chatgpt_audio_tracks (voice-18/score-18/contact little-catch, timeline:31587). All format `- **field**: text — src: file:line — ARC-2 — pass: CTX-W-B018 — maturity: raw`.
- GAPS: 1 opened with src (B018.md:175): oned trial-* cues anchored to superseded wording/on-local 95.533 vs revised review line (spec.json:544) and cut start 96.733 (+1.200 s); PLAN must re-anchor left/right/contact/glint cues to revised-word onsets. Gaps closed: 0.
- json_writes: 0. No scene JSON/assets/live/GitHub touched.
- Enqueue: one jobcommit.py call at end (see job file / final report).
