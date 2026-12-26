# Review: shot plan, revision 3 (third fresh reviewer)

Dec 26, 2026. I reviewed only what revision 3 changed: R1-R7, the twelve optional notes, and the finishing director's corrections. I checked them against `review-shot-plan-r2.md`, `01-script/script-v8.md`, `plan/facts.md` and the client's gate (`/mnt/project-files/quadrillion/review-gate-checks.md`). I didn't write the plan or the earlier reviews.

I ran every check script in `studio/scripts/plan_checks/`: `beads.py`, `c1_c2.py`, `c3_c6.py`, `c7_c9.py`, `c10.py final`, `c11_c15.py` and `text.py`. Every number the plan quotes from them reproduces. I also wrote four checks of my own:
- the line 4 composition, frame by frame, with the deck end and the far decks projected through C2's real path and yaw;
- the title's edge speed during C10's ease-out;
- K5's frame;
- the image speed of every turn (degrees per second × focal length).

## Verdict: FIX

The arithmetic revision 3 rests on holds:
- C1 and the split at rest;
- the far decks out of frame during line 5;
- the C7-C9 ray cast;
- the C10 descent keyed to the nearest surface;
- the 135 mm end;
- the bead law and spacing;
- every peak in A7.

Seven objective faults would still be drawn into boards wrongly. They sit in what this revision changed: line 4, lines 26-27, the thread, the 2017 windows, the capsule glyphs, K5 and the 2017 office layout. Six of them are text edits. The seventh (C11) adds two layout facts. None changes a time, a camera curve or the script. After the edits, a check of the changed rows is enough; no fourth review is needed.

---

## 1. Revision 3's changes, re-checked

| Item | Status | My check |
|---|---|---|
| R1 | Fixed | `c1_c2.py`: the line stays within 334 px of centre (outer edge 379 px at 0:07.03, title-safe 486). Glyphs are 71 px or more; the split is at rest (0:07.3). Peak rate 1.264/s at 0:02.53 against the facade. The tracking zoom grows the glyph 1.83%, under the 2% clause. One note: glyph px are foreshortened (the glyph is a vertical plane seen from below), while capsule px in K2 and line 3 are true sizes. K2's 98 px capsules, 76 px glyphs and 990 px row are right. `text.py`'s 877 px capsule row uses the foreshortened scale and shouldn't be copied into boards (optional note 7). |
| R2 | **Line 5 fixed; line 4 broken (required fix 1)** | During 0:12.87-0:17.0 the far decks are at 37.5° or more against the 36.87° half-width, and Google's end is in frame. But the "line 4 composition, 0:11.73-0:12.87" only checks that both points are inside the frame. Traced frame by frame, the far decks' nearest corner never comes inside 880 px of centre. It's past title-safe (864 px), so the far decks are a sliver 40-80 px wide at the frame edge. Until 0:11.85 their corner is left of Google's end, so there's no gap at all. |
| R3 | Fixed | Decks over every inhabited region; line 23's note, line 25, K9, §5.0 rule 7 and §5 planet are all rewritten. K9 matches `c7_c9.py` (coast 510-511 px below centre, limb 420 px above). |
| R4 | **Camera fixed; three descriptions wrong (required fixes 2, 3, 4)** | `c10.py final`: 1.400/s peak against the nearest surface in view. It crosses the cliff line at 1:25.14, 2,546 m up, over a deck top at 605 m. It passes 1,400-600 m at x +0.69 to −0.11 km, inside the break. It crosses the window at 1:31.38 and 1:31.66 with 0.71 m clear. The title is 74.2 px and 1,650 px wide, and 70 px from 1:32.16. C8 through the break peaks at 0.687/s; C9's drift reverses with speed at least 2.9 m/s. |
| R5 | Fixed | Every A7 peak reproduces: pitch 9.77, 8.84, 6.73, 9.72, 4.69, 4.43, 4.85, 3.55 and 9.76 °/s; yaw 7.86 and 3.48 °/s; every zoom under its camera's rate or at 15% per second. C4's governed path needs until 0:40.53 against 0:43.2 planned. |
| R6 | **Law fixed; K5 wrong (required fix 6)** | `beads.py`: 14.11 m at 600 m; cruise 528.5 m/s (17.6 m per frame); 88 m spacing (5.0 × the per-frame move); 1.67 m at landing (2.83 diameters). Smear is 1.16× the diameter at the base and capped below 117 m. K6's 84 px is right. |
| R7 | Fixed | "hamburger" / "near me?" opens with the word as in OpenAI's example; 6 tokens. The build-time tokenizer check stays, as it must. |
| Optional notes 1-12 | Taken | C5 is a quintic Hermite: 286 px/s or less while reading, worst edges 843 and 813 px, peak 1.97 m/s between reads, slowest 0.56 m/s, never near zero. Hills: they must crest under 181 m; 170 m is planned. The postcard is 402 px. C14 needs 5.76 s; 6.7 s is planned. The facts.md rows are listed as open (see optional note 10). |
| Director: C1 glyph sizes, 42 mm | Correct | As above. |
| Director: line 4 timing | **Fault** | Required fix 1. |
| Director: wall top 5 px past title-safe | Acceptable | 491 px against 486, right of 572 px. It's not text and stays inside the frame. Title-safe binds text only (§2.3). |
| Director: C5 quintic | Correct | As above. |
| Director: capsules hanging under the base | Geometry correct; glyph colour unspecified | Required fix 5. |
| Director: C10 re-timed, 135 mm | Correct | The title passes both rules from 1:32.2: at 70 px, and with its ends moving under 300 px/s (291 px/s at 1:32.20, 139 px/s at 1:32.30). It is read 1:32.2-1:33.7 (1.5 s, the 5 words' time). |
| Director: time running back at 1:24.4 | Camera arithmetic correct | Optional note 3 covers the reading. |
| Director: the C11 move | Arithmetic correct; the room isn't specified enough to draw | Rise 0.493/s; zoom at 0.93 of it; pitch 9.76 °/s; glide 0.24/s against the board and 0.41/s against the floor. Required fix 7; optional note 1. |
| Director: K11 framing | Correct | 5.5 m at 65 mm: 3.05 × 1.71 m and 80 px letters. Required fix 7 gives the board heights it depends on. |

---

## 2. Required fixes

**1. Line 4 (and §3 C2, A3): the far decks are never composed. The row and §3 promise a picture the camera can't show.**

Measured on C2's path:

| Time | Yaw | Google's end | Far decks' nearest corner | Gap |
|---|---|---|---|---|
| 0:11.75 | 0° | 925 px | 921 px | none (corner behind the end) |
| 0:12.00 | 0° | 797 px | 896 px | 99 px |
| 0:12.30 | 0.5° | 686 px | 880 px | 194 px |
| 0:12.75 | 3.5° | 630 px | 929 px | 299 px |
| 0:12.90 | 4.6° | 644 px | 961 px (gone) | - |

The far decks' footprint lies right of that corner, so what shows is at most an 80 px sliver beyond title-safe, for about 1 s. Nothing simpler fixes this. The far decks must be out of frame by 0:13.1 (line 5's shrink), only 0.3 s after line 4 ends. Bringing them inside about 800 px in line 4 would need the yaw to turn about 11°/s, against the 8°/s cap. I simulated a yaw that turns north first: it still leaves them in frame until 0:13.9, into the shrink, and peaks at 8.6°/s.

The far decks are composed properly once the camera is back at 1,100 m with yaw 0. That is 0:25.4-0:36.0 (K4): Google's end at 13.5-15°, about 307-345 px right of centre, and the far decks at 750-776 px, inside title-safe. That span covers line 10's "Google alone".

**Change:**
- **Line 4, On screen.** Replace from "From 0:11.7 the deck's end is in frame…" to "…while Google's end stays in it." with: "From 0:11.7 the deck's end enters at the right. It is inside title-safe from about 0:11.9, at 630-850 px right of centre, through the end of the line, with open sky beyond it: this coast's whole flow is one deck, and it ends. The far decks are not composed in this line. Their nearest corner never comes inside 880 px, so at most a dim sliver shows at the frame edge, and from 0:12.0 the turn south takes it out by 0:12.9."
- **Line 4, Why.** "'Google alone': this coast's whole flow is one company's connected system, and it has an end."
- **Line 10, On screen.** Add: "At the right, past the deck's end and a gap of open sky, the other decks stand dim over the bay towns (about 750 px right of centre): Google alone is not all of it."
- **Line 10, Why.** Add the same clause.
- **§3 C2.** Delete "The deck's end, the gap and the far decks share the frame 0:11.73-0:12.87; after that the far decks are out of frame." Write instead: "Google's end enters at 0:11.73; the far decks show only as an edge sliver (880 px or more) until 0:12.9."
- **A3 and the Revision 3 table, R2 row.** Replace "line 4's composition holds for 1.1 s" with the table above. Note that the composition test must require the far decks inside title-safe and a gap.
- **§1 (Act 1).** Keep "beyond it, up the coast, stand others like it". It now lands on line 10.

**2. Lines 26-27 contradict the re-timed C10.**

Line 27 (1:28.1-1:30.6) says "Down through clear dusk air… over the city, along the river to the old town". But `c10.py final` puts the camera 74 m from the title at 1:28.0 (60 m up, 135 mm) and 3-4 m from it at 1:30.5. Through line 27 the frame is only the 2017 building closing in:
- at 1:28.1, frame about 17 m wide;
- at 1:29.0, about 5.5 m wide (its two windows);
- at 1:30.5, about 1 m wide (the south window's opening).

The flight over the city happens during line 26 and the act break: at 1:26.4 about 500 m up, frame about 500 m wide; at 1:27.6 about 100 m up.

**Change:**
- Move "Down through clear dusk air (no deck now: this is 2017) over the city, along the river to the old town" into line 26's On screen, after "…never enters it."
- Line 27's On screen becomes: "On the 135 mm lens the 2017 building fills the frame and grows: its roof and brick east face (frame about 17 m wide at 1:28.1), then its two lit second-floor windows (about 5.5 m wide at 1:29.0), then the south window alone, glowing a faint honey where the thread enters it, filling the frame by about 1:30.5. The camera crosses the window's outer face at about 1:31.4 and its inner face at 1:31.7, looking 45° down."

**3. The thread is seen end-on, as a dot, not as a trail.**

Lines 25-27 and §3 C10 say the thread "runs down toward the old town along the camera's line" and "runs along its line to the window". C10 is a straight line through the lens. Any line through the camera's centre projects to one point, whatever the pitch. A thread on the descent line would be a single dot on the old town (466 px below centre at the start, centred later), never "a trail to follow".

**Change:**
- In line 26, §3 C10 and token_deck/tokens_gn, replace "along the camera's line" with: "a straight thread from the film's last light, 100 m south of the descent's ground track over the river, down to the south east window. From the camera it is a line converging on the window from the left of frame, never end-on."
- With that offset it is about 7° off the camera's line at the deck height. Its offset from the camera's path is about 12% of the camera's distance to the window: 0.15 m at the outer face, inside the 1.0 m opening and the 0.71 m clear gap.
- Line 26's "The thread stays centred" becomes "The window at the thread's end stays centred."

**4. The 2017 windows: "sash" contradicts "1.3 m clear" and the camera's passes.**

C10 enters the south east window and C12 leaves by the north east one, and A6's 0.71 m clear gap uses the full 1.0 × 1.3 m opening. A sash window can't open over its full height: its sashes overlap, and a raised lower sash clears only about 0.65 m. Closed, it puts glass and glazing bars across the lens's path. A board artist drawing "sash windows" would draw both.

**Change:** in §3 (the 2017 building), §5.1 #14 room2017, lines 27 and 33 and K10, replace "sash windows" with "side-hung casement windows, two leaves each, opened fully outward flat against the brick". Opening outward keeps the leaves clear of the desk and the paper inside. Every number stays: 1.0 × 1.3 m clear, a 0.3 m reveal, 0.71 m at 45°.

**5. The glyph inside a capsule has no colour, and the only one the plan gives fails rule 3.**

The bead is honey #E8A94A with a warm-white centre. The only glyph colour in the plan is the Word's cream #F3E6C8. Cream on honey is 1.67:1 (relative luminance 0.80 against 0.46), and on the warm-white centre it is about 1.1:1. §2.3 rule 3 asks 4.5:1 for line 3's must-read bead glyphs (and K6's beads if they carry glyphs).

**Change:** in §2.1 Token, after "a bead that carries a glyph stretches sideways into a capsule…", add: "Its glyph is dark warm ink #3A2E26, 6.4:1 against the honey core and more against the warm-white centre. A capsule's glyph is never cream." Add "the glyph a token carries" to §2.2's ink row (Means). Any other choice must measure at least 4.5:1 against the capsule directly behind the glyph.

**6. K5 (and A4's K5 line): the wrong lens, and beads that can't be in frame.**

At 0:41.8 the plan's own curves give pitch +2.2° (+14 → 0 over 0:39.9-0:42.6) and focal 48.2 mm (24 → 50 over 0:37.5-0:42.8), not "about 44 mm". The frame top is then 14.1° up. From 70 m:
- **The base.** It is in frame only beyond 2.1 km: a band about 290-540 px above centre, from 2.1 km out to its west edge at 4.7 km (6.4° up).
- **A shaft 400 m away.** It is visible only below 170 m. It enters from the frame top with beads about 26 px there, and lands at 3.8 px. Its mid-height (300 m) bead is 30° up, out of frame, so "about 41 px at mid-height" can't be drawn.
- **A shaft at 2.1 km or more.** It hangs whole from the band, with beads about 17 px at the base, 9 px at mid-height and under 1 px landing.

**Change:**
- **K5.** "About 48 mm, pitch about +2°."
- **K5, the rain sentence.** "From it, shafts of honey beads fall onto the new town's roofs. Shafts beyond about 2 km hang whole from the band (beads about 17 px at the base, 9 px at mid-height). Nearer shafts, 400 m to 2 km away, fall into the frame from its top edge (about 26 px there for a shaft 400 m away) and shrink to 3-4 px as they land. Separate beads in every shaft, never a bar, each shaft ending exactly on a roof."
- **A4.** Replace "K5, a mid-height bead 400 m away at 44 mm, 41 px" with the same figures.

**7. The 2017 office isn't specified enough to draw lines 29-32 and K11, and C11's timing depends on what's missing.**

- **Board heights.** `c11_c15.py` places the English sentence 1.2-1.5 m above the floor; the plan gives no heights. With the camera's eye at 1.75 m:
  - title-safe on the board is −0.22 to 1.59 m at 1:37.5 (pitch −9.4°, 6.29 m);
  - it is 0.58 to 2.13 m once the pitch is −4° at 5.5 m.
  
  A line written above 1.59 m, where a board's top lines usually go, isn't readable at 1:37.5.
- **Window positions.** The plan doesn't say where along the 5 m east wall the two windows are. Yet C11 must enter by one, drift north at 0.2-0.3 m/s for 12.5 s (2.5-3.75 m) and leave straight east by the other. The drift length has to equal the windows' spacing.

**Change:**
- **§3 (the 2017 building).** Add "window centres 1.0 m and 4.0 m from the office's south wall, 3.0 m apart".
- **§3 C11.** Write the drift as "3.0 m north over 1:39.3-1:53.5 (about 0.24 m/s), ending in line with the north east window".
- **§5.1 #15, board_drawings.** Add the heights above the office floor, with every line of writing between 0.60 and 1.59 m:
  - at the board's south end (left), 0.3-1.4 m from the south wall, "The cat sat on the mat." at 1.30-1.43 m, with arrows down-right to "Die Katze saß auf der Matte." at 1.00-1.13 m and "Le chat était assis sur le tapis." at 0.70-0.83 m;
  - "She poured coffee into her ___" at 1.30-1.43 m, about 1.6-3.1 m from the south wall;
  - the two-stack diagram about 2.4-3.6 m from the south wall, 0.6-1.6 m high;
  - the callout at the north end, about 3.2-4.9 m from the south wall, its sentence at 1.20-1.33 m, the drawing inside 0.55-2.15 m.
- **Why this works.** Each sentence is then inside the frame and title-safe when its line reads it, at the camera positions the drift gives. K11 (camera about 3.7 m from the south wall at 1:50.5) shows the board's north end, a strip of the north wall and the stacks at the left edge, as written.

---

## 3. The director's two open questions

**(a) The paper's title is readable only in the last 0.5 s of "Attention Is All You Need" (1:32.2-1:33.7). Acceptable, not a fault.**
- **The page is visible throughout.** The title is in frame and growing through the whole line: about 42 px at 1:31.7 and 63 px at 1:32.0.
- **It passes both rules from 1:32.2.** It is at 70 px, and its ends move under 300 px/s (291 px/s at 1:32.20). It is then held 1.5 s, its full reading time.
- **No rule asks for it earlier.** Rule 4 only limits text appearing more than 0.8 s before the voice; nothing requires text to arrive before its words. The picture lands on the name as the voice finishes it, and the read runs 1.0 s into line 29, whose first words ("By then,") need no picture.
- **Nothing collides.** No other must-read item is up until 1:37.5.
- **Condition for the animatic.** On the aligned v8 take, the title must be at 70 px and under 300 px/s no later than the onset of "Need", and held at least 1.5 s. If the take moves it later, fix it by starting C10 or the thinning earlier, never by raising C10's speed.

**(b) The speed cap applied to everything in frame, not only the tracked subject. That is the correct reading, not too strict.**
- **What a centred subject doesn't fix.** It keeps the eye on the subject, but it doesn't stop a large, detailed surface elsewhere in the frame from smearing or juddering.
- **What the looser reading would allow.** A11 shows the review's C10 sweeping the sinking deck top past the lens at 3.78/s, and the 2017 building's roof and facade at 2.3/s. That is the "rushed dive" round 28 failed on, and the client's rushed-motion gate fails it again.
- **The professional basis.** Judder and strobing guidance (the "7-second" rule for pans) is about any high-contrast detail crossing the frame, not about the subject alone.
- **What it costs.** It cost C10 about 0.5 s of arrival, recovered by the 135 mm end.
- **The one exemption is correct.** A subject that moves with the camera (C1's and C15's words) has no screen motion to cap.

The same logic has one consequence revision 3 doesn't apply: a zoom adds image flow just as camera travel does (optional note 2).

---

## 4. Optional notes (not blocking; test in previz or the animatic)

1. **C11's tilt is the fastest image motion in the film.**
   - **The numbers.** 9.76°/s at 132 mm moves the picture 1,198 px/s (at 1:34.1), and still about 900 px/s at 98 mm. Every other turn in the film is 446 px/s or less: C1 364, C4 362, C10 446, C2's yaw 176.
   - **Why the cap misses it.** The 10°/s cap is blind to focal length, and round 28's whip fault was a screen-speed fault.
   - **The fix to try.** In previz, tie the tilt rate to the lens (rate ∝ 1/focal), capped at about 600-700 px/s. My simulation shows the English is then readable from about 1:37.9-1:38.2 instead of 1:37.5.
   - **The trade.** The read would run 1.3-1.6 s past line 29 instead of 0.7 s, so weigh it on the real voice. Add a px/s turn check (°/s × focal) to the camera scan either way.
2. **C10's zoom on top of the descent.**
   - **The numbers.** Over 1:25.5-1:28.0 the descent runs at 1.27-1.40/s against the title and the zoom adds up to 1.08/s. The picture magnifies about 78× in 2 s (from 2,324 m at 25.5 mm to 149 m at 127 mm).
   - **What to do.** If previz reads it as a crash zoom, spread the zoom 24 → 135 mm over about 1:24.4-1:30.0 and re-run `c10.py final`. A wider lens late in the approach may bring the building's roof into the ray cast, so watch the arrival time.
3. **Time running back at 1:24.4.**
   - **What the viewer sees.** From 5 km and 2.5 km up, the deck's thickness barely shows (the R3 reasoning: "from above only footprints show"). The visible event is the film clearing at 6 km/s from 1:25.0, under "…cognitive power".
   - **What to check in the style frames.** The thinning must read as the top's billows collapsing into a brightening film (line 5's look reversed), so the clear reads as going back in time and not as the revolution failing.
   - **The trade.** The 1.2 s lead is forced by the camera, and §7 records it. Consider starting the music's soft reversing swell under it.
4. **K10's depth of field.** At 135 mm and 0.48 m, f/2.8 gives about 2 mm of depth of field. The 7 mm title at 45° is 5 mm deep, so it would be partly soft. Set f/8 or smaller (about 6 mm), which still blurs the author lines.
5. **Keep the path clear.**
   - **The lamp.** Place the desk lamp off C10's final 1.3 m (for example, 0.4 m north of the title).
   - **The dictionary shelf.** Put it on a side wall at least 1.2 m from C11's glide, so it leaves the 65 mm frame before it passes faster than the 0.5/s lateral cap.
6. **K11's "large circle".** A circle round a 1.51 m sentence with arcs above it is about 1.6 m (1,000 px) tall: nearly the whole frame. Draw it as an ellipse or rounded callout about 1.8 × 0.7 m.
7. **px conventions.** Write in A1 and A9 that glyph px are effective (foreshortened) heights and capsule px are true sizes, and drop `text.py`'s 877 px capsule row from any board reference. K2's figures are the ones to draw.
8. **Wording in A6.** "The page is 7.7 m from the board" is the camera's distance. The page is 7.4 m from the board (an 8 m office, the title 0.6 m in from the window).
9. **"cup" in honey on the whiteboard** (outside revision 3's changes). At equal exposure, honey on white is about 1.9:1. At the style frames, the emissive "cup" must measure at least 4.5:1 against the board as lit, or carry a thin ink outline.
10. **facts.md.** Add the open rows (the postcard pair, the encyclopedia, recipe and review lines, "384,400 km / to the Moon.") before the boards are reviewed, because the gate checks on-screen text against facts.

## 5. What passes

- **R1, R3, R5, R7, and R6's law.** All as listed in section 1.
- **R2 for line 5.** The far decks are out of frame during the shrink and growth.
- **R4's camera.** C8 through the break, C9's drift, and C10's keyed descent, crossing and 135 mm end, all reproduced by the scripts.
- **The twelve optional notes.**
- **The director's corrections.** C1's glyphs, the wall's 5 px, C5's quintic, the capsule geometry, C10, C11's arithmetic and K11's framing.
- **The two found-while-checking fixes.** The dormer row on the north quay, and K8 at 2.83 km.
- **The render rules and budget,** unchanged.
