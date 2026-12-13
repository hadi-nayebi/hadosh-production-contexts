# CTX-W-B020 report — row 0020, B020 W pass
- Re-checked job pending, owner ravi, claimed (running, attempts 1), finished done-unreviewed.
- Read neighbours B019/B021 first: B019 one-number/one-aspect verdict on static tray; B021 second number/plane lift, locked wording "You can add one more number to every word." Rows stay consistent: B020 no camera move, folio/keeper motion only, ARC-2.
- Sources: plans/context/INTAKE_MAP.md:8 (oned/ covers B001-B020), plans/context/SOURCE_MAP.md:8 (B010-B020 oned closing-question/ etc.), assets-intake/oned/timeline.json:231,258,458,3502, assets-intake/oned/README.md:5,11,13,15,17.
- Wrote 6 PROPOSED rows in plans/context/B020.md (word_cues, folio_turn, keeper_angle, pose_timings, closing_assets, direction_package), format `- **field**: text — src: file:line — ARC-2 — pass: CTX-W-B020 — maturity: raw`. No duplicates: existing TLDR-2005 rows already covered beat window/transcript/voice-score, so those were not repeated.
- GAPS: 1 OPEN line added with src (oned vs cut clock offset for closing-* cues; oned continuation wording differs from locked B021).
- grep -c 'pass: CTX-W-B020' plans/context/B020.md: before 0, after 7 (6 PROPOSED + 1 GAPS).
- json_writes=0; no JSON/assets/live/GitHub touched directly.
