# Review: shot plan, revision 2 (second fresh reviewer)

Dec 26, 2026. Reviewed `02-boards/shot-plan.md` (revision 2) against the first review (`review-shot-plan.md`), `01-script/script-v8.md`, `plan/facts.md` and the client's gate (`/mnt/project-files/quadrillion/review-gate-checks.md`). I didn't write the plan or the first review. I recomputed every key number myself: framing, distances, speeds, text sizes, the render budget, the reading budget, and a frame-by-frame simulation of C1 and of the C5 truck.

Conventions are the same as the plan's Appendix A: 36 × 20.25 mm sensor, so the vertical half-angle is atan(10.125 / f). One more is needed. Every move in this plan is eased, so a cap has to hold at the move's peak rate, not its average. A C2-continuous quintic ease peaks at 1.875 × its average rate. The plan's signature Bézier (0.45, 0, 0.25, 1) peaks at 2.63 × its average; I measured this numerically.

## Verdict: FIX

Most of the revision is right. Fourteen of the eighteen fixes are done as asked. Three of the four the director met differently reach the same objective (F1, F9, F14), but they need the additions below. The fourth (F12) gets the title size right but makes the camera move around it impossible.

The revision also brings in, or uncovers, seven objective faults:
- the opening's word leaves the frame at the moment it becomes tokens;
- the other decks imply a 2024 history nobody has published;
- the planet-scale pictures have nothing in frame to show;
- the trail down to 2017 can't be flown as written: it passes through the deck, whips 36° per second, and squeezes through a 16 cm gap;
- the pitch and zoom caps are checked on averages;
- the bead sizes contradict each other, and nothing guards against strobing;
- the "hamburger" split isn't checked in context.

Every fix is an edit to the plan, and none touches the script. Once they're made, a check of the changed rows (C1-C4, C7-C11, lines 3-5, 23-30, K2, K8-K10, §2.1, §2.3, §2.5, A1, A4, A6, A7) is enough. No full re-review is needed.

---

## 1. The 18 fixes, re-checked

| Fix | Status | My check |
|---|---|---|
| F1 | **Met differently: accepted** | From (x +1.95 km, 450 m) to (x +2.95, 1,000 m) at 24 mm: the frame is 928 m tall. Base and top are at atan(400/1,100) = 19.98°, inside title-safe at 20.79°. The wall is 931 px and the 2024 film 2.8 px (ratio 330). The wall is whole for all of "grew". The C1 end point it relies on exposes R1 below. |
| F2 | Fixed | At 600 m and 24 mm, 2.133 px/m, so ink = 130 px. At the wide, 1.1638 px/m, so ink = 71 px and the row 87 px, the same in every row. The pull-back's duration needs R5. |
| F3 | Fixed at city scale | The deck ends 0.6 km north at 698 px right of centre, and the next deck sits at 809 px. But this fix causes R2 (line 5) and R3 (planet scale). |
| F4 | Fixed | All six sentences are plainly public text. |
| F5 | Fixed | The film is at most 2.4 m thick until the 2024 point; then the 330× swell plays on line 5's curve. Open item 1 is acceptable (section 3). |
| F6 | Fixed | No percentages. Honey appears at every lit place under the decks and stays under the blue. (R3 is about what "under the decks" covers.) |
| F7 | Fixed | At 4° depression, the shadow height is 6,371 × (1/cos 4° − 1) = 15.6 km, so the deck is in Earth's shadow and lit only by the sky, as written. At 40 km the dip is 6.4°, so the sun sits about 2.4° above the limb. The terminator is about 445 km west, inside the 714 km horizon. Correct. Optional O2 covers the sun's brightness. |
| F8 | Fixed | Rule 6 is applied everywhere. Window-scale texts are 73-105 px and every width fits its opening (A9 checked: 0.42 × characters × line height). |
| F9 | **Met differently: accepted** | Room 1's search bar as texture, with a self-contained answer, and room 4's Spanish read before the English both meet "readable within the line". The budget table checks out: 197.5 px/m; drifts of 168, 247, 245 and 198 px/s; worst edges of 856, 753, 467 and 857 px against 864. Optional O1 is needed (spline speeds and 7 px margins). |
| F10 | **Met differently: accepted** | 17 m instead of 20 m. At 35 mm the frame is 17.49 m wide (title-safe 15.74 m); the three windows span 14.8 m; 109.8 px/m gives 143-187 px people. C14's minimum time: see O9. |
| F11 | Fixed | In through the south east window, out through the north east window, both facing east. |
| F12 | **Met differently: title right, camera not** | 85 mm at 0.364 m gives 12.45 px/mm, so 7 mm × sin 80° = 86 px, and the zoom is 14.2% per second on average. But the 80° look-down makes the window entry and the turn to the board impossible. R4 replaces it with 45°, which gives 75 px. |
| F13 | **Partly** | The three speed caps are written and most speed minimums account for eases. But the pitch, yaw and focal caps, and the two short full-ease moves, are checked on average rates. Every planned zoom is within 0-12% of its constant-rate minimum, so with any ease its peak is 1.7-1.9 × the 15% cap. See R5. |
| F14 | **Met differently: accepted as consistent** | 620/v + 40/(v + 10) = 1.2 gives v = 549 m/s, and the last 20 m take 0.07 s. It's internally consistent and lets the room round trips fit. But at 18.3 m per frame it needs R6. |
| F15 | Fixed | |
| F16 | Fixed | 180 m stacks at 3.1 km and 45 mm are 139 px. Nearest ground in frame is 660 m at a pitch of about −3°. Under R5, C7's zoom ends at 38 mm, so K8 becomes 38 mm with stacks of about 117 px. |
| F17 | Fixed | |
| F18 | Fixed | The render rules are binding; 20.5 h per pass against 30.8 h at 25 s per frame; the stage-5 test gates it. R3 and R4 stay inside rule 7 (texture decks, map-to-geometry blend). |

---

## 2. Required fixes

**R1. C1 and line 3: the hero line is out of frame when it reaches the base and splits on "a word".**

- **The problem.** C1 has the line accelerate (0.73/s, 438 m/s at the end) and reach the base at 0:07.3, while the camera eases its climb and reaches (x +1.95, 450 m) only at 0:08.4. Line 3's numbers (335 m away, 78 px, 324 px above centre) are measured from that end point, which the camera doesn't reach until after the split.
- **Simulation.** I simulated it: plan path, quintic eases, focal 35 → 40 mm, and even with the pitch already at +20°. The line rises from 268 px above centre at 0:06.6 to 538 px at 0:07.0 and 730 px at 0:07.2-0:07.4. It is out of the frame top (540 px) from about 0:06.95 to 0:07.55. The split of "best", "near", "me" and "?" on "a word" is never seen, and the opening's whole idea ("a piece of one" seen, not told) is half lost.
- **The change.** Make the line slow into the base so the camera can slow with it:
  - **The word law (§2.1).** The rise is exponential and eases to rest against the base over its last 300 m. The split always happens on a word at rest, and "soft" motion is kept.
  - **The line's timing.** 40 m at 0:03.0, 200 m at 0:05.0 (0.80/s), then exponential at 0.73/s to 300 m (0:05.6), then one ease to rest at the base at 0:07.3.
  - **The camera's path.** Over 0:05.0-0:07.3 the camera keeps east of the line. Its east offset grows from 0.364 to 0.43 of the line's height, and its drop below the line grows from 0.05 to 0.28 of it. It ends at (x +1.909 km, 432 m) at 0:07.3, then drifts slowly to (x +1.95, 450 m) by 0:09.0, where C2 starts as planned.
  - **Pitch.** 0° → +25° over 0:02.5-0:07.3 (peak 9.8°/s). Hold to 0:07.6. Then +25° → 0° over 0:07.6-0:12.9, through C2 (peak 8.8°/s).
  - **Simulated result.** The line stays within ±291 px of centre at every frame from 0:03.0 to 0:07.3. Glyphs are 80 px or more, the bead rows stay inside title-safe, and the peak camera rate is 0.8/s against the tracking cap of 1.4.
  - **K2 at 0:08.4.** Pitch about +24°. The beads are about 170 px above centre at 78 px.
- **Also update.** Line 2's "40 → 200 m", line 3's camera text, K2, A1 and A7.

**R2. Line 5: the other decks stand unchanged while Google's deck shrinks to a 2.4 m film and grows back.**

- **The problem.** With the far decks at 809 px right of centre during 0:13.1-0:17.0, a viewer sees the other clouds already full-sized while Google's was a thin line two years ago. That reads as "the others were already big in 2024 and Google caught up". Nothing published supports that, and §2.1 itself says their size claims nothing.
- **The change.** Keep the far decks out of frame for the shrink and growth:
  - C2's zoom 40 → 24 mm completes by 0:11.0 instead of 0:12.9. It's allowed under R5's rule, because the pull-back runs at about 0.7/s then. So the far decks are in frame from about 0:11.0, on "by Google's own count".
  - The camera yaws 7° south over 0:11.3-0:13.1 (peak 7.3°/s, under the 8°/s cap) and holds that yaw through 0:17.0.
  - It yaws back to 0° over 0:17.0-0:20.5, during the push-in, before line 7's ribbon is read, so every row stays 71 px.
- **The arithmetic.** The far decks' nearest point is at 32.3° + 7° = 39.3°, outside the 36.9° half-width, and still 38.7° after 0:17.0's 59 m of drift. Google's north end is at 35.6°, still in frame at the right edge, so "it ends here" stays visible.
- **One knock-on.** At the right edge the wall top reaches about 21.4°: inside the frame (22.9°) but just outside title-safe (20.8°). Amend A1's check to "inside the frame at every frame; inside title-safe over the middle 80%". There is no must-read text in line 5.

**R3. Planet scale (C8 above about 3 km, C9, C10 above 5 km; lines 23-25; K9): the decks are only near the city, so the pictures have nothing in frame.**

- **The problem.** After F3, decks exist only over this coast (to x −3 km) and the bay towns 4-6 km away. From 40-45 km at a pitch of −25° and 24 mm, the frame's lower edge is at −47.9°, so the nearest ground in frame is about 39 km away. Everything within about 6 km of the city is 82-90° below the horizon, which is out of frame.
- **What follows.**
  - Line 23's note, "every place under the decks… to a curved horizon", contradicts the deck geometry.
  - Line 25's honey cores, "at every lit place under the decks", have no lit place under a deck in frame, so the cognitive revolution shows no honey at all.
  - K9's "the coast and the bay's dark water on the right" can't be in frame either.
  - The gate's scale rule is broken: one coast's cloud would stand for humanity's processing with no others visible.
- **The change.** At region and planet scale, decks of the same kind, unlabelled, stand over every inhabited region in view to the limb, with gaps over sea, hills and empty land. This is humanity's processing, with Google's deck among them.
  - From above, only a deck's footprint shows, never its thickness, so no size is claimed for any of them.
  - Line 25's decks fade, re-form and carry honey cores everywhere in view.
  - Rewrite line 23's scale note, K9 (land from the coast to the limb, its towns and cities under soft decks) and §5 planet (a deck texture over inhabited land, keyed to `honey_strength`).
  - With R4's C9, the coast and bay sit at the bottom of K9's frame, so K9 can keep them.

**R4. C8-C11: the trail down to 2017 can't be flown as written.**

Five problems:

1. **The old town is out of frame.** From C9's end (45 km up, about 4.7 km from the old town after the 4 km north drift), the old town is atan(45/4.7) = 84° below the horizon. At −25° it is 36-61° outside the frame until the camera is below about 5 km. "The thread stays centred" from 1:22.5 can't happen. Without a centred subject the descent falls in the 0.7/s class, and the paper would arrive about 1:34, after line 28.
2. **The camera enters the deck.** The camera reaches the deck-top height (1.36 km) at 1:25.6, the very moment the drain starts, over the old town where the deck still stands. So it enters the surface shell for about 0.6 s: backfaces, with no interior to render (§5.0 rule 1 forbids volumes).
3. **The heading rule breaks.** After the north drift the old town lies 58° south of west, so the final approach breaks the ±20° heading rule and meets the east window 58° off its normal.
4. **The window is a slit.** With pitch −25° → −80° at 5.8°/s, the camera crosses the window plane looking 70-75° down. A 1.3 m opening with a 0.3 m brick reveal leaves (1.3 − 0.3 × tan 70°) × cos 70° = 0.16 m of clear gap, so the frame fills with masonry.
5. **C11 whips.** C11 must turn from −80° over the page to about 0° at the board during 1:33.3-1:35.5. That's 80° in 2.2 s, 36°/s against the 10°/s cap: at 60-85 mm, a whip of over 2,000 px/s, round 28's "whips too fast to read" fault.
   - Also, line 29 puts three must-read sentences (19 words, 5.7 s) on screen at once, in about 3 s, against rule 2.

**The change: re-block C8-C11 so the descent is one straight 45° line due west into the window.**

- **The break.** Move the deck's natural break from above the river mouth to above the river in the mid city, x −0.2 to +0.8 km, on C10's line.
  - From K7's camera (about 250 m above the river mouth, pitch about −10°, 28 mm), its west edge is at 8.8° against a frame top of 9.9°. So layout sets K7's pitch to −11.5° or lower to keep the deck "unbroken" in line 21.
  - Under the break there's only river, so no rain is lost.
- **C8** rises west and up through the new break (1:08.5-1:09.5). That's 0.65 km west in about 2 s, a forward rate of about 0.5/s against ground in view at 660 m or more, inside the 0.7 cap.
- **C9 (1:16.0-1:22.0)** drifts **east 43 km** instead of north 4 km, backing out over the sea while facing west. Peak 13 km/s against a lateral cap of 0.5 × 54 km = 27 km/s. At K9 the coast, the river mouth and the bay sit at the bottom of the frame, and the land runs to the limb.
- **C10 (1:22.0-1:32.0)** is one straight descent due west from (x +44.3 km, 45 km) to the south east window, at 45°.
  - The old town is in frame from the start (466 px below centre at a pitch of −25°) and centred as the pitch eases from −25° to −45° (about 2°/s).
  - It passes through the break at 1:25.1-1:25.7, as the drain starts around it, so it never enters the deck.
  - It crosses the window at −45°, where the clear gap is 0.71 m.
  - It settles 0.30 m from the title at 85 mm, looking 45° down: 15.1 px/mm × 7 mm × sin 45° = 75 px, and the title is 1,662 px wide, inside 1,728 px.
  - Its e-folds are ln(63.6 km / 0.30 m) = 12.26: an ease-in 1:22.0-1:23.2 (0.84), 1.4/s held 1:23.2-1:30.9 (10.72), and an ease-out to 1:31.9 (0.70).
  - The title reaches 70 px at 0.32 m, about 1:31.7, so it is read 1:31.7-1:33.2.
  - Heading: due west throughout.
- **C11.**
  - Pitch −45° → about −5° over 1:33.2-1:38.2: a 9°/s cruise with 0.5 s eases, while lifting and gliding west with the 85 → 35 mm zoom.
  - The board is read from about 1:37.5.
  - The English sentence is that line's one must-read item (6 words, 1.8 s, to 1:39.3). Add to §2.3 that the German and French are recognition text (they only have to look like German and French) or reveal them one at a time by the drift.
  - Then the drift north at about 0.3 m/s (280 px/s at 2 m and 35 mm) reaches "She poured coffee into her ___" for line 30.
- **Also update.** Lines 23-30, K9, K10 (45°, 0.30 m, frame 127 × 71 mm), §2.1 deck, §3 geography, §5.0 rule 7 (unchanged method) and A6.

**R5. Caps on peak rates, and four moves re-timed.**

- **The problem.** §2.4 makes every move eased, but the pitch, yaw and focal limits and A7's zoom minimums are checked on average rates. Every planned zoom sits within 0-12% of its constant-rate minimum (C2 3.7 s against 3.65; C4 5.3 against 5.25; C10 9.5 against 9.05; C11 6.4 against 6.35, and so on). Eased, they peak at 25-28% per second, so the camera scan would fail them all.
- **The change in §2.5.**
  1. Every cap holds at the peak rate.
  2. Camera curves use a C2-continuous quintic ease, which peaks at 1.875 × the average for a full ease. The signature Bézier, which peaks at 2.63 ×, is not used for camera parameters.
  3. Replace the focal rule with: "A focal change happens only inside a camera move that changes the picture the same way (zoom in while pushing or descending toward the subject, zoom out while pulling back or rising). Its peak rate is at most the camera's own rate at that moment, or 15% per second where the camera is slower than that." It keeps the rule's purpose: a zoom that rides inside a same-way move doesn't read as a separate effect.
- **Under these rules, four items must change:**
  - **C3 pull-back.** 1.1 s at a constant 0.7/s becomes 2.06 s with a full ease. Start it at 0:23.3, not 0:23.5.
  - **C4 leg 2 pitch.** 20° in 2.3 s peaks at 16.3°/s. Set leg 1's pitch-up to +14° (0:36.0-0:39.9) and run +14° → 0° over 0:39.9-0:42.6 (peak 9.7°/s). The first rain's source, the base over roofs 400-1,000 m ahead at 8.5-20.6° up, stays inside the frame top (+31° at 33 mm).
  - **C7 zoom.** It runs over a glide whose rate is only about 0.13/s against ground in view at 660 m. Make it 28 → 38 mm (peak 14.98% per second), with K8 at 38 mm and stacks of about 117 px.
  - **C1 and C10-C11 pitch** are as in R1 and R4.
- **Every other zoom passes the new rule.**

**R6. Rain beads: one size law and a spacing rule.**

- **The problems.**
  - A4 says rain beads are 3 m across everywhere. But line 3's beads at the base are 14 m (90 px at 335 m), and K6's skylight beads must pass a skylight and land on a monitor. At 13.5 m and 50 mm a 3 m bead is 592 px.
  - At a cruise of 549 m/s a bead moves 18.3 m per frame. If beads in a shaft are closer than about twice that, the eye pairs them wrongly from frame to frame, and the shaft can read as standing still or rising, which breaks the token rule "never seen rising".
  - The soft landing compresses spacing 55× (549 → 10 m/s), so dense cruise spacing turns into a solid bar at the roof, against "never a solid bar".
- **The change in §2.1 and A4.**
  - **Size.** Bead diameter = 1.15 × (height ÷ 48.9), mirroring the word law: 14 m at the base, about 1 m at 45 m, about 0.4 m at an 18 m skylight. So the beads of line 3, the far rain and the skylight beads are one character.
  - **Spacing.** At most 6 beads per second per shaft. That puts beads 91 m or more apart at cruise (at least 2 × 18.3 m) and 1.7 m or more apart at the 10 m/s landing (2.8 diameters at roof height). Rain density comes from the number of shafts, several per roof where needed, not from beads per shaft.
  - **Re-derive** A4's smear figures, and the fall distance (base to roof is about 575 m, not 600).
- **The look itself** (softness, drop shape, glow) can wait for the style frames.

**R7. The "hamburger" split must hold in the sentence as typed.**

- **The problem.** OpenAI's published example splits the word "hamburger" alone. In "best hamburger near me?" the word carries a leading space, and byte-pair tokenizers often split " hamburger" differently from "hamburger". Then the 7-token count and the ham·bur·ger beads would show a split that the tokenizer does not make in that sentence. I couldn't run the tokenizer here: the encoding download is blocked.
- **The change.** The build script tokenizes the hero line exactly as typed. If " hamburger" doesn't come out as ham·bur·ger, the line becomes "hamburger" / "near me?", so the word opens the string, as in the published example. That is 6 tokens: ham, bur, ger, near, me, ?. Update pre, line 3, K1, K2 and §5 screens to match.

---

## 3. The director's three open items

1. **Line 36: the swell isn't visible from under the base. Acceptable for boards and the animatic.** The line's idea is jobs everywhere, and the rain into every building shows that. The volume rule is kept (the thickness changes only with the narration's time), and line 5 has already taught that thickness is volume. Nothing on screen contradicts a fact.
2. **Line 17: the English lands 1.0 s after the line. Acceptable for boards and the animatic.** It's forced by exit (0.6 s) + fall (1.2 s) + forming (0.3 s) after the Spanish is read. Only one must-read item is up at a time, and line 18's "it all adds up" is the same job multiplying, so the overlap reads as a consequence. Re-measure on the aligned v8 take.
3. **The rain bead look. The look can wait for style frames; the size and spacing can't (R6).** They are arithmetic, not taste.

---

## 4. Optional notes (not blocking)

1. **C5 keys.** A natural spline through the listed frame-centre positions runs at 322-369 px/s at the end of room 1's read (0:46.6), because the next span averages 1.73 m/s. Key the velocity at 1.45 m/s or less at 0:46.6 and 0:47.7. The worst edges in rooms 1 and 4 (856 and 857 px against 864) leave 7-8 px, so lock those positions.
2. **The sun in C8-C9** will be the brightest thing in frame. Render it as a soft glow, capped below the characters (§2.2's figure-ground test).
3. **K8.** The stacks sit against the afterglow only if the hills at x −3 to −8 km crest below about 175 m. The sightline from 185 m over the 180 m stack tops falls to about 178 m at x −3.
4. **Growing words.** Above about 300 m most words are wider than a street ("best hamburger" is 72 m wide at the base). In layout, check that no word in frame overhangs a roof where rain is falling. In C15, "river" grows to about 13 m wide, about 1 m from the opening block's roof edge.
5. **Line 33.** The convergence on the seed cloud contradicts "rises vertically, never over a roof". Write the exception into §2.1.
6. **Line 14 and K6.** The beads land on the monitor, but rule 6 says the answer forms from its beads in the opening. Pick one: the beads come through the skylight and gather in the opening.
7. **The postcard face.** Lora has no handwriting alternate. Choose the face and re-measure "Llego el martes." (491 px of 514). If it's wider, set it in two lines.
8. **facts.md** needs rows for the new on-screen texts: "Llego el martes." / "I arrive on Tuesday.", the encyclopedia, recipe and review lines, and "384,400 km / to the Moon."
9. **C14's minimum time.** With the opening block's face 17 m away as the nearest surface, ∫ dz / (0.7 × √(17² + (z − 24)²)) gives about 5.8 s before eases, not 5.3 s, against 6.4 s planned. Re-run it. If it's over, start C14 0.3 s earlier from C13's 1.2 s margin.
10. **Line 7.** "Paris is the capital of France." is wholly inside title-safe for only about 1.1 s at 32 px/s. That's fine, because a row of public sentences is recognised rather than read word for word, but don't list it as must-read.
11. **The x origin.** "x in km from the river mouth's west quay" conflicts with the quay at x +1.8. Reword the origin.
12. **The map of the city.** With R3, the city reads as one place among many, so the rev2 map (this coast's language going to Google's deck) stays symbolic rather than literal. Keep the line 4 "why" text to "one company's connected system".

## 5. What passes

- The arc, the one-shot structure, the fixed west heading, the colour grammar, and the diegetic-only text rule.
- The ruler arithmetic (10.67 rows of 75 m on an 800 m wall).
- The narration-pause list.
- The render rules and budget.
- All window-scale text sizes and widths.
- The reading budget's sequencing.
- K1, K3, K4, K5, K6, K7 (with R5's pitch), K11 and K12 as described.
