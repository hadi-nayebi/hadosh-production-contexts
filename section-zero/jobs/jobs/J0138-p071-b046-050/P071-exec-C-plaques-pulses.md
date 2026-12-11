# P071 EXECUTE prep C — plaques (step 3) + pulse onsets (step 9)

- Worker C, one phase only. No HQ write, no GitHub push, no edit to `P071-job.md`, no message to Hadi.
- Start: 2026-12-11 05:14:14 EST. End: 2026-12-11 05:16 EST approx (see final report for exact end).
- Authority: PLAN steps 3 and 9 in `P071-job.md`; IMG-T and JSON-P playbooks in `hidden_files/playbooks/`.

## 1. Plaques

### Style source (measured from audit, not invented)

Root asset `label-size` note in `hidden_files/audit/root.json`: NotoSans-Bold, cap 36 px as rendered at 1280×720, asset 4× with node scale 0.25, solid opaque cream plaque, padding ≥0.38 cap, 2 px darker rim + tight shadow, ink RGB (60,60,38) on cream RGB (248,239,216). `label-longer-history` uses the identical recipe. New plaques copy that recipe exactly.

SVG evidence: root assets include `crt-llm.svg`, so the player already uses SVG image assets. Each plaque is therefore supplied as UTF-8 SVG (scene-size intrinsic dimensions, pushable as text) **and** 4× PNG + lossless WebP per IMG-T playbook (`SVG→PNG`, WebP lossless or PNG, 2× or more; here 4× to match `label-size`). Integrator choice: prefer SVG for text crispness if the fragment image node accepts it in the spike; otherwise register the WebP with `w/h` = 4× pixels and node scale 0.25. Do not register both under one id.

### Measurements

Font size 51 scene px gives measured cap height 36 px (PIL `textbbox("H")` height at NotoSans-Bold 51). Padding 16 px horizontal = 0.44 cap. Height 78 scene px (not 67 like `label-size`, because `History`/`Speed` descenders `y`/`p` clipped at 67 in the first render — visually checked, then regenerated; cap unchanged). Contrast ink on cream = **9.82:1** (WCAG relative luminance), above the ≥7:1 target and ≥4.5:1 floor, independent of background because the plaque is opaque.

| id | text | scene box (px @720p) | asset px (4×) | cap px | contrast |
|---|---|---:|---:|---:|---:|
| `label-history` | History | 219×78 | 876×312 | 36 | 9.82:1 |
| `label-speed` | Speed | 185×78 | 740×312 | 36 | 9.82:1 |
| `label-houseboat-void` | houseboat | 303×78 | 1212×312 | 36 (cap ref; word is lowercase) | 9.82:1 |
| `chip-q` | ? | 56×78 | 224×312 | 36 (cap ref) | 9.82:1 |

Files in `hidden_files/p071-assets/`: `<id>.svg`, `<id>.png`, `<id>.webp` for each id above, plus `manifest.json` with per-file bytes and sha256, style source, and measurements. Suggested repo destination at integrate time: `system/scenes/assets/opening/muse/b046-050/` (PLAN step 3), registered in fragment `assets` only; `label-size` itself is reused by reference, not remade.

Visual check: `label-history.png` and `label-speed.png` read back as images; text exact, descenders inside plaque, rim/shadow present, no clipping.

## 2. Pulse onsets

### Method and blocker

No ASR tooling on this machine (`whisper`, `faster_whisper`, `vosk`, `speech_recognition`, `librosa` all absent; `ffmpeg`, `numpy`, `scipy` present). JSON-P playbook allows envelope estimation labelled as estimated.

Placed clips were read via the GitHub connector (`get_file_contents`, ref `muse/section-zero-polish`, path `section-zero/muse-polish/system/scenes/assets/audio/voice/placeholder-ravi/B04x_voice.wav`). B046, B047, B048 downloaded and **sha256-verified identical** to the fragment asset hashes; saved for analysis in `hidden_files/p071-voice/` (clips not moved, fragment untouched). The B049 request then returned **HTTP 429 (rate limit)**, which is a hard stop for that provider in this task, so B049/B050 were **not** retried or fetched by another route. Drive name search found no `B046_voice`/`B047_voice`/`B049_voice`/`B050_voice` files. Therefore:

- `fourth`, `perpendicular`, `three`: **envelope-measured** on the actual placed clips (10 ms RMS windows, 16 kHz decode; segment boundaries below).
- `size`, `history`, `direction`, `plane`: **proportional estimates only**, clearly labelled, ±0.35 s. They must be re-measured on the placed B049/B050 clips before VERIFY can pass V-G. Do not ship these four as measured.

### Envelope evidence (clip-local seconds)

B046 (3.400 s): speech segments 0.18–1.89, 2.055–2.68, 2.82–3.22. Silence 2.68–2.82, then `fourth` fricative/vowel 2.83–2.95 (RMS 0.002 at 2.81 → 0.048 at 2.83 → 0.173 at 2.85), `number` from ~3.02. Stressed onset `fourth` = **2.83**.

B047 (5.201 s): pause 3.52–3.66, then `perpendicular` syllables per 3.67–3.76, pen 3.79–3.91, **dic 3.92–3.98** (stressed), u-lar 4.06–4.22; `to` ~4.25–4.34 (weak), `all` 4.37–4.53, pause, `three` 4.66–4.86 (RMS 0.005 at 4.64 → 0.056 at 4.66). Stressed onsets: `perpendicular` (dic) = **3.92**, word onset 3.67; `three` = **4.66**.

### Proportional model for B049/B050 (estimates)

Assumed speech start 0.25 s and end duration−0.25 s (measured lead/tail on B046–B048 ranged 0.18–0.37 / 0.18–0.34), syllable-proportional allocation with sentence pauses absorbed in the ±0.35 s range. B049: 35 syllables, 8.119 s clip; `size` syllable index 17, `history` 20 (stressed first syllable), `direction` stressed syllable index 32. B050: 28 syllables, 6.000 s clip; `plane` index 20.

### Pulse table

Signal `at` = scene onset − 0.17 (attack 0.15 + peak lead 0.02, JSON-P/PLAN clock sheet); peak = onset − 0.02. Scene onset = placed clip start (job doc) + clip-local onset.

| word | beat | clip start | clip onset | scene onset | signal `at` | basis |
|---|---|---:|---:|---:|---:|---|
| fourth | B046 | 297.085 | 2.83 | 299.92 | 299.75 | envelope-measured |
| perpendicular (dic) | B047 | 301.381 | 3.92 | 305.30 | 305.13 | envelope-measured |
| three | B047 | 301.381 | 4.66 | 306.04 | 305.87 | envelope-measured |
| size | B049 | 311.975 | ~4.00 | ~315.98 | ~315.81 | **estimate ±0.35** |
| history | B049 | 311.975 | ~4.70 | ~316.68 | ~316.51 | **estimate ±0.35** |
| direction (rec) | B049 | 311.975 | ~7.30 | ~319.28 | ~319.11 | **estimate ±0.35** |
| plane | B050 | 320.991 | ~4.25 | ~325.24 | ~325.07 | **estimate ±0.35** |

Spacing check on these values: perpendicular→three 0.74 s, size→history 0.70 s, all others >2 s; all ≥0.5 s, none simultaneous. Estimated rows could move ±0.35 s on re-measurement, which could break size→history spacing — recheck after measuring B049.

Suggested signal names per JSON-P: `pulse-tag-q-b046` (fourth), `pulse-axes-b047` (perpendicular), `pulse-axes-b047-three` or per plan target ids, `pulse-label-size-b049`, `pulse-label-history-b049`, `pulse-rays-b049` (direction), `pulse-plane-b050`; integrator must match actual node ids built in execute steps 4–8. Shape: scale +10%, attack 0.15, release 0.20, eased, no colour change.

## Release

Prep C complete. Plaques ready to register; three pulse onsets envelope-measured, four estimated pending B049/B050 clip access after the GitHub rate limit clears (or Ravi supplies the clips / alignment). This worker releases; verify must be a different worker.
