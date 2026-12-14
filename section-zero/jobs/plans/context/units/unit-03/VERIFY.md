# Unit 3 — VERIFY table (UNIT03-APPROVED-1213, real checks only)

Reference: plans/context/units/unit-03-APPROVED-v5.pdf sha256 550d38bdc501…. One row per panel (frames) or per beat (anchors), written by a different fresh worker than the APPLY. Frames rendered sequentially from staging (render_slot.sh, RENDER_SLOTS=1); pixel diff = mean absolute per-channel difference / 255; PASS ≤1% or explained residual. Machine pass alone never counts: frame + eyeball + ASR where speech is involved.

Rows: 27897 anchors (B021–B036), 27937 frames P1–P9a, 27977 P10a–P19, 28017 P20–P29, 28057 P30–P31.

| row | panel/beat | time s | measured | pass/fail |
|---|---|---|---|---|
