# Review: shot plan, stage 2 (fresh reviewer)

Dec 26, 2026. Reviewed: `02-boards/shot-plan.md` against `01-script/script-v8.md`, `plan/facts.md`, the client's gate (`/mnt/project-files/quadrillion/review-gate-checks.md`), his verbatim notes (`prior/r2-hadi-verbatim.md`) and `studio/PLAN.md`. I did not write the plan. I checked the numbers by computing them; the arithmetic is given with each finding. Camera maths: 36 mm sensor width, 16:9, so the vertical half-angle is atan(10.125 / focal).

## Verdict: FIX

The idea, the arc and the visual grammar are strong, and most of the client's rules are honoured. But the plan would send 18 objective faults to the board artist. Some frames can't be framed the way they're described. Some text physically can't be on the screens it's put on. Two pictures contradict the facts or other pictures in the film, and two pictures can be read as false claims. The lighting physics is wrong, the plan breaks its own camera rules, and the deck as specified can't be rendered on this machine. Every fix is an edit to the plan; none needs a script change. Once the required fixes are made, the plan can go to the board artist without another full review: a check of the changed rows and key frames is enough.

### What already passes (keep)
- The arc is clear. It runs from one question, to scale, to jobs, to the thesis, to the origin, to the invitation, and the opening and closing frames match on purpose.
- The film is one continuous shot with no cuts. The heading is fixed west, so there are no whip-pans. Speed never reaches zero, and three motion layers are specified for every shot.
- The token source is a literal cloud, set parallel to the power plant and the electron stream (line 22). Each colour has one meaning across the whole film.
- There are no captions, labels, counters or notes. Only text that exists in the world appears.
- The numbers are right. 3.2e15 / 9.7e12 = 330, so the 2024 film is 800 / 330 = 2.4 m. 3.2e15 / 3.0e14 = 10.67, so each row is 800 / 10.67 = 75 m, and 10 rows plus 0.67 = 10.67 ("more than ten" is visible). "About a tenth" is 9.4%.
- The ruler of identical rows is a fair, like-for-like comparison.
- Facts used on screen check out: the hamburger split (OpenAI's own example), the Moon distance, the Spanish, German and French sentences, and two stacks of N = 6 layers.
- The end question stays open (line 40): no numbers, no split, the word never reaches the cloud.
- The narration-pause list matches the gate. The hush is kept short.

---

## Required fixes

**F1. C2 and lines 4-5: the wall can't be in frame for "grew 300 times", and the plan's timing breaks its own speed cap.**
- **The problem.**
  - The plan exits the cliff face at 0:11.0 and shrinks the wall at 0:12.9-0:14.1. It then grows the wall to 800 m by 0:16.9, saying "the whole wall stays in frame".
  - At the 0.5/s cap, getting from about 30 m off the face to 1,000 m takes ln(33) / 0.5 = 7.0 s. That's after 0:17. At 0:14 the camera is about 500 m out at about 27 mm, where the frame is 375 m tall. That's under half the 800 m wall.
  - From 1,000 m altitude, the 2.4 m film at 600 m is 39° below the lens axis, outside the 22.9° half-frame. So the "film to wall" growth, which is the line's one picture, is never fully seen.
- **The change.**
  - Remove the pass through the inside of the deck. That also removes the most expensive render in the film; see F18.
  - End C1 at 450 m, 150 m under the base, as K2 already draws it. The beads cover the last 150 m into the base on their own (line 3).
  - C2 becomes one rising pull-back east from 0:09.0, out from under the base and past the cliff. It should be at least 1,060 m from the face, at about 1,000 m altitude and 24 mm, by 0:12.8. That's ln(1,060 / 150) / 0.5 = 3.9 s at the cap, so it fits.
  - Keep the shrink after "count" (0:12.9 onward, as planned) and the growth through "in two years".
  - "The cloud is made of tokens" is still shown by line 3's beads entering the base.
- **Check.** In layout, the base line and the wall top must both sit inside title-safe at every frame from 0:12.9 to 0:17.0.

**F2. C3 and lines 7-10: the push-in to 700 m crops the wall exactly when the comparison needs it whole.**
- **The problem.**
  - At 700 m and 24 mm the frame is 591 m tall, so 800 m doesn't fit. Yet the plan says "the cliff's full height stays in frame". Line 8 ("a tenth") and line 10 (row 10.67 completing at the top) both need the whole wall.
  - At line 7 the camera is at 1,000 m altitude, while the ribbon sits at 600-675 m. It is 31° below the axis at 600 m distance, so the ribbon starts out of frame.
- **The change.** Reverse the C3 move.
  - Line 7: the camera is about 650 m up, about 600 m from the face. The ribbon is centred and its rows about 130 px tall, so the sentences read.
  - From 0:23.5: a rising pull-back to about 1,000 m altitude and at least 1,060 m from the face, at 24 mm, by 0:25.4. That's ln(1.77) / 0.5 = 1.1 s minimum at the cap, so 1.9 s is enough.
  - The camera stays there, drifting north, through 0:36.5.
- **Text size.** With the whole wall in 90% of the frame height, a row is at most 1080 × 0.9 / 10.67 = 91 px.
  - Set the ink at 70 px line height in every row (77% of the row).
  - Rewrite K4: all rows are the same size, about 70 px, not "95 px lowest, smaller near the top". The face is a plane at an equal distance.

**F3. Lines 2 and 4, K3: the picture says all language everywhere is Google's.**
- **The problem.**
  - Every window to the horizon feeds the one deck, and the deck "covers all inhabited land". So the picture claims Google is all of it, while the narration says "Google alone", meaning there is more.
  - The plan's answer is "grey unlit cloud masses beyond the horizon". That is invisible by definition, and grey reads as ordinary weather.
- **The change.**
  - Google's deck covers this coast and its towns, from the sea to the hills (see F7 for the west edge).
  - North along the coast, past a clear gap, two or three more decks of the same kind continue: same form, same honey inner glow, dimmed by distance. They are in frame in line 4 and K3, at the right edge.
  - Nothing labels or sizes them, because Google's share isn't published.
  - Replace "covers all inhabited land" everywhere with "covers this coast to the hills".
  - Optional: a few rising lines from the far towns enter those decks in line 2.

**F4. Line 7, K4, line 11: half the "public text" sentences are private messages.**
- **The problem.** "Dear Maria, thank you!", "Happy birthday, Grandpa" and "The meeting moved to 3 pm" read as letters, cards and work messages. Epoch AI's 300T is usable public text (web pages, books and the like). Stacked ten high under "Google processes more than ten times…", they can be read as "Google re-reads our private messages ten times a month". That is false and alarming.
- **The change.** Keep "Chapter One. It rained.", "How do I fix a leaking tap?" and "Once there was a lighthouse". Replace the other three with plainly public kinds of text, for example:
  - an encyclopedia line: "Paris is the capital of France."
  - a recipe step: "Preheat the oven to 180 °C."
  - a review: "Great hotel, friendly staff."

  Update the column examples in K4 and line 11.

**F5. Act 4 (lines 35-37, K12): the deck's growth contradicts the 2024 fact shown in line 5.**
- **The problem.**
  - The deck's thickness is the volume (section 2.1), and line 5 established that 2024 was a 2.4 m film.
  - Line 36 has "the deck thickens over the mid city… full rain on every roof" partway along the river from 2017 to today. That's about 2021-2022, which would encode a volume hundreds of times too large.
- **The change.**
  - From 2017 to the 2024 point, the seed spreads as a thin film. Its footprint grows to show adoption (volume = footprint × thickness), it is at most 2.4 m thick, and the rain is sparse.
  - During line 36 (2:05.8-2:09.2), the 330× swell to the 800 m wall plays as the same motion as line 5, and the rain fills every roof: "agentic systems doing jobs".
  - Line 37 then runs under the full deck.
  - Rewrite K12 to show mid-swell. Rain density follows the volume through the whole act.

**F6. Line 25, K9: "honey on 5% → 40% of lit places" is an invented number, and it contradicts lines 19-21.**
- **The problem.** Act 2 showed rain on every roof to the horizon. Line 25 then shows tokens at only a fraction of places, with a figure that no source supports.
- **The change.**
  - Honey appears at every lit place under the deck, starting as a faint warm core inside each blue-white light.
  - It grows in size and brightness through "multiplies humanity's cognitive power", and is still smaller than the blue at the line's end ("the start").
  - Remove the percentages from line 25 and K9.

**F7. Lighting physics: the sun, the deck and the terminator don't agree.**
- **The problems.**
  - The deck runs west "to the horizon", yet K2, K7 and K8 show the station "against the setting sun". At 3° elevation, sunlight from 180-450 m altitude meets a 600 m base within 3-8 km. So under a deck that runs to the horizon, no sun or peach band could be seen.
  - With the sun 3° above the horizon, the terminator lies east, behind the camera, and the land to the west is in daylight with no city lights. Line 23 and K9 put "the terminator at the western limb" with lights below.
- **The change.**
  - The sun stays 3-5° below the horizon for the whole film (civil dusk). That's why 45% of windows are lit.
  - The deck's west edge ends over the hills at about x = -3 km. That leaves a band of afterglow under it at the western horizon.
  - Change "against the setting/low sun" in K2, K7 and K8 to "against the afterglow".
  - At 40 km the horizon dips 6.4°, so the sun appears again just above the western limb in C8-C9. That's correct and worth keeping. The terminator then lies west on the land, and the lights below are on.
  - Without the sun disk, the rims become soft sky rims, which fits SOFT.md.

**F8. Pre, lines 14-17 and 39, K1, K6: the readable screen and card text can't physically fit on the devices at these camera distances.**
- **The problem.** The plan's sizes set against the size of the device they're on:

  | Text | Plan's size | Camera | Width it needs | Size of the device |
  |---|---|---|---|---|
  | "About 384,400 km." | 76 px | 7 m out, 35 mm | about 2.1 m | a monitor, about 0.6 m wide |
  | "Running ten minutes late." | - | about 7 m out | about 3.2 m | a phone, about 40 px wide on screen |
  | "Llego el martes a las seis." | - | about 7 m out | about 3.4 m | a postcard |
  | "best hamburger near me?" | - | 8 m out | about 3.8 m | a laptop |
  | "Meet me by the river at six." | - | 8 m out | about 4.6 m | a laptop |

  At those distances, everything on a screen is texture.
- **The change.** Pick one rule for every must-read text in a window shot and apply it:
  - **Preferred:** the text takes the film's own Word grammar. Typed or spoken input lifts off the device and floats in the window opening at window scale (at least 70 px, within title-safe), as the opening already does. An answer forms from its beads in the window opening at the same scale, then shrinks onto the device.
  - **Or** the camera comes within 1.5 m of the device for that read.

  For line 39: "Meet me by the river at six." lifts off the laptop into the window at 90 px. Then "river" separates and rises (line 40), and the rest settles back. Rewrite K1 and K6 to match.

**F9. C5 (lines 14-17): every dormer room's reading load is over the plan's own reading-time rule (0.3 s per word, minimum 1.2 s per item).**
- **The problem.** "Window" is the time from a room's line start to the next room's line start.

  | Room | Window | Must-read text | Reading time | Result |
  |---|---|---|---|---|
  | 1 | 2.4 s | question (6 words) + answer (3 words) | 3.0 s | over |
  | 2 | 1.8 s | spoken line (4 words) + phone text (4 words) | 2.4 s | over |
  | 3 | 2.4 s | summary (9 words) | 2.7 s | over |
  | 4 | 3.2 s | postcard (6 words) + English (6 words) | 3.6 s | over |

  The camera also drifts too fast to read. At 1.6 m/s the drift over a screen 7 m away at 35 mm is 427 px/s, against the 300 px/s limit.
- **The change.**
  - Room 1: the question is typed and read from 0:42.8, as the camera arrives at the end of C4. Use "how far is the Moon?" and the answer "384,400 km".
  - Room 2: the speech rises as sound-rings with no readable words. Only "Running late." reads.
  - Room 3: a two-line summary, "12-month lease" and "60 days' notice".
  - Room 4: "Llego el martes." becomes "I arrive on Tuesday."
  - Keep the camera's screen-space drift under 300 px/s while text is up, for example 15 m out at 50 mm with the rooms framed two at a time. Combine this with F8.
- **Check.** A per-room reading budget table in the plan.

**F10. Line 38 and C14: the plan's windows "at 30-60 m" are above the roof of a 7-storey block (about 24 m).**
- **The problem.** At the planned 0.55/s descent, rooms 8 m away would pass at about 3 rad/s, too fast to see.
- **The change.**
  - Put the young man and the family in the flats either side of the hero window on the same floor (6th, 22 m).
  - C14 descends to 22 m about 20 m out from the face, so the three lit windows are seen side by side during line 38. People are then about 200 px tall at 35 mm.
  - It then pushes west from 20 to 8 m for line 39. That's ln(2.5) / 0.5 = 1.8 s, which equals the line.

**F11. The 2017 building: its windows face three different ways, and the entry breaks the heading rule.**
- **The problem.** Section 3 says "two lit windows on the second floor, facing east". C10 and C11 enter by "the south window". C12 exits by "the north window". With the camera facing west, going through a south or north wall is a sideways truck through a wall.
- **The change.** The camera enters through one east window, pushing west, and leaves through the other east window, pulling straight back east. The whiteboard stays on the west wall. Fix the window positions in line 27, C10-C12 and K10.

**F12. K10 and line 28: the paper title can't be 90 px from 0.35 m at 35 mm.**
- **The problem.** At that distance the frame is about 5.3 px per mm. A real title line is about 7 mm, which gives about 37 px.
- **The change.** Bring the camera to about 0.15 m above the page at 35 mm. That gives 90 px, and the 110 mm title line is about 1,400 px wide, which fits title-safe. A focal change to about 85 mm isn't allowed: 35 → 85 mm would take 6.3 s at 15% per second. Use a shallow depth of field on the page texture.

**F13. The camera plan breaks its own rules in six places.**
- **Speed cap.** C1 (0.6/s), C8 (0.65/s) and C14 (0.55/s) exceed the 0.5/s cap, and only C10 is listed as an exception.
- **C10 can't arrive.** 45 km to 3 m is ln(15,000) = 9.6 e-folds. With the planned 1.2 s and 1.5 s eases, that needs about 1.38/s held from 1:23.7 to 1:29.3. The plan's "1.3/s at 1:25-1:28" delivers about 6 e-folds, so the camera stops roughly 100 m short.
- **Focal changes.** C7's 28 → 50 mm over 2.6 s and C8's 50 → 24 mm over 3.5 s exceed the 15%-per-second limit. They need at least 4.2 s and 5.3 s.
- **The change.** Write three caps:
  - lateral moves: at most 0.5/s;
  - height moves with a camera facing the horizon: at most 0.7/s;
  - moves that track a centred subject (C1 and C15, the word; C10, the thread): at most 1.4/s, with 180° motion blur.

  Then:
  - C10's peak is 1.4/s held from 1:23.7 to 1:29.3.
  - C7 zooms over all of 1:02.4-1:06.5 and ends at 48 mm. Stacks are about 150 px at 3.05 km, as planned.
  - C8 zooms out over 1:06.5-1:12.0.
- **Check.** The camera scan tests these caps.

**F14. The rain's fall model contradicts its own timing.**
- **The problem.** At a "steady 8 m/s", rain takes 75 s from the 600 m base to a roof. Line 12 shows beads leaving the base at 0:40.0, and line 13 lands them at 0:41.7, which is about 340 m/s.
- **The change.** Replace "steady 8 m/s" with a fixed 2.0 s from base to roof: fast while high and far, then eased to about 10 m/s over the last 20 m (a soft landing). Near beads are only seen in the slow landing phase, so there are no streaks.
  - First release at 0:39.9, first landing at 0:41.9.
  - Skylight answer beads are released no earlier than the moment the question leaves the frame.

**F15. Token rule against line 3 and K2.**
- **The problem.** Section 2.1 says a token "is never seen rising". Line 3 and K2 have the seven beads "drift up into the base".
- **The change.** Amend the rule: the only place a token is seen moving up is the word-to-token split at the base surface. There, the beads hang half-embedded for their 1.2 s of reading time and then sink into the base. They never rise through open air.

**F16. K8 describes things a camera at 190 m and 50 mm can't see.**
- **The problem.**
  - The station doesn't "fill the centre". At about 3.1 km, the stacks are about 150 px and the hall about 130 px wide.
  - The nearest ground in frame is about 640 m away, so "foreground posts, service drops, a lit corner workshop window" are below a pixel or not in frame.
- **The change.** Rewrite K8 to what that camera sees:
  - the station small, centre-top, against the afterglow;
  - three pylon lines converging on it;
  - feeders as glowing lines along the main streets;
  - buildings and street lights brightening as the evidence.

  Wires are drawn as glow lines at least 3 px wide, a stylisation. Remove service drops from every board, and keep them in the asset only if a close shot ever sees them.

**F17. K1 has the river on the wrong side.**
- **The problem.** The block is on the north bank and the camera faces west, so the river mouth is on frame left, not right. K1 also calls the block "cream plaster" while section 2.1 puts the new town in pale stone.
- **The change.** Put the river on frame left and pick one material, then match K2 and K13.

**F18. Render feasibility: the plan as specified can't render in 2-3 days on 4 cores.**
- **The budget.** 2:28 is 4,440 frames. 48-72 h allows 39-58 s per frame for everything, re-renders included. A first pass should average about 25 s or less.
- **Rough estimates.** Cycles on the CPU, 1080p, scaled from the measured 9.1 s for a trivial scene:

  | Frame class | Segments | Frames | As specified (path-traced, volume deck) | Simplest honest alternative | Alternative estimate |
  |---|---|---|---|---|---|
  | Cloud wall over the sea, deck inside | C2-C4 top | about 900 | Procedural volume, multiple scattering: about 200-600 s/frame, so 50-150 h | The deck becomes a displaced surface shell: a heightfield with a soft-noise billow top. The honey glow is an emission gradient from the base, with a soft edge from layer-weight and noise, and the churn is scrolling texture coordinates. Thickness is a Z scale. Optional painted cloud cards for the top edge. | 10-20 s |
  | City aerials with rain and words | C1, C4-C7, C12-C15 | about 1,900 | Thousands of emissive windows with full GI and millions of instanced beads: about 60-150 s, so 30-80 h | Bake stage lighting once per asset into textures, then render the stage emission-only with max bounces 0-1. Characters are emissive. Far rain shafts and far words are cards with scrolling bead or glyph textures; only beads within about 300 m are instances. Static stage with persistent data, so there's no per-frame rebuild. | 15-25 s |
  | Interiors | Hero room, 4 dormers, 2 flats, 2017 office: C5, C11, parts of C1/C14 | about 1,050 | Indoor GI at 16 spp is noisy and boils after denoising: about 60-120 s | Baked lightmaps plus emissive screens and lamps. | 10-20 s |
  | Planet | C8 top, C9, C10 top | about 550 | A real-radius sphere with a volumetric atmosphere: slow, with a precision risk | A textured sphere cap from a painted region map that contains the city's coast and river. The atmosphere is a shell gradient, not a volume. Lights are instanced emission points. The deck from above is a texture on a shell. The city stays at the world origin, with the sphere's centre at (0, 0, -6,371 km), so the near geometry stays precise. Above the deck top, the city is hidden under the deck, which is where city geometry switches to the map. C10's clear-air descent needs an altitude-based blend from map to geometry at about 2-5 km, where buildings are a few pixels. Board and previz this transition first: it's the film's highest technical risk. | 8-15 s |

  - **As specified:** roughly 110-280 h, which is not feasible.
  - **With the alternatives:** about 20-25 h for a full pass, which leaves room for one full re-render in 72 h.
- **The change.** Write into section 5:
  - no volumetrics anywhere;
  - the deck as a surface shell;
  - baked stage lighting with emission-only stage shading;
  - Cycles at 16 spp with OIDN and capped bounces;
  - far flows as cards, near flows as instances;
  - the planet as a textured sphere;
  - a render budget of 25 s per frame average, which the stage-5 test shot must meet before shots are built.

  Style frames (stage 3) must be made with this same method, or they will promise a look the render can't deliver.

---

## Optional notes (not blocking)

1. **Line 11, reuse.** Turning the 10.67-row ruler into a conveyor that folds into the deck can read as "the month is the public corpus fed in again". In reality, reuse is mostly the same prompts and conversations sent again (facts.md, context caching). Consider keeping the ruler still and showing the repetition by the same sentences passing above the lens as the camera descends (already planned). Don't fold the rows into the deck.
2. **The 2017 deck.** Section 2.1 says "2017 none". Word-piece tokens already ran in Google's neural translation in 2016. Write "2017: below visible scale (at most 1/330 of today, far less)" rather than "none". The picture stays the same.
3. **Line 34, the T.** The plan's own fallback, a chat window on a later screen, is diegetic and allowed. Weigh it at the animatic.
4. **Line 35.** "One ability grew into another" is shown only as more rain, a change in quantity. If it's cheap, the rooms lit early in C13 could show single words appearing and later ones the Act 2 jobs. At 450 m this may not read, so judge it at the animatic.
5. **Answer colour.** "cup" is honey on the board, but the answers on screens are cream. Choose one rule: words written by the model form in honey and cool to cream as they're delivered.
6. **Bead counts.** The number of answer beads should equal the answer's token count (K6 says five without a reason). That keeps to the "no randomness" rule.
7. **Stars.** Remove the stars at 40 km when the sun is on the limb (F7). A camera exposed for the sunlit limb doesn't show stars.
8. **Line 10's fill front.** Launch the copies staggered so the height of the fill front rises as one C2-continuous curve. Ten separate arrivals read as ten steps, the "300× stepped in 4 stops" fault.
9. **Line 6.** Rising words have meant "sent to be processed". Here they rise and gather instead. Make the gathering clearly turn them into paper as they leave the windows, so the motion doesn't read as processing.
10. **Line 33.** "Every building to the horizon" flowing into the 2017 model overstates what that model learned from: WMT 2014, millions of sentence pairs. Consider the old town only. The horizon-wide flow belongs to Act 4.
11. **People.** Keep the figures cheap and alive: rigid-part puppets (head, torso, arms) with procedural loops for typing, nodding, lifting a phone and passing a dish, and no skinned rigs. A family of two is enough.
12. **Frame count.** PLAN.md says 4,326 frames, the brief says 4,400, and 2:28 is 4,440. Set it once from the v8 take.
13. **Previz.** Render at 960×540 in Workbench, about 1-3 s per frame, so camera iterations take hours, not a day. Keep the 1080p master. A 720p render is the fallback only if the stage-5 test misses the budget.
