# Section Zero — Muse polish audit (0:00 → 9:23.833, Beats 001–086)

Prepared by Muse, 2026-12-09, for a beat-by-beat walkthrough with Hadi. **Nothing in the film has been changed.** This file and the README are the only things on the branch.

- Base: `section-zero/opening-1d` @ `2e35928` ("Restore both Direction language reveals and remove river effects").
- Cut inspected: *Section Zero - Direction - Full Review Cut.mp4* (Drive `1J58Q0n5RBjmZ6C7s0Ny1NGmpLBzTovR3`), MD5 `9302c465ab6e107fee6fce15a5380913` (matches restored-review.md), 22,081 frames, 30 fps, 1280×720.
- Scope: everything up to the second wide language-space reveal (end of Beat 086, 9:23.833). Beat 087 onward (dictionary / word equations / text calculator) is out of scope and is not touched or proposed here.
- Doc comments are referred to as **#n** in the order Hadi wrote them (6 Dec 22:16 → 7 Dec 00:38 ET). #21 ("Imagine") now only applies to Beat 105, and #33 applies to Beat 088. Both are outside this scope and are left open for the calculator pass.
- Evidence (frames, contact sheets, measurements, mock-ups) is kept on Muse's machine under `~/workspace/section-zero/polish/` (`frames/`, `before/`, `after/`, `tools/`). It is not committed because the connector only pushes text. Each item below names its evidence file.

## How to read the verdicts

| Verdict | Meaning |
|---|---|
| **DONE — close** | ChatGPT's 7 Dec pass already handled it, and the frames confirm it. Muse proposes replying on the Doc comment and resolving it after Hadi agrees. |
| **POLISH (picture)** | A small picture-only change. No narration change. Muse can do it. |
| **DECIDE** | Needs Hadi's call before anything happens. |
| **VOICE** | Needs a new narration take in Hadi's cloned voice. Muse has no access to that voice service, so these are queued, not done. |

## How fixes would be applied (once discussed)

The current cut is a chain of Python/OpenCV passes over earlier MP4 masters (see `direction/full-review/*.py`). Their source packages live in Drive ZIPs, for example *Section Zero — Direction — Full Review Source.zip* and *Section-Zero-grounded-computer-editable.zip*. The `section-zero/index.html` + `direction.json` on this branch is the older standalone 1D build: a test render here does **not** match the current cut (different tray, sailboat yacht, BIGGER prop). So it cannot be used to re-render the approved opening.

Muse's plan, following the method ChatGPT used:
1. Each approved fix becomes one small script in `section-zero/muse-polish/patches/`. It reads the MD5-pinned review cut, changes **only** the listed frame range, and copies the audio packets unchanged.
2. Fixes that need real geometry (camera retimes) are re-run from the Drive source package for that pass, with the same inputs and only the changed curve.
3. Every output is checked frame by frame against the original outside the patched range (it must be identical), and gets a before/after strip. It is uploaded to a separate "Muse polish" Drive folder, never over the current review cut.

A local headless renderer works: sandbox Chromium plus Playwright with request routing, about 2 s per frame. OpenCV/FFmpeg patching also works here.

---

## Walkthrough in film order

### 1. Beat 001 · 0:00.000–0:05.267 · "The opening question" — #4 (drop MEAN)
- **Now:** WORDS lands near the book and NUMBERS near the CRT. The LLM reflection is on the screen. No MEAN or MEANING prop at any frame (checked 0:00–0:05 at 0.66 s steps).
- **Verdict:** DONE — close.
- **Evidence:** `frames/B001.jpg`

### 2. Beat 003 · 0:09.367–0:14.100 · "Turn words into numbers" — #1 ("turn into numbers and back")
- **Now:** "Turn each word into numbers in such a way that a computer could understand what they mean." The picture already shows the round trip: WORDS → a looping arrow → "1, 2, 3…".
- **Proposed:** Keep the narration. The "and back" idea is taught in Beat 010 (decode four → yacht), and the loop arrow already shows it here. Adding "and back" now would front-load decoding before the viewer needs it.
- **Verdict:** DECIDE (recommend: keep and close). If Hadi wants the words: VOICE.
- **Evidence:** `frames/B003.jpg`

### 3. Beat 007 · 0:23.900–0:31.333 · "Words, numbers and the Transformer" — #2, #3, #5, #7, #8
**#2 Transformers or language models?**
- **Now:** The narration says "…the language model that researchers at Google built." The picture still raises the ceramic word TRANSFORMER on the back table and shows "Google" on the CRT.
- **Proposed:** Keep the TRANSFORMER prop. It now works as the name of what Google built, while the spoken word stays "language model". The Doc comment can be closed with that note.
- **Verdict:** DECIDE (recommend: close). Picture and words differ on purpose, but say if you want the prop to read LANGUAGE MODEL instead.

**#3 Bulb not noticeable**
- **Now:** Lamp B is applied. A warm bulb with a glow on top of the CRT appears from about 0:27.6 (`before/B007_crop.jpg`). It is clearly readable at full size. At phone size it is about 15 px.
- **Verdict:** DONE — close. Optional extra: one soft 6-frame brightening on the word "Google" so the eye goes there.

**#5 Transformer lettering unclear; match the bulb colour; better font?**
- **Now:** Cream ceramic letters on the back table, low contrast against the warm wood. The letters also tumble in on entry, which is the intended ceramic fall.
- **Proposed:** Re-tint the TRANSFORMER letter faces toward the lamp's warm amber, add a slightly darker bevel edge for contrast, and keep the same font and mesh so it matches WORDS, NUMBERS and ENGLISH (those use URW Bookman Demi per the README). Changing the font would make it the only odd one out.
- **Verdict:** POLISH (picture), frames about 0:28.4–0:31.3. DECIDE on colour only.
- **Evidence:** `frames/B007.jpg`, `before/B007_28.6.jpg`, `before/B007_29.6.jpg`

**#7 / #8 "you" after talking about computers**
- **Now:** "Starting with what you already know about words and numbers, you can discover…". Beat 002 already set this up: "Suppose I gave you every word in English."
- **Proposed:** Keep it. Speaking straight to the viewer ("you") is the normal teaching voice in explainer videos (3Blue1Brown and Veritasium both do it). The "you" here is the viewer solving the puzzle, not the computer. An A/B test isn't needed.
- **Verdict:** DECIDE (recommend: keep and close).

### 4. Beat 009 · 0:36.433–0:43.967 · "One number for every word" — #6 (camera timing, depth; Blender; push 80 → 90)
- **Now:** The camera pushes from the wide workshop to the overhead tray in about 2.2 s (0:36.63 → 0:38.83). Measured frame-to-frame camera speed (`tools/camera_motion.py`, `before/B009_camera.txt`, plot `before/B009_camera_speed.png`):
  - It starts with no ease-in: 0 → 12 px/frame in 4 frames.
  - **A visible hitch at 0:37.07:** speed drops to 2.9, then jumps to 26 on the next frame.
  - Several more surges (peaks of 37 and 36 px/frame) and a small snap on landing at 0:38.87.
  - For comparison, the approved computer push in Beat 048 has its largest frame-to-frame speed jump at 2.4. Here it is 23.
  - Background: once close, the table is an enlarged, smeared wood texture (`frames/B009.jpg`, from 0:38.3).
- **Proposed (minor, no Blender):** Re-time the same move with one smooth ease (green curve in the plot), keeping the same start and landing frames and length. Add a gentle depth-of-field blur that grows with the push, so the soft wood looks like focus falloff rather than a low-resolution texture.
  - Blender would be the right tool for real 3D depth. But it means rebuilding the room, and every later shot that reuses the workshop would have to match it. That is a big change for an "almost done" film. Muse recommends the retime plus focus falloff now, and Blender later only if Hadi still scores it under 90.
- **Verdict:** POLISH (picture). It needs the opening source package from Drive to re-run the move. DECIDE: retime only, or retime plus depth blur.
- **Update 2026-12-09:** Hadi chose SMOOTH SPEED ONLY. Patch built without the Drive package: `tools/b009_retime.py` re-samples the rendered push (frames 1098–1169) along one quintic ease. Largest frame-to-frame speed jump 13.6 → 1.12 (Beat 048 reference 0.99); 0 jumps > 1.5 (was 21). See CHANGELOG.md. **Pending Hadi's approval** of the before/after clip.

### 5. Beats 012 & 015 · 0:52.133–1:21.267 · number line — #10 ("line or numbers? or line number?")
- **Now:** The Beat 012 narration was rewritten ("But suppose you only had the numbers…"). Beat 015 still says "…before we put a single word on **the line**."
- **Proposed:** "…on the **number line**." It is the standard term and matches what is on screen.
- **Verdict:** VOICE (one word, Beat 015 only). DECIDE: queue it, or accept "the line".
- Spotted while checking (picture): in Beat 012 at about 0:52.8 and Beat 015 at about 1:19.1, the departing vessel row and the "anything" label slide up over the tray rim instead of fading inside it (`frames/B012.jpg`, `frames/B015.jpg`). **POLISH:** fade those exits out before they reach the rim (about 8 frames each).

### 6. Beat 018 · 1:36.733–1:44.700 · "Try left and right" — #11 (galleon sticker covers the arrows)
- **Now:** The arrows themselves are now visible, but the "galleon" label rides directly on the marker with zero clearance. Its bottom edge and drop shadow sit on top of the marker disc for the whole beat (`before/B018z.jpg`).
- **Proposed:** Lift the label about 14 px, scale it to 90%, and add a short teal stem down to the marker. The marker and both arrowheads then read clearly as they move.
- **After (mock-up on real frames):** `after/B018_97.6_compare_v4.jpg`, `after/B018_101.5_compare_v4.jpg` (top = now, bottom = proposed).
- **Verdict:** POLISH (picture), patch over 1:36.7–1:44.7.

### 7. Beat 021 · 2:01.433–2:09.367 · "One more number" — #12 (camera move must be perfect)
- **Now:** The overhead → perspective tilt runs about 2:05.9–2:06.9. Measured: peak 4.7 px/frame and largest jump 2.05, similar to the approved Beat 048 reference (2.4). No held or doubled frames. The old rail and plaques fade during the tilt as noted in restored-review.md (`frames/B021_move.jpg`, `frames/B021_pop.jpg`).
- **Verdict:** DONE — close. Optional: stretch the 1.0 s tilt to about 1.4 s, but the narration timing gives little room.

### 8. Beats 027–032 · 2:45.067–3:27.733 — #19 (prefer "word" to "arrow", check other places)
- **Now:** Beat 049 was fixed ("…gave the word a direction"). Earlier lines still say "arrow": Beat 027 "Now draw an arrow from the center to each boat", Beats 029, 032 and 034 "arrows point…", Beat 041 "Which two arrows…".
- **Proposed:** Change one line, so it doesn't become repetitive: Beat 027 → "Now draw an arrow from the center to each **word**." The rest is fine, because "arrow" is the shape on screen. The connection is made once here and paid off in Beat 049.
- **Verdict:** VOICE (one line). DECIDE.

### 9. Beat 030 · 3:06.100–3:13.733 · "Why directions help" — #13 (directions vs single numbers, A/B)
- **Now:** "With one number we could compare size. With directions we can see when words are alike in more than one way." This is the point Hadi asked for: directions are more expressive than single numbers.
- **Verdict:** DONE — close. The larger "this is how models think" idea is carried later, in Beats 079–080.
- **Evidence:** `frames/B030.jpg`

### 10. Beat 031 · 3:13.733–3:16.500 · "More vessel words" — #14 (plaques all at once)
- **Now:** The seven plaques now arrive one after another, about 0.35 s apart, starting with coracle (`frames/B031.jpg`).
- **Verdict:** DONE — close.

### 11. Beat 036 · 3:58.000–4:03.867 · "A third direction" — #15 (camera sloppy)
- **Now:** Measured 13 speed jumps over 1.5 px/frame (largest 4.2) during the lowering move, against 4 in the approved Beat 048 push. The cause is visible in `finish_third_axis_handoff.py` / `workshop_room_and_pair.py`:
  - The retiming clock (`PchipInterpolator(np.arange(238,243.41,.2), [7,7,7,9,12,18,25,…,135,143,143])`) has step sizes 2,3,6,7,8,8,8,7,6,6,5,5,5,**3**,5,**3**,5,5,6,5,6,7,7,8,0.
  - So the camera slows almost to a stall mid-move (about 4:00.8–4:01.4), speeds up again, and stops abruptly at 8 → 0 (`before/B036_camera.txt`).
- **Proposed:** Replace that clock with one monotone smooth ease from source frame 7 to 143 over the same 238.0–243.43 s window. That is a one-list change in both scripts, then re-run those two passes from the Drive source.
- **Verdict:** POLISH (picture). Needs the third-axis workshop package (`scopes-1/`) from Drive.

### 12. Beat 037 · 4:03.867–4:10.733 · "Above and below a reference speed" — #16 (grid appears with no wave/ripple)
- **Now:** As the beat begins, the tray grid and axes vanish over about 6 frames (4:04.0–4:04.2, `frames/B037_pop.jpg`). The two boats then lift into a "reference grid" that is only a few faint horizontal lines across the window (`frames/B037_pulse.jpg`). The "narrow pulse" in the visual notes isn't visible in the encoded frames. So when the narration says "Let this grid mark a reference speed", the viewer can barely see a grid.
- **Proposed:**
  - (a) Raise the reference plane's opacity so it reads as a plane at phone size.
  - (b) Add one ripple ring travelling out from the shared point across that plane, timed to "grid".
  - (c) Fade the tray grid over about 15 frames instead of 6.
- **Verdict:** POLISH (picture). The Doc comment should stay open until Hadi sees it.

### 13. Beat 038 · 4:10.733–4:19.933 · "The mark stays put" — #17 (mark has no clear entry)
- **Now:** An amber disc with a white rim sits at the speedboat's footprint (readable at 1280 px, about 32×16 px; `before/B038_mark_254.0.png`). From about 4:15 it shrinks to a roughly 6 px dot next to the teal houseboat dot, and is easy to miss (`after/B038_mark_258.0_compare.jpg`, left).
- **Proposed:** Two soft amber rings pulse out from the footprint on the spoken word "mark". Keep the full amber disc for the whole beat instead of letting it shrink.
- **After (mock-up, intensity adjustable):** `after/B038_mark_254.0_compare.jpg`, `after/B038_mark_258.0_compare.jpg`.
- **Verdict:** POLISH (picture).

### 14. Beats 039–047 · 4:19.933–5:00.900 · cutter area — #18 (richer motion, useful not messy)
- **Now:** After the full spatial map builds (4:20–4:27), the frame is **almost static for about 33 s** (4:27.7–5:00.9; `frames/B039_045.jpg`, `frames/B044_045.jpg`):
  - Beat 043 ("comes close… in size, history, and speed"): only the `[size, history, speed]` tag fades in.
  - Beat 044: the ceramic houseboat appears briefly, about 2.5 s.
  - Beat 045 ("Move it this way… This way… Lift it…"): the houseboat tip moves only a few pixels inside a crowded cluster, and only "speed" in the tag changes colour.
  - The two saved photographs (2D and 3D prints) show only around 4:26–4:31, though the Beat 041 notes say they stay visible.
- **Proposed (minor, no new assets):**
  - (a) Dim the other rays to about 35% while the houseboat/cutter pair is discussed.
  - (b) In Beat 043, light **size → history → speed** in the tag one word at a time as each is spoken, with the matching nudge on both tips.
  - (c) In Beat 045, move the houseboat tip a clearly visible distance along each axis with a faint ghost trail, and return it. Highlight the matching word in the tag each time ("size", "history", "speed").
  - (d) Keep the two small prints in the lower corner through Beat 041, as the notes say.
- **Verdict:** POLISH (picture), patch pass over 4:27.7–4:51.6. DECIDE: approve (a)–(d) or pick some.

### 15. Beat 051 · 5:24.900–5:32.633 · "What makes them boats?" — #20 (does it feel like a recall?)
- **Now:** The line was rewritten: "Those three properties help us tell boats apart. So where in these directions is the part they all have in common?" It no longer claims to be a recall. It is a fresh question that Beats 052–055 answer.
- **Verdict:** DONE — close.

### 16. Beat 062 · 6:46.333–6:54.233 · "Where the houseboat differs" — #22 ("Look at the houseboat")
- **Now:** "Look at the houseboat. That little step from the tip of boatness sets it apart…"
- **Verdict:** DONE — close.

### 17. Beats 063–072 · 6:54.233–7:48.200 · copy to origin / shared origin — #23 ("common origin with higher dimensions — better or worse?")
- **Now:** The house step is copied back to the shared origin (Beat 063), the house fan opens a local map at its tip (Beats 065–066), and then everything is traced back to the same origin as the boats (Beat 072). Frames are clean (`frames/B062.jpg`, `frames/B063.jpg`).
- **Answer:** A common origin is correct. Every embedding is a position measured from the same zero point, however many dimensions there are. The "local map at the tip" is a teaching zoom on differences from the cluster's average. Beat 072 then reconnects it to the shared origin, which is the right order.
- **Verdict:** DONE — close with that explanation.

### 18. Beats 067–068 · 7:21.467–7:33.667 · materials — #24 (sorted by price/durability)
- **Now:** "Wood, brick, and stone can be sorted by price or by how long they last." Cost opens on "price" with a continuous material-cost axis. The added Beats 069–070 are archived.
- **Verdict:** DONE — close.
- Spotted while checking (picture): a small splice glitch at **7:27.4** (about frames 13,423–13,425; `frames/B067_68_pop.jpg`):
  - The background vignette steps brighter in one frame.
  - The "floor area (sq m)" label shows doubled for one frame, then jumps about 10 px right.
  - About 1 s later the labels fade out and return as "age" / "floor area" without units.
  - **POLISH:** cross-fade the splice over about 6 frames and keep one label style (recommend: no units, matching the later views).

### 19. Beat 079 · 8:27.367–8:34.467 · "Three directions in the house view" — #25 ("add: this is the concept space")
- **Now:** "This is our concept space. We chose three directions for this view of the houses…"
- **Verdict:** DONE — close.

### 20. Beats 081–082 · 8:43.067–8:56.900 · families — #26 (useless sentence)
- **Now:** The sentence Hadi flagged ("We can change what we see inside one cluster…") is gone. The families regroup into "Found in nature", "Things we make", "Things we do" and "Properties" (`frames/B081.jpg`).
- **Verdict:** DONE — close. Note: the Doc still rates Beat 082 *Weak* ("Patrol, sport, and transport cluster together, too. Each describes something people do."). In the picture this works. If Hadi wants it tighter, that is a VOICE item and optional.

### 21. Beat 083 · 8:56.900–9:03.900 · "Will a different word find the same idea?" — #27 (no surprise, make it a discovery)
- **Now:** "We've been following the idea of a boat. If I change the word you hear, can you still find the same idea?" The English fan shrinks to one neighbourhood and twelve language neighbourhoods grow from a shared origin (`frames/B083.jpg`). It is posed as a question before the reveal.
- **Verdict:** DONE — close.

### 22. Beats 084–085 · 9:03.900–9:17.900 · boat / barco — #28 (enter the language space; mention Google translation?)
- **Now:** "In English, it's boat. In Spanish, it's barco. See where the Spanish example lands." Then: "The name changes. The idea of a vessel that travels on water is still recognizable in both languages." Google is not mentioned.
- In the picture, the close-up on English + Spanish holds nearly still for about 9 s (9:07.4–9:16.4, `frames/B084.jpg`). The "matching gold rays" are thin and don't stand out from the fan.
- **Proposed (picture):** On "still recognizable", brighten and thicken the gold ray in both neighbourhoods together and draw a faint dashed link between their tips, so "same direction" is something you see.
- **DECIDE (Google):** Recommend **not** naming Google here. The film already credits Google once (Beat 007), and translation is a callback that lands better later, when the series covers it. Close #28 with that decision.
- **Verdict:** POLISH (picture) + DECIDE.

### 23. Beats 083/086 · the twelve-language chart — #29 (why twelve? random?)
- **Now:** The narration no longer says "twelve". The chart shows English, Spanish, Portuguese, French, Arabic, Japanese, Mandarin Chinese, Bengali, Hindi, Persian, Swahili and German. All twelve neighbourhoods use the same mini-fan drawing.
- **Proposed:** Keep twelve, but make the choice deliberate. Note in the Doc that it is a sample of widely spoken languages across scripts and families (plus Persian). Optionally swap one so it matches a published "most spoken" list.
- **Verdict:** DECIDE (recommend: keep and close).

### 24. Beat 086 · 9:17.900–9:23.833 · "Widen the language map" — #30 (needs richer animation/assets), #31/#32 (B086 part)
- **Now:** The pull-back to the second wide reveal works as restored (`frames/B086.jpg`). "boat" and "barco" clear at about 9:22, then "Now try it without either name" leads into the dictionary (Beat 087). The #32 "terrible transition" line ("We got from barco back to the idea of a boat…") and the #31 "From their directions (??)" wording are gone.
- **Proposed (#30, the one enrichment Muse recommends, picture only):** During the pull-back, each of the twelve neighbourhoods briefly lights the word for *boat* in its own language and script at the tip of its gold ray (barco, bateau, Boot, 船, قارب, नाव, নৌকা, قایق, mashua …). They all point the same way, then clear together with boat/barco on the existing cue. This gives each neighbourhood a real identity without new 3D assets. Translations need checking before use.
- **Verdict:** #31 and the B086 side of #32: DONE — close. #30: DECIDE (approve the multilingual-words treatment or not), then POLISH.

---

## Film-wide items (spotted, not from comments)

- **G1 · Encode quality.** The review MP4 video is about **720 kbit/s** at 1280×720, with a keyframe every 250 frames. A frame-difference scan shows a small image "breath" exactly on almost every keyframe (0:08.33, 0:16.67, 0:25.0, …; `tools/pops.py`). That is the encoder, not the animation. **Proposed:** encode the stable version from the lossless intermediates at CRF 16–18 (about 4–8 Mbit/s) or a 1080p master. This is a build-script change, not a picture change. DECIDE: which resolution to deliver.
- **G2 · Snap-on highlights.** Several cue highlights switch on in a single frame: yacht/4 at 1:46.1, "[8]" at 2:01.8, and the speedboat/houseboat label colour at 3:37.8 (`pops/all.jpg`). **Proposed:** 4–6 frame fades on each. This is low priority.
- Checked and **not** a problem: framing of the speedboat at the top of Beats 038–047. An early crop made the label look cut off ("eedboat"), but that was Muse's own crop boundary. In the full frame the label starts at about x=265 px and is fully visible (`before/B039_047_label_clip.png`).

## Summary table

| # | Beat · time | Verdict | Next step |
|---|---|---|---|
| 1 | 003 · 0:09.4 | DECIDE (keep) | close |
| 2 | 007 · 0:23.9 | DECIDE (keep prop) | close |
| 3 | 007 · 0:27.6 | DONE | close |
| 4 | 001 · 0:00 | DONE | close |
| 5 | 007 · 0:28.4 | POLISH + colour pick | amber re-tint |
| 6 | 009 · 0:36.6 | POLISH | smooth retime (+ depth blur?) |
| 7, 8 | 007 · 0:23.9 | DECIDE (keep "you") | close |
| 9 | (gone) | DONE | close |
| 10 | 015 · 1:12.8 | VOICE ("number line") | queue / accept |
| 11 | 018 · 1:36.7 | POLISH | lift label + stem (mock ready) |
| 12 | 021 · 2:05.9 | DONE | close |
| 13 | 030 · 3:06.1 | DONE | close |
| 14 | 031 · 3:13.7 | DONE | close |
| 15 | 036 · 3:58.0 | POLISH | monotone camera clock |
| 16 | 037 · 4:03.9 | POLISH | visible plane + ripple |
| 17 | 038 · 4:10.7 | POLISH | pulse + hold mark (mock ready) |
| 18 | 041–045 · 4:27.7 | POLISH, pick (a)–(d) | focus + tag + motion |
| 19 | 027 · 2:45.1 | VOICE (one line) | queue / accept |
| 20 | 051 · 5:24.9 | DONE | close |
| 22 | 062 · 6:46.3 | DONE | close |
| 23 | 063–072 · 6:54 | DONE (explained) | close |
| 24 | 068 · 7:27.5 | DONE (+ splice glitch fix) | close / patch 7:27.4 |
| 25 | 079 · 8:27.4 | DONE | close |
| 26 | 081 · 8:43.1 | DONE | close |
| 27 | 083 · 8:56.9 | DONE | close |
| 28 | 084–085 · 9:03.9 | POLISH + DECIDE (no Google) | gold-ray link |
| 29 | 083/086 | DECIDE (keep twelve) | close |
| 30 | 086 · 9:17.9 | DECIDE (multilingual words) | then patch |
| 31 | 086 | DONE | close |
| 32 | 086 (B086 part) | DONE | close |
| 21, 33 | 105 / 088 | out of scope | calculator pass |

Counts (in scope, 31 comments): **15 already done** (#3, 4, 9, 12, 13, 14, 20, 22, 23, 24, 25, 26, 27, 31, 32). **5 where Muse recommends keeping as is and closing on Hadi's OK** (#1, 2, 7, 8, 29). **9 picture-polish items** (#5, 6, 11, 15, 16, 17, 18, 28, 30), plus 3 spotted glitches (rim exits at 0:52.8/1:19.1, the splice at 7:27.4, snap-on highlights) and the encode setting. **2 one-line voice takes** queued (#10, #19).
