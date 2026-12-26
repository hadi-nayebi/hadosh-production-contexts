# Unit 1 · Ravi v5 · changes and final QA

Made Dec 22, 2026, 21:28–22:00 EST. Built from a copy of Cut 13 `Atelier.blend` with all of v4's changes, plus the changes below. Cut 13, Drive and GitHub were not touched.

- **Video:** `Unit-01-Ravi-v5.mp4`. 1280×720, 30 fps, 1356 frames, **45.20 s**. Cut 13 was 43.00 s and v4 was 46.53 s. 12.2 MB, with audio.
- **Downstream:** if adopted, Units 2–6 start **66 frames (2.2 s)** later than in Cut 13. v4 would have pushed them 106 frames.
- **Render:** 1197 frames reused exactly from Cut 13, v4 or an earlier v5 pass. 191 frames rendered, at about 5.6 s per frame.

## Changes (edit / render / verify)

| # | Change | Edit | Render | Verify | Result |
|---|---|---|---|---|---|
| V5-1 | Pause after "Where would you begin?": 2.91 → **1.57 s** | 0.11 s + 5 s audio | 8:18 (89 fr) | 0.7 s | PASS |
| V5-2a | WORDS: true parabolic arc out of the book | 0.10 s | 1:29 (16 fr) | 0.2 s | PASS |
| V5-2b | NUMBERS: true parabolic arc out of the CRT | 0.01 s | 1:29 (16 fr) | 0.4 s | PASS |
| V5-2c | ENGLISH: true parabolic arc out of the book | 0.02 s | 2:03 (22 fr) | 0.5 s | PASS |
| V5-2d | "1, 2, 3…": true parabolic arc out of the CRT | 0.01 s | 1:29 (16 fr) | 0.4 s | PASS |
| V5-3 | All 4 labels grow from a dot to full size along the arc | <0.01 s | 2:59 (32 fr) | 1.5 s | PASS |

"Edit" is how long the script takes to apply the change. My own scripting and diagnosis time isn't included: the whole job took about 32 minutes of wall time.

## What the old path really was (v4)
- **Sideways:** ease-out, so it ran fast, then crawled into the landing.
- **Height:** a straight line down from a high start, plus a small hump. On screen the top of the hump was only **0–12 px above the launch point**, so the motion read as a straight, slow downward glide.
- **Kink:** a separate 5-frame straight "pop" came first, with a speed jump of up to 30 px/frame where it handed over to the flight.
- **Length:** 22–27 frames in total.

## New path (v5)
- **Sideways:** constant speed.
- **Height:** follows gravity every frame, so it is fast going up, slows at the top and speeds up coming down. I checked that the second difference equals −g on every frame.
- **Peak:** **80–85 px above the launch point** on screen.
- **Length:** **16 frames**, landing on the same spot and the same frame as before.
- **Rebounds:** all three are unchanged. They match the old ones over 40 frames to within 1e-6.
- **Gravity:** the camera looks down at 33° and the labels fly toward it, which flattens an arc on screen. So the flight uses about 2× the rebound gravity, 0.050–0.058 instead of 0.023–0.030.
- **Growth:** each label is invisible the frame before launch. It starts at 3% scale in the page or CRT glass, grows every frame and slows as it nears the apex, then reaches 100% exactly at the apex (frames 7–8). It never goes above 100%.

## Objective QA checklist

| Item | Result | Evidence |
|---|---|---|
| On-screen spelling and capitals vs locked transcript | PASS | WORDS, NUMBERS, ENGLISH, "1, 2, 3…", LANGUAGE MODELS, Google, LLM, DICTIONARY |
| Sync, visual cue within ±1 frame of its word | PASS | 121/125 words within 1 frame. The 4 others ("At a few points") fall during the pencil stroke, have no cue of their own, and the stroke still ends on "stop" (`logs/word-alignment.csv`) |
| Text size on a phone | PASS, 1 flag | Label glyphs 42–57 px; LANGUAGE MODELS 39 px. Google on the CRT is about 31 px including g/l, so its cap height is about 21 px. **Flag** |
| Contrast (large text ≥ 3:1) | PASS, 1 flag | NUMBERS 5.1, ENGLISH 4.0, WORDS 3.3, LANGUAGE MODELS 7.9, Google 7.6, LLM 7.8. **"1, 2, 3…" gold on wood measures 2.7:1. Flag** |
| Safe areas (title-safe 90%) | PASS | All labels and their arcs stay inside. The highest point is y = 233 px |
| Clipping and intersections in flight | PASS | Mesh overlap test (BVH) on every frame from launch+2 to the last rebound: 0 hits |
| Black, duplicate or stuttered frames | PASS | 0 black frames. Duplicates only inside deliberate holds |
| Flicker | PASS | The only luma jump > 1.5 is at 40.6 s, where the book closes. The same jump is in Cut 13 |
| Shimmer and aliasing | PASS | Still stretches are pixel-still (diff < 0.05) |
| Motion | PASS, 1 note | Speed changes smoothly along every arc, and the v4 kink is gone. Landing speed is 39–47 px/frame with no motion blur. Motion blur is off film-wide, the same as Cut 13 |
| Camera push and hand-off to Unit 2 | PASS | v5's last frame is pixel-identical to Cut 13 frame 1290. The step into Unit 2's first frame is the same as in Cut 13 (11.98) |
| Audio loudness | PASS | −14.5 LUFS, true peak −2.1 dBTP. Units 1–6 are −14.3 to −14.7, so it matches and was left alone |
| Audio clicks and joins | PASS | Largest sample step at the 4 joins is 0.0022 (typical in the mix: 0.088). Music repeats whole beats. 0 clipped samples |
| Lead-in / lead-out | PASS | Music from 0.03 s. 0.49 s tail |
| Long holds (> 2.5 s) | 1 flag | 26.3–29.9 s: about 3.6 s still. That covers the "think" pause after "find the next move", then "Starting with what you already know about…", up to the WORDS pulse on "words". Cut 13 had 3.2 s here |

## Flagged, Hadi's call (not changed)
1. **"1, 2, 3…" contrast is 2.7:1**, under 3:1. Its gold colour was a v3 choice. A darker rim, like NUMBERS has, would fix it, but it means re-rendering about 300 frames (about 30 min).
2. **"Google" on the CRT is small:** cap height is about 21 px, just under the 24 px guideline. Scaling it up about 15% would fix it.
3. **3.6 s of stillness at 26.3–29.9 s:** part of it is the deliberate "think" pause.
4. **The LANGUAGE MODELS sign** drops in place on the back bench. It doesn't launch from the book or CRT, so it wasn't re-arced.
