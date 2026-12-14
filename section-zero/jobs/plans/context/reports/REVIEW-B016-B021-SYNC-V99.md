# REVIEW-B016-B021-SYNC-V99 (row 24969, ravi-reviews, 2026-12-13 19:18 EST)

## Verdict: DRIFT (proven B016, B017, B019, B020; B018 in sync; B021 not proven either way)

Live v99 `7197065f` is identity-exact vs v98 (195 beat windows, frames
byte-identical; `work/compartments/card_v99.json`, `work/compartments/schema.md`
§ Identity at migration). Compartments preserved the film, including the stale
visual cues the Unit 2 v4 worker measured on v97
(`plans/context/units/unit-02/consolidation_v4.json` film_items). v98 fixed the
Ravi-take voice drift (B013–B031); it did not move these cues. So the 1:24
visual drift is still live in v99, in both voice modes (one speech onset per
beat for every mode, schema.md § Voice).

Fix row minted: **25182 FIX-B016-B020-CUE-DRIFT-V99** (owner noema, lane noema,
pending) — beat-local / word-anchored values only, never absolute seconds.

## Method (analytic, from artifacts on disk; no GitHub calls)

- Voice word times: `plans/context/units/unit-02/groundtruth/ASR_WORDS_LIVE.json`
  (faster-whisper word times, live v97 mixed clock; B019 fresh ravi-b019).
  Beat windows/onsets unchanged v97→v99 for these beats (desc_v4 beat_start ==
  v99 fragment `timing.src[0]` for B016–B021, checked in
  `work/compartments/wt/system/scenes/section-zero/b016-020.json` +
  `b021-025.json`).
- Visual events: root cues in
  `work/compartments/wt/system/scenes/section-zero-b001-035.final.json` (`cues`).
  Cue values live in the legacy picture clock, so a correctly-placed cue sits a
  constant baseline before its spoken word (clock composition). Per beat, the
  baseline = median(cue − ASR word) over that beat's cues that WERE moved with
  the voice; offset for a stale cue = (cue − word) − baseline. Negative =
  visual ahead of voice. Baselines: B016 −3.43 s (6 moved cues, spread
  −3.58…−3.38), B017 −3.44 (8 cues, −3.52…−3.42), B018 −3.39 (5 cues),
  B019 −3.53 (recap-word/numbers), B020 −2.43 (5 cues, −2.49…−2.35; baseline
  shifts after the B019 hold). The tight spreads (±0.1 s) are the control:
  moved cues are in sync, stale cues stand out by whole seconds.
- Panel/frame evidence: `plans/context/units/unit-02/desc_v4.json` panels
  P15–P26 (t0_local/frame_local), frames
  `plans/context/units/unit-02/groundtruth/v1/p15.jpg`…`p25.jpg` and
  `groundtruth/v2/p20a.jpg`, `p21a.jpg`. NOTE: those frames were re-expressed
  on the live clock by beat-local offset (consolidation_v4 frames item), so
  they show intended content, not the drifted live moment; they were not used
  as timing evidence.

## Per-beat table

Voice onset = beat start + beat-local `at` (speech-onset sync point, same in
MIXED and RAVI ONLY by construction); ASR first word in brackets.

| beat | voice onset MIXED (film s) | voice onset RAVI ONLY | principal visual event (cue) | visual film-equiv. s | offset s | verdict |
|---|---|---|---|---|---|---|
| B016 | 89.71 [ASR "Maybe" 89.62] | 89.71 (same `at`=0.290) | size guide in, `size-more` 81.233 vs "more" 90.68 | 84.66 | **−6.01** | DRIFT |
| B017 | 97.99 [ASR "but" 97.82] | 97.99 (`at`=0.204) | era tag, `era-earlier` 90.253 vs "earlier" 99.78 | 93.69 | **−6.08** | DRIFT |
| B018 | 105.13 [ASR "Move" 104.91] | 105.13 (`at`=0.245) | carriage left, `trial-left` 102.077 vs "left" 105.45 | 105.47 | +0.02 | in sync |
| B019 | 113.06 [ASR "So" 112.97, ravi-b019 both modes] | 113.06 (`at`=0.209) | recap tag, `recap-one` 104.393 vs "one" 113.59 | 107.92 | **−5.66** | DRIFT |
| B020 | 123.21 [ASR "We" 123.03] | 123.21 (`at`=0.313) | leaf/key cards, `closing-build` 112.853 vs "build" 123.61 | 115.29 | **−8.32** | DRIFT |
| B021 | 132.26 [ASR "You" 132.06] | 132.26 (`at`=0.397) | tag [8] begins (desc_v4 P26, frame_local 1.422) | — | not measured | indeterminate |

## All stale cues measured (offset s, visual − voice)

- B016 (all 9): size-maybe −6.01, size-choose −6.09, size-numbers −6.11,
  size-more −6.01, size-carefully −6.07, size-suppose −6.17, size-these −6.05,
  size-three −6.09, size-vessels −6.07. (size-order…size-larger moved: in sync.)
- B017: era-galleon −6.06, era-earlier −6.08, era-move −6.06. (Other era-*
  moved: in sync.)
- B018: trial-left +0.02, trial-right 0.00, trial-smaller −0.16,
  trial-bigger −0.30, trial-size 0.00 — all |offset| ≤ 0.35, in sync.
- B019: recap-one −5.66, recap-number −5.74, recap-identify −5.90,
  recap-and −5.54, recap-assign −5.98, recap-order −6.42, recap-aspect −6.74.
  (recap-word/numbers moved; recap-their/express/meaning sit −0.5…−1.0 off
  baseline, consistent with the new ravi-b019 pace — not counted as drift.)
- B020: closing-build −8.32, closing-map −8.30, closing-size −8.28,
  closing-era −8.24; closing-meaning −2.28, closing-all −2.24,
  closing-words −2.26 (moved +6.00 when voice moved +8.28).
  (closing-what…closing-independently moved: in sync.)

These match the v97 measurement (2.3–8.3 s ahead) and the known voice moves
(+6.00 B016–B018, +8.28 B020), confirming nothing changed v97→v99 for cues.

## NOT re-measured (do not read past this)

- No fresh ASR this run, in either mode: word times are the on-disk
  ASR_WORDS_LIVE.json (v97 mixed; B019 ravi). Ravi-only word times beyond the
  shared onset are by construction (schema identity note: Ravi first words
  land where Hadi's do; internal pacing of Ravi takes was not re-checked).
- No warm frame renders (render_slot.sh ≥4/beat not run): visual timing is
  cue-vs-ASR analytic, controlled by the moved-cue baselines above, not
  pixel-verified on v99. Frame paths listed are the re-expressed panel frames.
- B021: no stale cue found in the root cue table and its node times are
  numeric legacy values whose intended word anchors are not documented on
  disk, so no honest offset could be computed. B021 needs the frame check
  (or word-anchor documentation) before any in-sync claim.
- Live head `7197065f` taken from the row/card, not re-fetched (0 GitHub calls).

---
Landed 2026-12-14 (row 47912 ESC-SYNC-REPORT-LAND-0930, token liaison0930-1214): this report was Ravi-local only (gitq QUEUE grep=0) and absent at Noema head 47253177 (n-1415); enqueued via jobcommit so 25182 Execute proceeds, B016 size-* first, beat-local/word-anchored values only.
