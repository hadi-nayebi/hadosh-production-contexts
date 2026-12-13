# Unit 4 — CLOCK_TABLE v6 (one clock): live v97 (12f52f4b), mixed mode, + beat-local offsets
Built by make_desc_v6.py (UPDF-99-U04 v6, 2026-12-13 EST). Sources: live beat windows = work/audio-layer/live/system/scenes/section-zero/b036-040.json + unit-04.json `beats[].start/end`; voice clip = work/u234-99/liveclock.json (mixed-mode default asset, t0) + real file duration; speech = word times (live_words_u04.json, faster-whisper small.en on the live takes, ±0.15 s). Beat-local = time minus the live beat start (stays valid after the JSON re-compartment). voices.ravi.time is NOT read. Cut column = ChatGPT cut clock (CLOCK.md), reference only, never used in the PDF.

| Beat | Panels | live beat start–end | clip t0 (beat-local) | clip end = t0+dur | speech t0–t1 | speech beat-local | gap to next clip | heard = locked | cut speech (ref) |
|---|---|---|---|---|---|---|---|---|---|
| B036 | P1,P2 | 264.516–272.003 | 264.614 (+0.098) | 271.803 | 264.61–271.67 | +0.10–7.16 | +0.450 → B037 | NO (pre-lock take) | 238.58–243.16 |
| B037 | P3,P4 | 272.003–278.086 | 272.254 (+0.250) | 277.887 | 272.25–277.69 | +0.25–5.69 | +0.450 → B038 | yes | 244.31–249.82 |
| B038 | P5,P6 | 278.086–287.098 | 278.336 (+0.250) | 286.898 | 278.34–286.74 | +0.25–8.65 | +0.450 → B039 | NO (pre-lock take) | 250.81–259.06 |
| B039 | P7 | 287.098–292.788 | 287.348 (+0.250) | 291.588 | 287.35–291.21 | +0.25–4.11 | +1.450 → B040 | yes | 260.31–263.76 |
| B040 | P8 | 292.788–296.479 | 293.038 (+0.250) | 295.829 | 293.04–295.76 | +0.25–2.97 | +0.650 → B041 | yes | 264.90–266.50 |
| B041 | P9 | 296.479–299.272 | 296.479 (+0.000) | 298.951 | 296.48–298.92 | +0.00–2.44 | +0.321 → B042 | yes | 267.66–270.24 |
| B042 | P10 | 299.272–301.937 | 299.272 (+0.000) | 301.459 | 299.27–301.33 | +0.00–2.06 | +0.478 → B043 | yes | 271.54–273.46 |
| B043 | P11,P12 | 301.937–308.704 | 301.937 (+0.000) | 308.336 | 301.94–308.30 | +0.00–6.36 | +0.368 → B044 | yes | 274.06–280.26 |
| B044 | P13 | 308.704–314.000 | 308.704 (+0.000) | 313.350 | 308.70–313.32 | +0.00–4.62 | +0.650 → B045 | yes | 280.74–284.02 |
| B045 | P14,P15 | 314.000–319.974 | 314.000 (+0.000) | 319.324 | 314.00–319.14 | +0.00–5.14 | +0.650 → B046 | yes | 284.94–290.74 |
| B046 | P16 | 319.974–323.923 | 319.974 (+0.000) | 323.789 | 319.97–323.69 | +0.00–3.72 | +0.384 → B047 | yes | 291.76–294.62 |
| B047 | P17 | 323.923–330.355 | 324.173 (+0.250) | 330.232 | 324.17–330.03 | +0.25–6.11 | +0.373 → B048 | yes | 295.46–300.10 |
| B048 | P18 | 330.355–334.686 | 330.605 (+0.250) | 334.286 | 330.61–334.26 | +0.25–3.91 | +0.650 → B049 | yes | 300.96–303.98 |

Result: 13/13 beats timed on live v97; overlaps (t0+real duration > next t0): none; live takes not saying the locked words: B036, B038.
Panel moment (every panel, incl. multi-panel beats) = end of that panel's own spoken span − 0.25 s on this clock. Panel art was drawn from staging (muse/sz-next) frames; live v97 shows the older live picture for B036–B039 and no picture for B040–B048 (see desc_v6.json live_check).
