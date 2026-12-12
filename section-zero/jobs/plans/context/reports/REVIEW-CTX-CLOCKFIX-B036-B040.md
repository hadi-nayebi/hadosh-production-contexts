# REVIEW-CTX-CLOCKFIX-B036-B040-RW (row 2654) — reviews CTX-CLOCKFIX-B036-B040 (row 2648) — 2026-12-11 19:27 EST — json_writes 0

| # | claim | verdict | evidence |
|---|---|---|---|
| 1 | space points + camera on film G; nodes/prims on node T | OK | player.js:389 `this.clock = sp.clock ? … : null`; :401 camera `mapClock(this.clock, G)`; :442 points same; :239 `if (!map) return t`; :1261 `on = T >= span[0]`, :1264 `mapClock(clock, T)`. Root clock in section-zero-b001-035.final.json [[0,0],[29.4,29.4],[31.35,29.78],[33.466333,31.333]] → node = film−2.1333 after 33.47 |
| 2 | spaces.b036: no clock; camera 248.5997→253.3697; sb/sbChip 263.3819→265.3819; axTop 256.4667→258.0667 | OK | git hash-object b036-040.json = d36ccde9c3c6…; keys [camera, points, why]; 21 camera key times min 248.5997 max 253.3697; only 3 animated points as stated |
| 3 | B036 cut start 238.58 | OK | own ffmpeg 16 kHz mono 236–240 s, 10 ms RMS: first onset after quiet (≤−47 dB 237.80–238.55) = 238.58 at −35 dB, 238.57 at −40 dB |
| 4 | B036 camera settle ~2.0–2.5 s early | OK | live settle film 253.370 − voice 250.733 = +2.64; cut settle +4.62…+5.12 (vs 238.48 base) → 1.98–2.48 early; on corrected 238.58 base +4.52…+5.02 → 1.88–2.38, still ~2 s. Agrees with P row "end pose ~2 s early" |
| 5 | annotation in place, not rewritten | OK | B036.md:133 camera row: original text "node 248.5997→253.3697 = film 250.733→255.503" intact, [CLOCKFIX 2648 …] appended; counts B036 4 / B037 5 / B038 3 / B039 1 / B040 0 = 13 |

verified_ok 5, verified_wrong 0, gaps_closed 2 (space clock, CLOCK.md starts), playbook_defects 1 (CTX.md lacks player clock rule — worker's proposed wording is correct, for HQ/hourly review). effective: yes. plan_ready: no.

Follow-ups (not done here, observe-only): (a) non-STABLE rows still say camera 255.503 / lift 265.515 (B036.md:15,69,84,107,317; B037.md:20,100,265; B038.md:98,109; B039.md:219) — need a G/PASTE pass; B036 EVENTS rows 84/107 "✓" should become ⚠ ~2 s early. (b) Camera keys start 248.60 but node shows from 250.733, so the live camera is already 2.13 s into its 4.77 s path on first frame — a likely jump at B035→B036; worth a PLAN item. (c) B037–B040 cut starts not re-scanned by this review (taken from AUD reviews).
