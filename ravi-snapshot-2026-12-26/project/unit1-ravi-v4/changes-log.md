# Unit 1 · Ravi v4 — changes log

Made Dec 22, 2026. Built from a copy of Cut 13 `Atelier.blend`. Cut 13 itself was not touched.

- **Video:** `Unit-01-Ravi-v4.mp4`, 1280×720, 30 fps, 1396 frames, **46.53 s** (was 43.00 s). 12.4 MB, so a separate phone copy isn't needed.
- **How it was made:** 911 frames are exact copies of Cut 13 frames, because nothing in them changed. Only **414 new frames** were rendered (Cycles, same settings, about 5.56 s each, **38.4 min** in total). Cut 13 has 757 unique frames, so a full re-render would have taken about 70 min.
- **Times:** "Edit" is how long the script takes to apply the change to the scene. "Render" is the frames that change caused × 5.56 s. "Verify" is the automatic curve checks plus the before/after still comparison. Writing the scripts and doing the pause research was my own work time and isn't counted per change (see "Wall time" below).

| # | Change | Edit | Render (frames) | Verify | Result |
|---|---|---|---|---|---|
| A1 | WORDS comes out of the open dictionary | 0.2 s | 1 min 51 s (20) | 3.2 s | PASS |
| A2 | NUMBERS pops out of the CRT screen | 0.2 s | 2 min 2 s (22) | 2.8 s | PASS |
| A3 | ENGLISH comes out of the open dictionary | 0.2 s | 2 min 30 s (27) | 2.8 s | PASS |
| A4 | "1, 2, 3…" pops out of the CRT screen | 0.1 s | 1 min 57 s (21) | 2.8 s | PASS |
| B1 (U1-14) | NUMBERS leaves at 195–210, before the page turn | <0.1 s | 3 min 37 s (39) | 2.9 s | PASS |
| B2 (U1-27/28) | Curly arrow held 1.5 s longer (erases 440–452) | <0.1 s | 1 min 40 s (18) | 1.6 s | PASS |
| B3 (U1-46) | Next-step dot lands on "next" | <0.1 s | 33 s (6) | 2.9 s | PASS |
| B4 (U1-53) | Window daylight pulse removed | <0.1 s | 2 min 13 s (24) | 1.6 s | PASS |
| B5 (U1-39) | Faint orange ring glow removed | <0.1 s | 1 min 46 s (19) | 1.6 s | PASS |
| B6 (U1-42/47) | WORDS dim and return removed (pulse on "words" kept) | <0.1 s | 2 min 58 s (32) | 1.5 s | PASS |
| P | Pauses set to researched values (+3.53 s) | 0.1 s + audio 3.8 s | 17 min 15 s (186) | 1.6 s + audio checks | PASS (one note below) |

## What each check proved

- **A1–A4 (origins):**
  - Each label now starts at scale 0 inside its source. WORDS and ENGLISH start in the book's gutter or page, just above the paper. NUMBERS and "1, 2, 3…" start on the CRT glass.
  - Each label grows and rises out of its source over 5 frames. Then the same flight carries it to the **same landing spot**, with the same arc and ease.
  - The bounces after first contact were **not edited**, so all three rebounds are identical.
  - Stills are in `stills/pairs/A*.png`. The red box shows the only area that changed.
- **B1:**
  - NUMBERS is full size through frame 194 and gone by 210. The first page turn starts at 211.
- **B2:**
  - The arrow is fully drawn with its head on through frame 439, where it used to start erasing at 394. It is gone by 452.
- **B3:**
  - The dot is invisible at the old cue and full size 7 frames after "next".
- **B4 and B5:**
  - The curves are flat at their resting values.
  - The pixel change is below the 40-level diff threshold. Both effects were very faint, so in the picture this mostly cleans up noise and timing.
- **B6, my choice: remove both:**
  - The dim at 710–724 and the return at 829–846 had no reason in the script and were barely visible. Making them clearly visible would add a new "this matters less now" signal that the narration doesn't support.
  - The WORDS pulse on the word "words" (U1-48) is kept.
- **Nothing else moved:**
  - Each step compares every animation curve in the scene, all 180 of them on every frame, before and after the change. No step touched a curve outside its own object.
  - The 911 reused frames are exact copies of Cut 13 frames.
- **Pauses (P):**
  - All 9 voice takes are **sample-identical** to Cut 13. Each take's correlation with the original is ≥ 0.994, and the small difference is only the music underneath. They are just placed later.
  - No splice point has a click. The largest sample jump at a splice is 0.002, against 0.088 typical in the mix.
  - The music gets whole repeated beats, so it stays on the beat.
  - The picture holds a still frame at each new pause. Before each pause I checked that every curve is still there.
- **Word sync:**
  - 119 of 125 words sit within 1 frame of their cue. The other six are "At a few points, we will", which fall inside the pencil's long wavy-line stroke (U1-34). That stroke now draws slowly across the new 2.9 s "think" pause and still **ends exactly on "stop"**. There is no separate cue on those six words. Full list: `logs/word-alignment.csv`.
  - The LANGUAGE MODELS sign, the dot, the arrow and the camera push all moved with their words.

## Pauses (details in `pause-research.md`)

| Pause | Before | After | Type, target |
|---|---|---|---|
| "…what they mean." → "Where would you begin?" | 0.49 s | 0.93 s | sentence, 0.70–0.95 s |
| "begin?" → "At a few points" | 1.14 s | 2.91 s | after a question to the viewer (wait time, ~3 s) |
| "…the next move." → "Starting with" | 0.57 s | 1.47 s | idea shift + think prompt, 1.1–1.5 s |
| "…rest of the series." → "Let's try" | 0.82 s | 1.26 s | section shift, 1.1–1.5 s |

All other pauses were already in their ranges, so I left them alone.

## Not changed, flagged for Hadi

- The LANGUAGE MODELS sign still grows in place on the back shelf. It's a name board, not words coming out of the book.
- Two sentence gaps are 0.06 s and 0.10 s short of target. I left them because they join halves of one thought.
- If this version is adopted, Units 2–6 start **106 frames (3.53 s) later** in the full film. They are untouched.

## Wall time

- Started 20:09 EST and finished 21:10 EST on Dec 22, 2026, so about 1 hour.
- That includes about 38 min of rendering and one runtime restart partway through the render. The render resumed from the 238 frames already done.
