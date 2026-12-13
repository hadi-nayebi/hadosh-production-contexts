# 3.2 Quadrillion Tokens — Claude "scale" cut · director's plan

Branch `quadrillions/claude-scale`. One cut. Built the Section Zero way: a video-agnostic player
(`engine/`), one video-specific decision layer (`video.json`, `direction.json`, `cues.json`) and one
asset layer (`assets/`). Every number below is either measured from the voice track or taken from a
cited standard (see **Sources**).

## 1. The idea in one line
**Make an unimaginable number physical.** If every token were a 1-centimetre amber tile, one month of
Google's tokens is a cube 1.47 km on a side standing in a model city. The film measures, then shows
the stream at work, then traces where it began.

## 2. Style and personality — "the model room"
- **World:** an architect's model room at dusk. Every building, desk and object is a matt warm-grey
  plaster maquette under one low raking sun (elevation 12°, from the left-front), with distance haze
  that dissolves the horizon into the gallery dark. Nothing else in the world has colour.
- **Character:** the token. It is the only coloured, luminous material in the film: deep amber resin
  with a glowing rim. It is always shown at its true scale relationship (1 token = 1 cm tile); when it
  moves it moves as a stream of tiles. Its position is tracked across every shot boundary.
- **Voice of the picture:** calm, exact, quietly astonished — a surveyor's film, not a hype reel.
  Measurements are shown, never shouted. One HUD device only: a Plex Mono scale readout in the
  lower-left ("frame width 4 cm", "1 tile = 1 token"), the way Powers of Ten carries its meter.
- **Type:** IBM Plex Sans (titles, labels) and IBM Plex Mono (numbers, readout, sources). Cream
  `#F4E9D8` on the dark scene, amber `#FF9A3C` only for token quantities.
- **Camera grammar (one move type per unit, each with a reason):**
  - U1 *Measure*: pull back (from one token to the whole month) — reveals scale.
  - U2 *Work*: track sideways along a street of stations — a process passing by.
  - U3 *Origin*: push in through a lit window to a 2017 desk — going back to the source.
  - U4 *Road ahead*: pull back and rise to the city again — the whole picture.
- **Motion identity:** signature easing `cubic-bezier(0.22,1,0.36,1)` (ease-out-quint) for ~80% of
  moves; duration palette 0.25 / 0.5 / 1.2 s; one entrance: rise 12 px + fade, words staggered 60 ms.

## 3. Script
The published narration, in Hadi's own recorded voice (master take, 25 lines). Three changes, each from
Hadi's earlier notes or the facts:
- L01 opens with "Did you know…" (Hadi's r2 note P8): a re-take in Hadi's cloned voice, delivered by ChatGPT.
- L13 "are read in another" uses past-tense /red/ (r2 note P7): a re-take in Hadi's cloned voice; the master
  says /ri:d/. Checked by forced alignment.
- L23 "a model of a language" → "a model of language" (the stray article is cut at zero crossings).
Words added, removed or re-spoken: 5 of 345 (≈1.5%), well inside the 20% allowance. Every other line is the master take.

Facts checked (see `plan/facts.md`): 3.2 quadrillion tokens/month and 9.7 trillion in May 2024
(Pichai, Google I/O 2026); ≈330× in two years; ≈300 trillion tokens of usable public human text
(Epoch AI, 90% CI 100T–1Q) → 3.2Q is ≈10.7×; "Attention Is All You Need" (Vaswani et al., 2017).

## 4. Pace and pauses (measured)
- Lines are placed on the recording's own phrasing; nothing is time-stretched.
- Gaps between sentences 0.6 s, between thoughts 1.2 s (pause research: 0.6 / 1.2 s),
  2.0 s at unit boundaries, so a scene change never lands mid-thought.
- Running rate ≈ 139 wpm over 148 s (target ≤ 140 wpm; natural speech ≈ 156).
- "Let me say that again" and "Think about it" are followed by holds where nothing new enters.

## 5. Load rules used on every beat
≤ 4 new elements per beat; ≤ 6 labels and ≤ 8 chunks per frame; ≥ 0.5 s between attention events;
labels appear on the spoken word, stay 2–6 s; readable text ≥ 63 px line height, titles 96–120 px,
all inside title-safe 90%, contrast ≥ 4.5:1; strokes ≥ 2 px (primary ≥ 6 px).
Camera holds still for the reading time of any label (≈ 0.3 s per word + 0.5 s).

## 6. Beat sheet
Film times from `cues.json`. "Plate" = Blender render used as a layered 2.5D scene; "Seq" = true 3D
camera sequence.

### U1 · Measure (0 – 39.9 s) — place: the model city at dusk
| # | Time | Line | Picture | Text (on the word) |
|---|---|---|---|---|
| 1 | 0.0–8.0 | L01–L02 | **Seq.** Macro on one amber tile engraved "token" among neighbours ("the", "ing", "pre"…); the camera pulls back at a constant zoom rate, five decades in 6.2 s, until the whole tile surface is the top of a 1.47 km cube in the city. Readout counts frame width 4 cm → 3 km. | "3.2 quadrillion tokens" (Plex Sans 110 px) + "every month" on settle; source "Google · Sundar Pichai, I/O, May 2026" on "by Google's own count". |
| 2 | 8.0–13.4 | L03 | A small cube (213 m) rises beside it: "May 2024 · 9.7 trillion". A ×-counter runs 1 → 330. | "more than 300× in two years" |
| 3 | 13.4–21.6 | L04 | A third cube (669 m) rises: "all usable public text written by people". | "≈300 trillion tokens (Epoch AI estimate)" |
| 4 | 21.6–25.4 | L05 | The month cube is cut into 11 equal slabs; one slab lights cream = all public text. | "about 1/10" |
| 5 | 25.4–27.1 | L06 | Hold. Nothing new enters. Slow 2% push. | — |
| 6 | 27.1–38.2 | L07 | The lit slab's text cycles through the month cube again and again: an amber loop of tiles; counter ×1…×10. | "more than 10× · every month" |

### U2 · Work (39.9 – 87.8 s) — place: one night street of stations in the same city, then the city from above
Camera grammar: track sideways (a process passing by). Plates S1–S5 are joined by horizontal whips along the street;
S5 whips up into the night city. The amber token stream runs the length of the street.
| # | Time | Line | Picture | Text |
|---|---|---|---|---|
| 7 | 39.9–46.2 | L08 | The stream leaves the month cube and runs down into a night street. | — |
| 8 | 46.2–53.3 | L09–L10 | Search kiosk: a question card in, a written answer out. A microphone: speech becomes a line of text. A page stack becomes one summary card. | "rain today?" → "Light rain after 4 pm" · "see you at six" · "Summary" |
| 9 | 53.3–59.3 | L11–L12 | Further stations, counted. | "millions of hours of speech become text" · "billions of searches answered in written words" |
| 10 | 59.3–63.2 | L13 | A sign read in another language. | "Where is the station?" · "¿Dónde está la estación?" |
| 11 | 63.2–71.3 | L14 | End of the street: a cold electron stream beside the amber token stream. | "electron stream · a general form of energy" / "token stream · a general form of intelligence" |
| 12 | 71.3–78.4 | L15–L16 | Whip up to the whole night city, streets traced in amber; hold, music out, on "think about it". | "3.2 quadrillion tokens every month" |
| 13 | 78.4–87.8 | L17 | The old industrial district lights cold blue (physical power), then the amber network brightens over everything; push toward one lit window. | "industry multiplied physical power" / "could multiply cognitive power" |

### U3 · Origin (87.8 – 125.24 s) — place: one lit window in the night city, and the 2017 desk behind it
Camera grammar: push in (back to the source). Inside the room, shots change by rack focus (the desk is shot at
f/1.4–2.8), each with a small move toward the next. The desk lamp is the only light; the token is the only colour. The lamp is a downward spot, so the upright paper faces (the 2017 paper, the two cards, U4's job cards) would fall into shade and their dark ink would miss 4.5:1; a soft warm page light from the reader's side is light-linked to those faces alone, so the words read while the room keeps its night (tools/blender/u3_desk.py, `pagee=9`).
| # | Time | Line | Picture | Text |
|---|---|---|---|---|
| 14 | 87.8–90.95 | L18 | From the city, a trail of tokens leads to one lit window; the camera pushes through it on "in motion". | — |
| 15 | 90.95–94.95 | L18 | The 2017 paper on a reading stand under the lamp; title printed on the page word by word. | "Attention Is All You Need" · "Vaswani et al. · 2017" |
| 16 | 94.95–101.95 | L19 | Two standing cards joined by a dashed amber thread (translation). | "The cat sat on the mat." / "Die Katze saß auf der Matte." |
| 17 | 101.95–118.15 | L20–L22 | Top view of the desk: paper tiles "the cat sat on the", one blank resin tile; candidates mat / floor / sofa hover. Attention threads from the blank to every earlier tile, thickness = how much it matters (illustrative weights); "mat" drops in on "predicting". | "predict the next word" · "attention" · "illustrative example" |
| 18 | 118.15–125.24 | L23 | Two token streams from the window build the Transformer on the desk layer by layer (7 rendered build stages, cross-faded): text makes the model. | "the Transformer" · "a model of language" |

### U4 · The road ahead (125.24 – 151 s) — place: the same desk with a ruler from 2017 to today, then the city
Camera grammar: pull back and rise (the whole picture).
| # | Time | Line | Picture | Text |
|---|---|---|---|---|
| 19 | 125.24–131.0 | L24 | Rack focus to a plaster ruler across the desk; on "how one ability grew into another" a token stream runs along it, revealed from the 2017 end toward today. | — |
| 20 | 131.0–135.25 | L24 | Tokens leave the ruler along arcs to three job cards and work along them. | "contract summary" · "translated notice" · "two bids compared" |
| 21 | 135.25–138.75 | L25 | Hold on the 2017 end while "twenty seventeen" is said, then one pan along the ruler landing on "today". | "2017" · "today" |
| 22 | 138.75–144.6 | L25 | Out through the window (it shrinks into the dark facade), then up to the night city and its month cube. | "understand it · use it · live through it" (word-timed) |
| 23 | 144.6–151 | — | End title over the city; the score closes on its own ending; picture fades 150.3–151. | "3.2 quadrillion" · "tokens every month · Google alone" · "an explainer series · part 1" |

On-screen text never says the model "learns": the series defines learning later, for the harness. The picture
shows text building the model.

## 7. Sound
All decisions in `assets/audio/cues.json`; `tools/audio/mix.py` builds `assets/audio/mix.wav` and writes the
measured table `reviews/audio-table.md`.
- Hadi's voice anchors the mix: −14 LUFS integrated, ≤ −1 dBTP (two-pass loudnorm, linear).
- Score: ChatGPT's original score (keys, pad, pulse stems, delivered to the shared Drive), fitted to this cut
  only at its bar lines: its stop lands just before "think about it", its pulse returns at the start of U4.
- Music ≥ 22 dB under the voice on every line, ducked 8 dB (50 ms attack, 400 ms release).
- Silence as an effect: the score leaves after "at this scale" so "think about it" lands alone.
- One effect only: air past the camera as it pushes through the window into 2017 (86.05–87.55 s), inside a
  2.2 s speech gap, 12 dB under the narration. No noise beds.

## 8. Render
Blender 5.3 Cycles (CPU) for every plate and the two 3D sequences; the player composites plates,
parallax, text and token flows in canvas 2D and is captured frame by frame (headless Chromium,
1920×1080, 30 fps) then muxed with ffmpeg.

## Sources
- ITU-R BT.1359 (AV sync), Guo et al. 2014 (video length and speaking rate), Cowan 2001 (working
  memory ≈ 4 chunks), Mayer's multimedia principles (signalling, temporal contiguity),
  BBC Subtitle Guidelines §9.2 (text size), SMPTE ST 2046-1 (safe areas), WCAG 2.2 1.4.3 / 1.4.7
  (contrast, background audio), Material motion durations, Section Zero `STANDARDS.md` (muse/sz-jobs).
- Facts: see `plan/facts.md`.
