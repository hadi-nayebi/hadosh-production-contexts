# Section Zero, Beats 001–035 — final round, motion and defect fixes

`section-zero-b001-035.final.json` is built by **`tools/final_round_fixes.py`** from the batch-7 record `section-zero-b001-035.json`. The batch-7 file is never edited. Every run rebuilds the final file from it, so each fix stays a readable, repeatable JSON edit. The script also writes `section-zero-b001-035.final.fixlog.json`, which lists every changed node and track with its time window and reason.

Rules followed (Hadi's): every change is a JSON edit (keys, eases, layer order, grade keys, node grades, opacity, signals and cues) or a generic player feature. Nothing is a pixel patch, and nothing film-specific is in the player. Defects copied from the cut are fixed, not reproduced. The content and design of the cut are kept.

This pass did **not** touch: the `audio` array, audio assets, `player.html`, `capture2.py` or image assets (other workers).

## How "smooth" is checked (new)

- **`tools/scene_motion.py`** is a generic evaluator. It replicates the player's sampling, clocks, cues, shared tracks, motionPath segments and node visibility, and checks every node on the 30 fps frame grid. The kinds of problem it flags:
  - **STOP-START**: a move slows to almost zero at an in-between key, then carries on in the same direction. It is checked per axis and on the combined x/y path.
  - **KINK**: one axis stops while the other keeps moving (the in-between keys of the two axes don't coincide).
  - **BACKSTEP**: the move steps backwards for a single frame.
  - **JUMP**: a one-frame position step.
  - **POP**: opacity goes from ≤0.1 to ≥0.9, or back, within one frame.
  - **GRADE-STEP**: the stage grade steps in one frame.
- **`tools/validate_scene.py`** now runs it. Every hit is an **error** (`--no-smooth` skips the check).
- One annotation is honoured: `"deliberateCut": "<why>"` on a node lets its opacity cut in one frame. It is used only on the photo `flash`.
- Result on the final file: **0 errors, 0 warnings, smoothness hits 0**. The batch-7 file has 323 hits: POP 3, STOP-START 200, GRADE-STEP 26, JUMP 7, KINK 78, BACKSTEP 9.

How a broken move is rebuilt (`smooth_move` in the fixes script) keeps the same start, end and duration in every case:
- **Sparse keys** ("through"): one monotone cubic through the axis's own key values at the original key times. It has zero speed only at the real start, at the real end, or where the axis truly turns back. It is written back as per-frame `linear` keys.
- **Dense per-frame measurements from the cut** ("fit"): a Gaussian smoothing on the frame grid (σ = 3 frames), with the exact rest values held at both ends. The kernel is positive, so a one-way move stays one-way.
- **The 'anything' setting tool** (Hadi's example): the player's `motionPath` segment form. It is one cubic path through the same points at the same times, driven by **one** `pathProgress` track with a single smooth ease.

## Fixes

| # | What was wrong | Frames / time (original timeline) | JSON path | Fix and why |
|---|---|---|---|---|
| F01 | **B009: the keyboard swung over the tray.** The `computer` keys after local 37.3 s were straight-line extrapolations (scale 5.8×, roll 27°). | 1120–1170 (37.3–39.0 s) | `computer.tracks.x/y/scale/angle` (keys after local 37.3 s = scene 38.067 s) | The keys now continue the push: x/y/scale keep the last fitted velocity, plus a smooth exit acceleration right and up (+1600/−700 px/s²). The roll stops smoothly over 0.3 s (holds about 14.9°, no new roll). |
| F01 | The computer could draw over the tray. | push, 36.6 s → | root order: `camera` split into **`camera-room`** (room plate) and **`camera-props`** (tray, book and shadow passes). Order: room, table, camera-room, title, **computer**, camera-props, … | The computer now sits under every tray layer, so it cannot cross the tray. Beats that named `camera` now name both halves. |
| F02 | **Teaching-clock freezes and skips in the middle of moves.** ChatGPT's 1D splice holds made props stutter. | hold 56.13 s; skip 63.97 s; hold 79.77–81.25 s; skip 96.93 s | `teaching-handoff/teaching.clock` | Each one is moved to the nearest moment where the whole teaching subtree is still (measured): hold → 56.30 s (local 55.20); skip → 63.55 s (local 62.15→62.32); hold → 80.10 s (local 78.67), so the skip at 81.25 s now falls over a still stretch; skip → 96.43 s (local 95.0→95.2). Props now move continuously. Actions shift by at most 0.5 s and stay on their narration (the voice clips are not moved). Kept, because nothing moves there: the holds at 48.33, 71.67 and 120.8 s, and the skips at 103.97 and 111.77 s. |
| F02 | **The 'anything' setting tool exit was broken into parts.** x keys at +0.21/+0.84/+1.04 s and y keys at +0.21/+0.60/+1.04 s, all `smooth`, so the tool stopped at each key. | 2289–2314 (76.3–77.1 s) | `…/eight-word-setter/setting-tool` and `setting-tool-shadow`: `motionPath` (3 segments), `tracks.pathProgress` (one smooth ease, local 74.8633→75.6933), x/y = 0, `angle` one smooth move 0→14 | One continuous curved move through the same points in the same 0.83 s. |
| F03 | **Exits slid over the tray rim.** | 1576–1586; 2292–2302; 2368–2384 | `tracks.opacity` on `clear-key-carrier`, `clear-key-cast-shadow`, `setting-tool(-shadow)`, `withdraw-yacht`, `withdraw-galleon`, `arbitrary-word-and-slip` | Each item lifts and fades out (smooth, about 10 frames) before it reaches the inner rim. The frames come from renders. |
| F04 | **Splice brightness jumps** copied from the cut: the 8.33 s seam; hold steps at 121.42–121.78, 125.85 and 129.55 s; D1 steps at 193.73–223.70 s, including the flickers at 5818/5821 and 190.78–190.85. | whole film | `grade.keys`: 35 keys → 6, plus a `grade.why` | One grade per continuous shot. The opening grade holds from 0 to 36.6 s (the 8.33–36.6 s grade, which covers most of the shot). Then the smooth push transition (kept), the teaching grade held from 38.967 to 125.867 s, **one** smooth transition across the hand-off cross-fade and tilt (125.867→127.667 s; it replaces the hold step and the dip into the darker tilt grade), and one held grade from 127.667 s to the end (the time-average of the old keys). B020's last-frames darkening is not reintroduced: there is no step there. |
| F04 | Node grades that matched the old steps. | — | `two-numbers.grade`, `coordinate-tags.grade`, `wordmap-names.grade`, `word-map.grade`, `snapshot/…/print-photo.grade` | Each is re-expressed as N′ = inv(G_new) · avg(G_old over the node's time) · N, so each element keeps its average look under the new held grade. `tilt-set`/`vessels` are unchanged (they sit inside `two-numbers`). |
| F06 | **The received counter stopped at every key.** The counter carries the 4 token to the yacht (B010). Per-axis eased keys made it stop at each one, and its arc started from rest while the keyed moves were still running. | 1329–1550 (44.3–51.7 s) | `received-counter.tracks.x/y/angle`; `motionPath`/`pathProgress` removed | The path and keys are evaluated on the frame grid and become one smooth per-frame curve per axis, with the same start, end and timing. |
| F06 | motionPath joints that were not tangent-continuous. | — | any node with a segment-list `motionPath` | The joints are made C1 (averaged handles). The same points are kept. |
| F07 | **D2:** the plane names jumped to full strength in one frame. | 5812 (193.75 s) | `label-size`, `label-longer-history`, `label-more-recent`, `wordmap-label-*`: `tracks.opacity` | One cross-fade over the boats → word map cross-fade (193.733–194.7 s). |
| F07 | **D3:** the names' glide had a hard start and stop, and a 0.2 px zig-zag. | 5813–5839 | `wordmap-label-longer-history/-more-recent.tracks.x/y` | Two keys per axis, smooth ease, the same 0.9 s. |
| F07 | **D4:** ghost capsules (the kayak lingered at 13%, the canoe at 2.5%). | 6066–6092 | `capsule-kayak/-canoe.tracks.opacity` | Both reach 0 by 6066 (202.2 s). |
| F07 | **D5:** the speedboat slide moved in 1-2-3 px steps, and the amber ray copied them. | 7007–7123 | `speedboat-set.x/y`, `ray-speedboat-amber.angle`, `-halo/-core.stretchX`, `-ring.x`, `-head.x` | Each of the four moves (7007–7036, 7052–7071, 7072–7090, 7101–7123) is one smooth two-key move on every track, so the ray follows the same curve. |
| F07 | **D6:** the print shrink stepped backwards. | 6266–6295 | `print-shadow/-card/-picture` x/y/stretch/scale | One smooth move (the "fit" rebuild, F99). |
| F07 | **D7:** the flash rose again on its second frame. | 6260–6261 | `flash.tracks.opacity` (+ `deliberateCut`) | It rises straight to the 0.916 peak, then decays the same way as before. |
| F07 | **D8**, the B019 recap plaque swap, ring pulses, size-axis dim, label dims at the 5724 splice, and the words dot: one-frame opacity steps and hand-overs. | 54; 3226; 4739; 5260–5408; 5631; 5724; 6570/6571; 6591/6594 | `tracks.opacity` of `ray-houseboat`, `ray-speedboat`, `pulse-origin/-yacht/-canoe/-kayak`, `size-axis-galleon`, `clear-key-cast-shadow`, `words-dot` … (generic rule in `f07_pops`) | Every opacity change of ≥0.3 within one frame, or a `hold` step, now takes 4 frames with a smooth ease and ends at the same moment. Kept as cuts by design: the book's page turns (B002, approved), the photo flash rise and the flash glare. |
| F08 | **Batch-5 leftovers:** the runabout sat about 4 px low, with a filled pin dot where the cut has a ring. | 4545 → | `runabout-set.tracks.y = -4`; `runabout-pin-dot.path` (fill → 1.6 px stroked ring) | Fixed. |
| F08 | The green galleon-size highlight was at full strength; the cut has about 30%. | 3940–4739 | `size-axis-galleon.tracks.opacity` | Held at 0.33 from the draw. The old hold step from 1 to 0.328 at 157.96 s is gone, and the later dim is kept. |
| F09 | **Emphasis (Hadi):** props pulse when the narration names them. | see cues | player: new generic signal type **`pulse`**. JSON: `signals.pulse-*`, `cues.say-*`, the scale tracks of the named nodes, `story.emphasis_rule`, `units[*].theme_rules.emphasis` | 9 pulses (list below). Each swells 1.12–1.16× (attack 0.08 s, release 0.35 s) at the word's onset, from `scratch-final/audio/word_times.json`, converted back to the original timeline. |
| F99 | **Every other stop-start, kink, back-step and jitter** found by the check. | many | listed one by one in `section-zero-b001-035.final.fixlog.json` (fix "F99") | Each move is rebuilt as one continuous move (see "How a broken move is rebuilt"). It covers, among others: the english label and shadow scale (B002); pencil-flight-2 and junction-ring (B004–005); the comparison cards' drift in B013–B016 (comparison-canoe/galleon/yacht, fired edges, projected slips, withdraw-canoe/-yacht/-galleon, the folding rule); the ordinal index; the era folio/travel; the recap tag and reader; the closing atlas, keeper and ribbon; the coordinate tags; the motor yacht, galleon, runabout, kayak and canoe on the plane; the arrow heads; the print; and the speedboat ray. |

### Pulses (F09), original timeline

| cue | time (s) | word (beat) | nodes |
|---|---|---|---|
| say-numbers-b007 | 26.115 | "numbers" (B007) | b8-numbers, b8-numbers-shadow |
| say-four-b010 | 45.050 | "four" (B010) | received-four |
| say-numbers-b021 | 125.680 | "numbers" (B021) | tag-galleon |
| say-galleon-b024 | 148.435 | "galleon" (B024) | galleon |
| say-canoe-b032 | 197.150 | "canoe" (B032) | chip-canoe |
| say-kayak-b032 | 197.510 | "kayak" (B032) | chip-kayak |
| say-canoe-b032b | 202.625 | "canoe" (B032) | chip-canoe |
| say-houseboat-b034 | 218.428 | "houseboat" (B034) | chip-houseboat, chip-houseboat-teal |
| say-speedboat-b034 | 219.238 | "speedboat" (B034) | chip-speedboat, chip-speedboat-amber |

Mentions left out on purpose:
- **The prop's own entrance or bounce lands on the word.** The B001/B002/B003 bounces already land on it. The B009 value and word cards, and the B028 kayak and B025 runabout, arrive on the word.
- **The prop is moving, and a swell would fight the move.** The B035 speedboat slide and its ring pulses, and the B029 yacht ring pulse.
- **There is no prop of its own on screen.** In B012, B016 and B019, the numerals for "numbers" are part of larger art.

## Times for the B007 shift at integration (absolute scene times after 31.333 s)

All of these are in the ORIGINAL timeline. Shift them by Δ:
- **Signals:** `pulse-four-b010`, `-numbers-b021`, `-galleon-b024`, `-canoe-b032`, `-kayak-b032`, `-canoe-b032b`, `-houseboat-b034`, `-speedboat-b034`. They use the cues `say-*`, so shift the cues. `pulse-numbers-b007` (26.115 s) sits in B007 itself: if B007's visuals are stretched by a root clock, re-place it at the word's new onset.
- **Grade keys:** 36.6, 38.966667, 125.866667, 127.666667, and the end key (`duration`).
- **Clocks:** the clock keys of `computer` and `teaching` are local and move with their parents. The new `teaching.clock` entries (56.3/56.6, 63.55/63.5833, 80.1/81.25, 96.4333/96.4667) are in parent (scene) time, like the others.
- **F03 fades:** written in each node's local time from scene frames 1576–2384.
- **F07:** the D2 window 193.733–194.7, the D5 windows 7007–7123 and the D4 end at 202.2 are written as key times in nodes without their own clock.

## Not changed / notes

- **Beat 018** is kept faithful. Nothing in B018 moved, except that the teaching-clock skip before it is now at 96.43 s instead of 96.93 s. B018's own timing is unchanged from 96.47 s.
- **Approved Beats 001–005** got defect fixes only: the opening grade seam, the words-dot pop, the english label stop-starts and the pencil/junction ring stop-starts.
- The **snapshot print** asset `snapshot-6258.webp` is the system's own frame 6258. With the new held grade, `print-photo.grade` compensates by the average. The cleanest fix is for the asset worker to re-run `tools/snapshot_b031_035.py` on the final scene.
- The **views** layers (B009 push, B021 tilt) keep their known render nondeterminism at cross-fade frames. Identity checks use the same frame grouping.
- Renders and contact sheets: `~/workspace/section-zero/polish/scratch-final/motion/` (before = batch-7 file, after = final). The render script is `render_ba.sh`.

## Integration (2026-12-10): remade assets, clean audio, B007 final take, snapshot

Built by **`tools/integrate_final.py`**. The script first re-runs `tools/final_round_fixes.py` (batch-7 record → motion stage), then applies the steps below as plain JSON edits. Two full runs give byte-identical files. The script's own change list is stored in the scene under `integration.log`. The scene is now **0:00–4:00.145 (7,204 frames)**.

### 1. Image assets (asset swaps; the JSON only repoints ids)
All of them come from `scratch-final/assets/REPLACEMENTS.json` and live in `system/scenes/assets/opening/muse/final/`. The sha256 is checked on every run, and the provenance is in each asset's `note`.

| asset id (JSON `assets.*`) | new file | used by |
|---|---|---|
| `lamp-bulb-unlit`, `lamp-bulb-lit` | lamp-bulb-cold.webp, lamp-bulb-lit.webp (2×, from ChatGPT's bulb renders) | `lamp/bulb-unlit`, `lamp/bulb-lit` (B007) |
| `upright-language-models` (was `upright-transformer`) | upright-language-models.webp, **final wording, approved by Hadi** | `b8-transformer`, `handoff-transformer` |
| `upright-language-models-warm` (was `upright-transformer-warm`) | upright-language-models-warm.webp | `transformer-warm` |
| `crt-llm` | crt-llm.svg (thinner strokes, spacing and glow like the cut) | `crt-llm` |
| `yacht-print-motor` | yacht-print-motor.webp (3×, from ChatGPT's spatial/yacht.png) | yacht prints B009–B019 |
| `canoe-/yacht-/galleon-stone-glazed`, `yacht-selected-glazed`, `anything-word-glazed` | glazed word tags (3×, NotoSans) | word tags B009–B019 |
| `badge-open`, `badge-close`, `badge-suffix` | badge-*-ink.webp (re-inked olive-black glyphs) | `[8, −5]` badge (B020–B021) |
| `recap-tag-clasp` | recap-tag-clasp-cream.webp | `recap-clasp` (B019) |
| `label-size`, `label-longer-history`, `label-more-recent` (were `standin-label-*`) | label-*.webp (4×, with the faint plaque) | plane names B022–B035 |
| `chip-*` (14) | chip-*.webp (3×, real alpha) | word-map chips B031–B035 |

- **Label canvases** grew by 12 px on each side, so the faint plaque is not clipped. `label-size` box [1065,446,85,43] → [1053,434,109,67]. `label-longer-history` and `wordmap-label-longer-history` [294,262,230,52] → [282,250,254,76]. `label-more-recent` and `wordmap-label-more-recent` [290,548,309,53] → [278,536,333,77]. On the word-map labels, the absolute x/y tracks moved by the same −12 px, so the lettering stays where it was on screen.
- **"anything"** is in sans, for consistency with the other tags. A serif version that matches the cut is on disk at `anything-word-glazed-serif.webp` (unused). **Hadi to decide.**
- The stand-in notes are gone from every remade asset and its node `why`. No referenced asset is a stand-in any more.

### 2. Audio (JSON `audio`, `assets`, `beats[].audio`)
- **Clips:** 47, from `scratch-final/audio/audio.final.json`. Voice is one clean file per line (`assets/voice/lines/*`, ChatGPT's separate takes, and the new B007 and B032/B033 takes). Music is the real score only (`assets/audio/score/workshop-score.mp3`, 7 placements with 1 s equal-power splices and slow gainKeys levelling). There are no beds, no sound effects and no stems.
- **Voice level:** every voice clip is ×0.891 (−1 dB). True peak is −1.2 dBFS (ebur128), integrated loudness −18.6 LUFS.
- **Removed from `assets`** because nothing references them any more: score-bed…score-bed-7, sfx-english/-meaning/-numbers/-words, tray-impact, dialogue-stem (voice + contacts), dialogue-stem-b021, and the old 1D voice-07.
- **Beats:** each beat's window and clip list comes from `beat_audio`.
- **B033 gap:** the "Now, back to the tray." line has **no clean take** (requested from ChatGPT). Its slot, about 212.9–214.1 s, is left free. `lines.json` is corrected: the B033b file holds only "Can you spot another pair whose arrows point in similar directions?".

### 3. B007 stretch and the shift after it (JSON `root.clock`, `cues`, `grade.keys`, `duration`, `beats`, `units`)
The new B007 take is 2.145 s longer. B007 now runs 23.9–33.478 s.
- **`root.clock` = [[0,0],[29.4,29.4],[31.35,29.78],[33.4663,31.333]]** (scene time → film time). Everything under the root keeps its batch-7 times.
  - **Up to 29.4 s, unchanged.** The words and numbers pulses, the lamp warming (27.9–29.03 s) and the LANGUAGE MODELS sign rising (28.7–29.27 s) already land on "words" (25.67), "numbers" (26.12) and "language models" (28.76–29.6) in the new take.
  - **29.4 → 31.35 s.** Film time moves only 0.38 s here, during a still moment: the sign is up, the lamp is lit and nothing moves. The narration says "built on the transformer that researchers".
  - **31.35 → 33.466 s, at 0.73 speed.** The fork diagram fades, Google is revealed on the spoken "Google" (reveal 31.99–32.29, word 32.02), and the lamp goes out (32.4–33.16) before B008.
  - Every breakpoint sits where nothing moves, checked with `tools/scene_motion.py` (smoothness hits: 0).
- **After B007, visuals = T − 64/30 s (2.1333 s).** That is Δ rounded to whole frames, so every later visual samples exactly the batch-7 frame grid. A 0.35-frame phase made the smoothness check report 8 sampling stutters. The 11.7 ms difference from the audio's 2.145 s cannot be heard or seen.
  - Grade keys after 31.333 s move by the same 2.1333 s: 38.7333, 41.1, 128.0, 129.8. The end key is 240.145.
  - Teaching-clock entries, F03 fades and the D2/D4/D5 key windows sit under the root clock, so they moved automatically. Renders checked: D2 cross-fade at 195.87 s, no ghosts at 204.33 s, print over the live picture at 211 s.
- **Pulse cues** (scene time) are re-read from `word_times.json` (new timeline): say-four-b010 47.195, say-numbers-b021 127.825, say-galleon-b024 150.58, say-canoe-b032 199.295, say-kayak-b032 199.655, say-canoe-b032b 204.77, say-houseboat-b034 220.573, say-speedboat-b034 221.383. say-numbers-b007 stays at 26.115, the word's onset in the new take.
- **Story:** B001–B035 get their new windows. B036–B107 and the units after 31.333 s move by +2.145 s. B007's narration, on-screen text (LANGUAGE MODELS, Google) and title are updated to the approved take.
- **B032 visuals are not retimed.** The audio worker centred the new B032 sentences so that "canoe"/"kayak" and "canoe"/"hovercraft" land on the capsule draws (checked: frame 5979 at 199.3 s = spoken "canoe").

### 4. Snapshot (JSON `assets.snapshot-6322`, `print-photo.grade`)
- **New picture:** the print now shows the final scene's own frame 6322 (= batch-7 frame 6258 + 64), taken with `tools/snapshot_b031_035.py --src … --out assets/opening/muse/final/snapshot-6322.webp`. That frame has the new chips and labels. The batch-7 file is untouched.
- **Grade:** `print-photo.grade` = T_print · inv(G_stage). G_stage is the held stage grade the snapshot already carries (identical at 210.7 and 212 s), so it is undone exactly. T_print is the print tone measured on the cut (slightly more contrast), derived from the batch-7 values. The motion stage's average-compensation grade is replaced.

### Verification
- Validator: 0 errors, 0 warnings, smoothness hits 0.
- Identity: 40 sampled frames (every fixed spot plus 8 random), rendered twice with the same grouping. All are pixel-identical.
- Audio (`capture2.py --audio-only`): mix = voice + score exactly (residual 3e-5). True peak −1.2 dBFS. Voice sits a median 13.8 dB above the score in voiced windows. No click candidates in the mix, the voice or the score.
- Player: `player.html` Web Audio was tested headless. The AudioContext runs and all 47 sources start with their fades and gain keys, with no page errors.

## F10: one continuous music track + standard mix (Hadi 2026-12-10 13:55 / 13:58)

Why: Hadi wants the score to run as ONE continuous track (continuity), edited only on the bar grid, ducked
automatically under the dialogue (no hand-typed volume keys), mixed to a standard loudness target, all done the
way a professional editor would (standing rule 13:58). Built by `tools/integrate_final.py` step 6.

| What | Where | Practice |
|---|---|---|
| 7 per-clip score pieces (score-1..7) and their gainKeys removed; beats' clip lists updated | JSON `audio`, `beats[].audio.clips` | one continuous music bed, not a patchwork |
| Bar grid measured from the file: 67.994 BPM, 4/4, beat 0.882435 s, bar 3.529739 s, first downbeat 0.030 s, 4-bar phrases, section changes at bars 9 / 45 / 65 | JSON `music.grid` (+ `measured_by`); tool `tools/measure_music_grid.py`; ear-proxy `scratch-final/audio/music_grid_clicks.wav` | standard onset/beat tracking (spectral flux, autocorrelation tempo, least-squares grid fit) |
| Played straight, no edits: bars 1-68 from t = 0 (score 262.03 s > timeline 240.145 s, so nothing needs cutting) | JSON `music.edits` | edit only on bar lines / phrases, prefer none |
| Two-bar equal-power fade, bar 67 downbeat (232.993 s) to the bar-69 downbeat (240.052 s) that closes the last 4-bar phrase | JSON `music.fadeOut` | fade on a phrase, equal-power curve |
| Auto-duck from every dialogue clip: -10 dB, attack 0.12 s, release 0.5 s, pre-roll 0.1 s, hold 0.8 s, dB-linear ramps, 100 Hz envelope | JSON `music.duck`; computed by `player.html` and `capture2.py` (identical maths, see their headers) | sidechain / dialogue ducking (broadcast practice) |
| Bed level 0.60 (linear): dialogue over music median 12.9 dB in speech windows | JSON `music.gain` | dialogue anchored on top, bed well under |
| Master: static +5.1 dB (two-pass: pre-master measured -18.6 LUFS) then 4x-oversampled brick-wall limiter, ceiling -1.5 dB | JSON `master`; `capture2.py` (ffmpeg alimiter at 192 kHz, latency compensated); `tools/measure_mix.py` | ITU-R BS.1770 / EBU R128 loudness to the YouTube/streaming target -14 LUFS, true peak <= -1 dBTP |
| Validator checks the music grid, joins on downbeats (+-1 ms), coverage, fade on a downbeat, duck/master fields | `tools/validate_scene.py` | |

Measured (capture2.py --audio-only, ffmpeg ebur128): mix -14.1 LUFS integrated, LRA 3.3 LU, true peak -1.5 dBTP,
max short-term -12.3 LUFS; dialogue stem -18.5 LUFS (pre-master), music stem -28.9 LUFS (ducked, pre-master);
dialogue over music median 12.9 dB, p10 5.0 dB (soft word tails); no click candidates.
Browser preview: same music bus and duck; the limiter is approximated with a DynamicsCompressor (capture is the reference).
