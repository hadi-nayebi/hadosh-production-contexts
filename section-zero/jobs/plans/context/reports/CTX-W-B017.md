# CTX-W-B017 producer report (row 0017, B017)
- Target: plans/context/B017.md ## PROPOSED (first PROPOSED section) + ## GAPS
- grep before: `grep -c 'pass: CTX-W-B017' plans/context/B017.md` = 0
- grep after: `grep -c 'pass: CTX-W-B017' plans/context/B017.md` = 8 (7 PROPOSED rows + 1 GAPS row)
- PROPOSED rows: chatgpt_package, chatgpt_files, chatgpt_chapter_timing, chatgpt_word_cues, chatgpt_objects_folio, chatgpt_objects_travel, chatgpt_audio_files — each `- **field**: text — src: file:line — ARC-2 — pass: CTX-W-B017 — maturity: raw`
- Sources: plans/context/SOURCE_MAP.md:8 (B010-B020 oned/era-question authority), plans/context/INTAKE_MAP.md (oned B001-B020), assets-intake/oned/timeline.json:397 (era-* word cues), :581 (beat-17 chapter 2647/219), :3391 (era-folio etc. asset registry), :27977 (era-travel-right from era-move), :30618 (era-folio-carrier), :31568 (voice-17/score-17 tracks); neighbours B016.md/B018.md read for consistency (size-order -> era-question -> size-trials).
- GAPS line opened: gap-w-1 OPEN — era-* word cues exist on oned-local clock but unverified vs cut waveform, offset to cut sentence onsets not constant (era-but 88.393 vs cut 89.84; era-where 91.633 vs cut 93.01) — src: assets-intake/oned/timeline.json:398
- No scene JSON/assets/live/GitHub touched.
