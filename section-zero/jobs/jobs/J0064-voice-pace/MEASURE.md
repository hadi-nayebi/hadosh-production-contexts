# J0064 / P049 — B032/B033 voice pace (Hadi 02:27: "unnaturally fast")

Method: energy span at −50 dB below peak (16 kHz mono), internal pauses ≥0.15 s removed → articulation time; syllables counted by hand; F0 p5–p95 by autocorrelation (relative). Scripts: `pace.py`, `measure.py`. Scene does NOT time-stretch (clip windows = file lengths).

Reference = takes Hadi approved by ear: B007 (12-10 12:09), B015-02 / B027 / B030 (12-11 02:29).

| line | text | syl | speech s | w/s | **syl/s** | F0 range st | verdict |
|---|---|---|---|---|---|---|---|
| B007 (approved) | Starting with what you already know… | 48 | 8.84 | 3.17 | **5.43** | — | ref |
| B015-02 (approved) | That twice belongs to the numbers… | 12 | 2.50 | 4.00 | **4.80** | — | ref |
| B027 (approved) | Now draw an arrow… Two numbers make one direction. | 20 | 3.86 | 3.89 | **5.18** | — | ref |
| B030 (approved) | One number only gives an amount… | 24 | 4.64 | 3.66 | **5.17** | — | ref |
| B032-01 | The canoe and kayak pointed almost the same way. | 13 | 2.16 | 4.17 | **6.02** | 9.1 | ❌ too fast (+16%) |
| B032-02 | Their direction gave us a clue to their meaning. | 12 | 2.14 | 4.21 | **5.61** | 6.2 | ❌ fast + flat |
| B032-03 | Now look at the canoe and the hovercraft. | 11 | 2.24 | 3.57 | 4.91 | 6.2 | ✅ (a bit flat) |
| B032-04 | Their arrows point almost opposite ways. | 10 | 2.26 | 2.65 | 4.42 | 9.7 | ✅ |
| B032-05 | Yet both are boats. | 4 | 1.38 | 2.90 | 2.90 | 7.7 | ✅ |
| B033-01 | Keep that picture for later. | 7 | 1.10 | 4.55 | **6.36** | 6.6 | ❌ too fast (+22%) |
| B033-02 (Codex m-muse-005, NOT PLACED) | Now, back to the tray. | 5 | 1.32 | 3.79 | 3.79 | — | ✅ use |
| B033-03 (Codex m-muse-005, not placed) | Can you spot another pair… | 18 | 3.46 | 3.18 | 5.20 | — | ✅ audition vs B033b |
| B033b (live, stem-derived) | Can you spot another pair… | 18 | 3.66 | 2.73 | 4.92 | — | ✅ |

Approved band: **4.8–5.4 syl/s** (median 5.2). Fail = >5.5. Original cut (music-masked, approximate): B032-01 ≈5.3, B033-01 ≈5.8 syl/s — the cut takes were not slower in general, so the cut is no reference; Hadi's approved takes are.

Why VOICE_FAL's check missed it: its band 3.1–3.7 words/s was measured over the whole file incl. head/tail silence (B032-01 → 3.66) and words/s ignores word length. Fixed in VOICE_FAL.md: syllables/s on the speech span, band 4.8–5.4.

Gaps: B032/B033 lines are separate files; sentence gaps are set by JSON placement (P050 keeps 0.4–0.7 s).

Also found: live B033 still has the "Now, back to the tray." hole (~212.9–214.1 s, b031-035.json `missing` note) although Codex delivered B033-02 on 12-10 17:53 (sha e33a3326…, matches Drive). → P050 places it.

HQ: m-muse-011, commit f9e2e19 on muse/section-zero-polish (HQ-only; no card).
