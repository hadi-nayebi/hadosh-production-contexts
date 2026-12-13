> STALE 2026-12-13 (row 11572): this table is pre-9551 (B048 311.06–314.52); desc_v5/PDF v5 use post-9551 times (B048 307.36–310.82). Regenerate before use; F6/F7 sentences below are also wrong (see NOEMA_REVIEW_v5_DISPOSITION.md).

# Unit 4 — CLOCK_TABLE (one clock): staging JSON window vs screen speech vs cut
Built 2026-12-13 ~02:55 EST by UPDF-99-U04 (Ravi). Sources: JSON windows = work/u04-staging/system/scenes/section-zero/b036-040.json, b040-045.json, b046-050.json `beats[].start/end` (copy of muse/sz-next 92fbad7, same as groundtruth/v1/INDEX.csv); screen speech = desc_v4.json beats t0/t1 (faster-whisper word times on the rendered staging mix, groundtruth/words.json); cut = plans/context/CLOCK.md rows B036–B048 (CLK-ALL + CLOCKFIX 2648). The PDF uses the SCREEN clock only.

| Beat | Panels | JSON start–end | Screen speech t0–t1 | lead-in s | tail s | inside window | Cut speech | screen−cut start |
|---|---|---|---|---|---|---|---|---|
| B036 | P1,P2 | 250.17–257.66 | 250.30–257.36 | +0.13 | +0.30 | yes | 238.58–243.16 | +11.72 |
| B037 | P3,P4 | 257.66–263.74 | 257.96–263.38 | +0.30 | +0.36 | yes | 244.31–249.82 | +13.65 |
| B038 | P5,P6 | 263.74–272.75 | 264.04–272.44 | +0.30 | +0.31 | yes | 250.81–259.06 | +13.23 |
| B039 | P7 | 272.75–277.77 | 273.40–276.90 | +0.65 | +0.87 | yes | 260.31–263.76 | +13.09 |
| B040 | P8 | 277.77–280.71 | 278.00–279.94 | +0.23 | +0.77 | yes | 264.90–266.50 | +13.10 |
| B041 | P9 | 280.71–283.46 | 280.78–282.88 | +0.07 | +0.58 | yes | 267.66–270.24 | +13.12 |
| B042 | P10 | 283.46–286.22 | 283.50–285.30 | +0.04 | +0.92 | yes | 271.54–273.46 | +11.96 |
| B043 | P11,P12 | 286.22–291.69 | 286.16–291.02 | -0.06 | +0.68 | ≈ (onset ≤0.11 s early, inside ASR ±0.15 s) | 274.06–280.26 | +12.10 |
| B044 | P13 | 291.69–295.74 | 291.74–294.96 | +0.05 | +0.78 | yes | 280.74–284.02 | +11.00 |
| B045 | P14,P15 | 295.74–301.71 | 295.70–300.20 | -0.04 | +1.51 | ≈ (onset ≤0.11 s early, inside ASR ±0.15 s) | 284.94–290.74 | +10.76 |
| B046 | P16 | 301.71–305.20 | 301.60–304.92 | -0.11 | +0.28 | ≈ (onset ≤0.11 s early, inside ASR ±0.15 s) | 291.76–294.62 | +9.84 |
| B047 | P17 | 305.20–310.78 | 305.64–310.30 | +0.44 | +0.48 | yes | 295.46–300.10 | +10.18 |
| B048 | P18 | 310.78–314.81 | 311.06–314.52 | +0.28 | +0.29 | yes | 300.96–303.98 | +10.10 |

Result: 10/13 spoken spans sit strictly inside their JSON beat window; B043/B045/B046 onsets read 0.04–0.11 s before the window start, inside faster-whisper onset tolerance (±0.15 s, CLOCK.md uses RMS when ASR−RMS >0.25), so 13/13 agree within tolerance — logged, not a film fault; every panel frame time (INDEX.csv) = span end − 0.25 s on this clock. Screen runs +9.8 to +13.7 s after the cut (offset shrinks from B042 on: staging beats B043–B048 are shorter skeleton/placeholder takes than the cut) (staging inserted beats before Unit 4); final_script.json times are a third clock and are not used.
Audio-owed spans (B036 s2, B038 s2–3, B044, row 9551) are measured on the OLD takes; when 9551 lands these three rows are re-measured with the same script (no other row moves unless the new takes change length).
