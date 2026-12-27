# Section Zero · Units 1–6 · Nothing left behind (open items before a FINAL lock)

Review sweep, read-only, Wed Dec 23, 2026, about 14:30–15:05 EST. Nothing was changed, rendered or published.
Why: Hadi, 14:27 EST, said: "Don't rush it make sure that you are taking care of all the things that we have discussed so that when we lock the six unit it is for good."

Sources read: arrows-and-gaps/HADI-BRIEF.md; ~/MEMORY.md; ~/memory/topics/section-zero.md; ops asks-ledger.md and job-queue.md; consistency/MORNING-DECISIONS.md, label-decision-costing.md, docs-check.md; unit3 QA-REPORT + label-test NOTE-v2; unit4 TASTE-ITEMS; unit5 HADI-QUESTIONS + QA-REPORT; unit6 HADI-QUESTIONS, CHANGES-LOG, QA-REPORT, review/SUPPLEMENT-REVIEW; unit6-inventory; clean-music/FOUND.md + PLAN.md; cut17-prep/PLAN.md + MORNING-RUNBOOK.md; unit7-prep/PLAN.md; and every Hadi message in the main chat since Dec 22, 2026 (read from the message store), plus Ravi's promises in the same span.

Times are inside each unit's delivered video (0:00 = its first frame) unless marked "film".
Tags: **[ARROWS]** = the arrow-shape work (ARROW-INVENTORY.md) will touch or reopen this. **[GAPS]** = the missing-animation audit (GAPS-U3-U4.md, GAPS-U5-U6.md) will add to or decide this.

---

## Summary

| Section | Count |
|---|---:|
| 1. Open decisions for Hadi on Units 1–6 (deduplicated) | 27 |
| 2. Asks / promises not delivered or still partial | 14 |
| 3. Consistency risks that would make a lock not final | 9 |
| 4. Unit 7+ only (kept separate) | 12 |
| 5. Things Hadi may have missed | 7 |

**The big change since the morning sheet:** Hadi's arrow standard (14:26) reopens every unit that has arrows, including locked Units 1–2 if they contain arrows. Units 3–6 already need whole-stretch or whole-unit renders for it. So the old plan, "lock as delivered → Cut 17 in an hour → labels later as their own cut", no longer works. The cheapest correct order is now: **settle every decision below first, then build arrows + labels + gap animations + accepted fixes together, then render each unit once and lock it.** That way no unit is rendered twice. (Evidence: label-decision-costing.md shows Units 3 and 4 tag stretches are 90–95% of the unit, so whole-unit renders are needed. Arrows are on screen in most of the same frames.) This changes one earlier recommendation. See 1.1.

---

## 1. Open decisions for Hadi (Units 1–6)

### Film-wide

**1.1 Boat-name labels: size and style** [ARROWS: same renders] (film-wide; shown first in Unit 3, also in Units 4, 5 and 6)
- **Where to look:** the one-frame test image `unit3-ravi-v2/label-test/three/label-three-styles-one-frame-v2.png` (Unit 3, frame 2700, the crowded seven-word map). In Unit 4 the names grow back at 0:19.1–0:21.1, under "What would our map look like if we gave every vessel a number for speed?"
- **On screen now:** capital Oswald tags about 16 px tall in Units 3–5. Unit 2 uses the same names in lowercase Lora on cream plaques at a readable size. Unit 6 labels are already lowercase.
- **A, keep 16 px capitals:** no work. But the text is below our 24 px phone minimum, and the style changes between Unit 2 and Unit 3.
- **B, 24 px capitals:** readable. Crowding in the seven-word map (RUNABOUT had to move 40 px). The style gap with Unit 2 stays.
- **C, Unit 2 lowercase Lora plaques, readable size:** one style for boat names across the whole film. Wider plaques; four labels needed nudges in the test frame. Unit 2 stays as it is.
- **Recommendation: C (unchanged).** **What changed:** it should no longer be its own later cut. Units 3–5 now re-render for arrows anyway, so C rides in the same render (about 3–4 h of layout and QA worker time, near-zero extra render time). Decide it before the arrow build starts.
- Hadi said at 14:26 he "didn't notice" this image. It was delivered at about 06:48 EST in the Unit 3 v2 message. Show it again (section 5).

**1.2 Readout digit size (Units 3–4)** [new to Hadi]
- **On screen now:** readout digits ([8], [6, 2] and others) are about 14 px. label-decision-costing.md lists this as "a separate, smaller question not costed". It has never been asked.
- **Options:** keep; or raise to the 24 px kit minimum in the same render as 1.1.
- **Recommendation:** raise them to readable size in the same pass. The phone-first rule is film-wide.

**1.3 Title-safe margin: 4 Unit 6 labels** (Unit 6; tied to 1.1)
- "houseboat" (frame 795, 34 px into the margin, bottom right), "cutter" (frame 651, 15 px, right), "boatness" (frame 1766, 17 px, right), "common origin" (frame 1820, 16 px, left). None is cut off, and all are readable on a phone. Evidence: `unit6-ravi-v1/review/evidence/safe-area-flags.png`.
- **Options:** leave; or nudge them inside title-safe as part of the label pass.
- **Recommendation:** nudge them during the label pass. It costs almost nothing there, and bigger labels from 1.1 would push them further out.

**1.4 Unit 6 music bed**
- B (clean recording, continues seamlessly from Unit 5, music lasts to the last frame) or A (old Cut 16 score: dip at the 5→6 join, silent for about 2.3 s at the end, 1.6 dB quieter). **Recommendation: B**, which is already built.

**1.5 Unit 6 chimes**
- The old score has 7 bell tones and 4 ticks baked in. In the comparison file they play about 2.6 s and 2.3 s early. **Options:** 1, no chimes; 2, chimes rebuilt as their own sound on their picture moments (about 30 min). **Recommendation: 1.** The shutter stays the film's only sound effect.

**1.6 Music raised where it used to dip (Units 3–5)**
- The volume never drops below the under-voice level now. The old dips only hid file joins. **Listen spots:** Unit 3 at about 1:42 and 2:12; Unit 5 at about 0:42.5 and 1:24.5. **Recommendation: accept.**

**1.7 3D arrow scope: which scenes count as "3D / computer space"?** [ARROWS, new]
- Hadi: flat lines are fine in 2D; arrows become round shafts with cone heads "as we enter 3D and the computer space".
- **Edge case:** Unit 4 adds the third axis while still in the workshop (a 3D scene, but not computer space). Unit 3 is a flat tray plane. Unit 5 enters the computer.
- **Recommendation:** decide by geometry, not location. Arrows in any scene where the camera sees depth (Unit 4's 3D axes and Units 5–6) get the 3D cone treatment. Flat-plane scenes (Unit 2's rule, Unit 3's tray) keep flat shapes with heads about twice as big.
- ARROW-INVENTORY.md should give the per-shot list. Hadi confirms that split once, and it becomes the standard.

**1.8 Do Units 1–2 reopen for arrowheads?** [ARROWS, new]
- Hadi said "fix the arrow shapes across the whole units… all the way to unit six", but also "one and two are already consolidated" (about animation).
- If Units 1–2 contain arrows (Unit 1 has the curly arrow; Unit 2 has direction words/size rule, so ARROW-INVENTORY must confirm), doubling the heads reopens two locked units.
- **Recommendation:** apply the head-size standard there too, so arrows look the same film-wide. Re-render only the frames that contain arrows, splice them in with a seam check, and re-lock with a strip of before and after frames. Ask Hadi explicitly, because these are locked units.

**1.9 Accents that sit on arrows must be re-checked** [ARROWS]
- These approved or applied accents are drawn on arrowheads or shafts, so they change shape with the new arrows:
  - Unit 3: deep honey heads on "both" (1:36.4), the shimmer bead on "perpendicular" (about 2:11), the galleon glow on "direction" (0:50).
  - Unit 4: glow arrows on "close", the orange trial arrow at 0:55.
  - Unit 6: glow on "both" (0:42.1), the step-arrow flare (0:52.0, the weakest accent at 3.2:1), the "live" glow (1:07.6).
- **Not a decision unless something fails.** Note for Hadi: bigger heads will make the "both" and flare accents easier to see. Each accent gets re-measured for contrast and eye-checked after the arrow build.

### Unit 3 · v2

**1.10 Deep honey arrowheads on "both"**: 1:36.4, "Yet both are boats." Colour `#B16D19`, 3.6:1. Keep, or choose another colour. **Recommendation: keep.** [ARROWS: re-measure on the new heads]

**1.11 Shimmer bead on "perpendicular"**: about 2:11. Keep the visible bead, or make it fainter (the faint version could not be seen). **Recommendation: keep.** [ARROWS: the bead travels along the shaft, so rebuild it on the new shaft]

**1.12 Halo for the glow (0:50) and heads (1:36)**: both pass 3:1 but are softer than at rest. Keep, or add a halo (about 1 h or more). **Recommendation: keep.** Revisit after the arrows, because bigger heads may settle it.

**1.13 Unit 3 lock**, after the arrows, labels and any gap additions. [ARROWS][GAPS]

### Unit 4 · v1

**1.14 Question pause inside a take**: 0:55.3, "Where could its arrow go?" then "There's no direction left…" at 0:56.3. The pause is 0.66 s while the orange trial arrow swings.
- A: split the take in its silence to about 1.6 s (+28 frames, no words cut). B: leave it.
- **Recommendation: A.** This is the first time a take would be split, so it is Hadi's call.

**1.15 Pause after "…of this pattern, too."**: "too." at 0:24.5, next sentence at 0:25.7. The photo is held still for 0.90 s. **Recommendation:** 1.10 s (+6 frames).

**1.16 Cutter exit starts on "up?"**: 0:42.1, "Where does that purpose show up?" The shrink starts about 7 frames before the word ends. **Recommendation: keep.** Fixing it would push the pause to 1.85 s. [GAPS: "purpose" is exactly the stretch Hadi named; the gap audit may add emphasis here, so decide both together]

**1.17 Unit 4 lock.** [ARROWS][GAPS]

### Unit 5 · v1

**1.18 Q1, arrows bend before "bend"**: 0:52.0–1:06.2, "…from the distant origin. Or bend them at the local origin." The bend starts about 1 s before the word. **Recommendation:** retime so the bend starts on "Or" (0:54.9), is complete on "origin." (0:56.1), and straightening ends on "need it." (1:05.4). [ARROWS: these are the same 429 arc objects, so retime them in the arrow rebuild, not twice]

**1.19 Q2, glow on "direction."** at 0:07.4 on the cream photo. An amber glow lowered contrast. **Recommendation:** no accent. [ARROWS: bigger heads on the photo make this stronger without a glow. The photo texture must be re-exposed with the new arrows, see 3.4]

**1.20 Q3, section-turn pause before "Now look back"**: 1:33.8–1:34.7, now 0.76 s while the card fades. **Recommendation:** about 1.1 s (+10 frames).

**1.21 Q4, "02" photo ghost**: 1:39.4–1:42.8, "…our second photograph comes back into view." **Recommendation:** keep the live arrows, no ghost.

**1.22 Q5, LANGUAGE MODELS sign inside the speed-arrows photo**: 0:17.9–0:23.5, "Here, each boat sits at the tip of its arrow." The printed photo has no sign. **Recommendation:** re-expose the photo from current Unit 4. [ARROWS + 1.1: re-expose it once, after the arrows and labels change in Unit 4, so the photo shows the final look]

**1.23 Q6, short 0.48 s pause during a crossfade**: 0:17.6, "…sent others below it." / "Here, each boat…" **Recommendation:** keep. To lengthen it, retime the crossfade (+7 frames); don't hold a frame.

**1.24 Unit 5 lock.** [ARROWS][GAPS]

### Unit 6 · v1

**1.25 Long 2.5 s pause after "So let's choose a different three."**: 0:22.4–0:25.0, the drums roll. **Recommendation:** keep.

**1.26 Fast camera swing to the houseboat**: fastest at 0:47.2–0:47.8, "Look at the houseboat." **Recommendation:** start it about 0.6 s earlier so it is slower. No words move.

**1.27 "common origin" label**: starts 1:00.3, full at 1:00.9, fades 1:02.4–1:03.1. It is smaller than "boatness" and fades instead of growing. **Recommendation:** grow it from a dot with bounces, landing when the copy arrives, at "boatness" size (tied to 1.1).

**Also in Unit 6, smaller applied items Hadi has not yet seen called out.** One look; these are not separate questions unless he objects:
- The "axes?" hold pauses a slow boat turn for about 0.5 s (1.2°) at 0:12.1. Clean alternative: stretch the turn, re-render about 92 frames.
- The step flare is 2.3→3.2 contrast (the weakest), and the "live" glow is 6.2→7.9. [ARROWS]
- The average glint reaches full brightness 2 frames before "average." (1:16.4).
- Music fades from the last sentence to silence on the last frame.
- "transport", "sport", "patrol" (group) and "staying aboard" labels fade in instead of growing. **Recommendation:** grow them like the other labels in the label pass, because the same asset type should enter the same way nearby. [GAPS may also cover this]

**Unit 6 lock.** [ARROWS][GAPS]

(Units 1 and 2: no open taste decisions. Locked. Only 1.8 could reopen them.)

---

## 2. Asks and promises not delivered, or still partial

| # | Item | Status now | What closes it |
|---|---|---|---|
| 2.1 | **Per-unit movies in Cut 16 for Units 1 and 3–6 carry the old sound.** Only the full film and combined Units 1–2 v2 have the new joins. | Partial. Cut 17 plan uploads new per-unit movies for **3, 4, 5 (and 6)** only. **Unit 1's per-unit movie is not in the Cut 17 upload list** (cut17-prep/PLAN.md §55, RUNBOOK l.349). | Add a Unit 1 per-unit movie, cut from the final film audio, to the Cut 17 upload, so every per-unit file matches the film. Add this to the runbook. |
| 2.2 | **Units 1–2 combined v2** (music join fixed, 136.8 s), delivered 03:27 EST. | No explicit verdict. Hadi's 14:26 "unit one, two… seem all right" may cover it, but we don't know which file he watched. | One-line confirmation from Hadi (see 5.2). |
| 2.3 | **Unit 5 one-second residual at −70 dB (local 82 s)** in the old Cut 16 score. | **Closed, no longer relevant.** Unit 5 v1's bed is rebuilt from the clean recording (sample-exact one run), so the old score file isn't used. | Nothing. Record it as closed. |
| 2.4 | **Unit 6 −55 dB residual in the old score.** | **Closed.** Explained by the baked-in chimes and ticks. v1 bed B is the clean recording. | Nothing (decision 1.5 remains). |
| 2.5 | **4 Unit 6 labels inside title-safe** | Open, flag only | Decision 1.3, done in the label pass. |
| 2.6 | **transport / sport / patrol / staying aboard fade instead of grow** | Open | Decision under Unit 6 (label pass). [GAPS] |
| 2.7 | **kit `label_grow` can show a dot from frame 1** if a label's original curve starts late | Open kit risk, not fixed in kit | Fix `kit/labels.py`/label_grow so the scale is 0 before the grow start (code-only plus self-test), **before** the label pass uses it in Units 3–6. Add a first-appearance pixel check to QA. |
| 2.8 | **Unit 6 0.57 px jump at the "come from?" cut** (0:53.0–0:54.6) | Measured as the same as ordinary frame-to-frame drift, so invisible | Leave. It gets re-rendered anyway if Unit 6 goes whole-unit for arrows or labels; then it disappears for free if the pause is rebuilt by re-timing the scene, not by cutting frames. |
| 2.9 | **"axes?" hold pauses the slow boat turn** (0:12.1, about 0.5 s) | Flag | If Unit 6 re-renders for arrows, stretch the turn in the scene (the clean fix) at no extra cost. Recommend doing that. |
| 2.10 | **Unit 6 notes from the Dec 22 Cut 13 check, never resolved:** (a) "8:15–8:21 [film]: the original step shrinks to a tiny tick just as 'it still points the same way' plays, so you can't compare the two on a phone"; (b) long stills of about 4.5 s at film 8:10 and about 8 s at film 8:21. | (a) **Not addressed.** The Unit 6 inventory marks the copy travel U6-34 as "Keep picture" and has no row about the original step shrinking. (b) Partly: v1 added accents in some long stills. | GAPS-U5-U6 should check (a) on the v1 video (local about 0:54–1:01) and (b), and propose whether the original step stays visible for comparison. Then it's Hadi's call. Ravi told Hadi these on Dec 22 and they dropped out of the lists. |
| 2.11 | **Speed test** (Hadi, Dec 22: small changes on Units 1–6 each under 5 minutes; render time separate; gate for Unit 7) | Never formally closed. Evidence: Unit 6 per-fix timed workers, 11 of 13 within 5 min (the two over were analysis-only pause items, 330 s and 420 s). Units 3–5 per-fix times are in their CHANGES-LOGs, but there's no summary against the 5-minute bar. | Write a one-page timing summary across Units 3–6 (edit / verify / render, against 5 min) and ask Hadi whether it counts as passed, or whether he wants to give the planned feedback tasks. See 5.4. |
| 2.12 | **Dashboard cadence** (Hadi 14:28: 15 min while work exists, 30 min when he's away and idle, hourly when he's asleep and idle) | Appears done: cron title now reads "15 min while working, 30/60 min while idle", and AGENTS/MEMORY are updated. | Main agent confirms the cron body logic with cron_view. Not a Units 1–6 lock item. |
| 2.13 | **Briefing Hadi asked for at 14:26** ("Give me a briefing of what you have done") | In progress by main agent | Deliver with the arrow and gap results. |
| 2.14 | **Unit 3 Doc "still your calls" list** was incomplete (docs-check) | Fixed and appended at 07:40 | When decisions land, append a final "Hadi's decisions & lock" section to each Unit 3–6 Doc, as was done for Unit 2. |

---

## 3. Consistency risks that would make a lock not final

**3.1 Arrows vs locks (biggest).** Any unit locked before the arrow standard is applied will have to be reopened. → Lock Units 3–6 only after arrows are in. Ask about Units 1–2 explicitly (1.8). [ARROWS]

**3.2 Labels vs locks.** Labels B or C change Units 3–5 (and Unit 6 small). If Hadi locks before deciding, those locks reopen. B also leaves a style gap with Unit 2, and an "Oswald everywhere" variant would break the Unit 2 lock (costing says not recommended). → Decide 1.1 before the build. C keeps Unit 2 untouched.

**3.3 One renderer path per unit, not two passes.** Arrows, labels, the Unit 5 Q1 retime, gap animations, the Unit 4/5 pause edits and the Unit 6 camera swing touch the same frames. If they're built in sequence with renders between, units get rendered 2–3 times and seams multiply. → Build every approved change into each unit's RETIMED scene (`*-RETIMED.blend`), then render once per unit. Units 3 and 4 whole-unit (about 16 min and 45–60 min); Unit 5 whole-unit at -t 1 (about 11 min) is simpler than splicing many stretches; Unit 6 whole-unit (about 9 min).

**3.4 Photos that print the scene.** The Unit 3 "keep" print, the Unit 4 "keep" photo, and Unit 5 photo 02 (= the Unit 4 still) all show arrows and tags. → Re-expose them **after** Unit 4's final arrows, labels and sign, in this order: Unit 4 → Unit 5 photo 02 (this also settles Q5) → Unit 3 print from Unit 3 final. Otherwise a photo shows the old arrows next to the new live ones. [ARROWS]

**3.5 Pause edits change lengths, and Cut 17 numbers move.** Accepting 1.14/1.15/1.20 adds 44 frames. Gap animations must be timed on the final word times. → Apply pause edits earliest-first **before** gap animations are keyed (runbook order). Re-run the scene retime and the renderer overlay, and refresh Cut 17 expected lengths (15,541 / 15,547 frames will change).

**3.6 Joins.** Arrow look and label style must be identical on both sides of the 2→3, 3→4, 4→5 and 5→6 joins. Unit 5 starts on the star that Unit 4 ends on, and Unit 6 starts on Unit 5's final star (U6-01). → Join checks after the build: picture step, same arrow geometry at last and first frame, music (kit/qa join_music), loudness. If Units 1–2 aren't reopened, Unit 2 → Unit 3 is the boundary where flat and old-size heads meet the new ones. Check it.

**3.7 Kit standard missing.** There's no `kit/arrows.py` builder yet (the kit has labels, motion, exits and others, but no arrow module). If each unit's worker rebuilds arrows by hand, the "standard for all later units" won't exist. → Build one arrow builder (2D flat: shaft width, head about 2× old, proportion; 3D: round shaft plus cone head, thickness rule, material contract for the tray renderer). Self-test it, write the standard into section_zero_standards, then apply it per unit. [ARROWS]

**3.8 Same asset, same entrance or exit nearby.** Unit 6 group labels fade while the boat labels grow; "common origin" fades. Gap animations must reuse existing accent mechanisms (Units 1–2 glow, grow-from-dot, 3 bounces) and not invent new ones. → The review checks every added animation against an existing mechanism.

**3.9 Readout size.** If 1.2 isn't decided now, readouts are the one remaining sub-minimum text in Units 3–4 and would reopen them later.

---

## 4. Unit 7+ only (kept separate; not needed for the Units 1–6 lock)

1. Who makes the cloned-voice takes for Units 7–14 (118 spoken beats): (a) Ravi with fal access through secure setup plus the reference recording (recommended if Hadi is comfortable), (b) Codex/ChatGPT batches from Ravi's request tables, (c) Hadi records.
2. One batch per unit (recommended, Unit 7 first) or the whole tail now.
3. Word-checking tool: install faster-whisper locally (recommended) or use fal-whisper.
4. Hadi says "go" for Unit 7.
5. Unit 7 Q3: "home" and "floor area" labels at B078–B079 that the narration never names (B078 narration request is on HOLD for this).
6. Unit 7 Q4: FLOOR AREA / AGE as axis titles like Unit 3 (recommended) or the storyboard's two-line key.
7. Unit 7 Q5: music restart at the 6→7 join (one recording; 21.6 s left after Unit 6), accept the restart (recommended).
8. Unit 7 Q6: chapter title, "Concept space" (recommended).
9. Unit 7 Q7: faint "many more" arrows at B079, about 44 faint (recommended). [ARROWS: these must follow the new 3D standard]
10. Units 8–14: storyboard approval route, label density in dense units, music restart points (provisional 6→7, 9→10, 11→12, 13→14), Unit 9 foreign-word pronunciation, Unit 14 end-card wording.
11. The arrow standard applies to every later unit (Unit 7 is computer space, so 3D cones). The kit arrow builder (3.7) is a Unit 7 prerequisite.
12. Whole-film music replacement after Unit 14 (generated music not assumed approved).

Not Units 1–6, but tonight: daily review at about 21:30 EST (sync protocol, scratch deletion of about 3.2 GB needs Hadi's yes, duplicate Unit 2 Doc: trash neither without Hadi).

---

## 5. Things Hadi may have missed (bring to his attention)

1. **The label-size image already exists.** It was delivered at about 06:48 EST in the Unit 3 v2 message and he said he didn't notice it. Show `unit3-ravi-v2/label-test/three/label-three-styles-one-frame-v2.png` again as an image, with one line per group (A 16 px capitals / B 24 px capitals / C Unit 2 lowercase plaques) and, if useful, the kit's phone-size samples (`kit/label-test-16-phone.png`, `kit/label-test-24-phone.png`; these are kit self-test renders, not Unit 3 crops. A phone-size crop of the Unit 3 frame would be fairer and takes seconds to make).
2. **Which files did he watch?** "Unit one, two, three, four, five they seem all right." If he watched the Cut 16 per-unit movies in Drive, Units 3–5 were the **old versions with old sound**, not Ravi v2/v1. Confirm that he watched `Unit-03-Ravi-v2.mp4`, `Unit-04-Ravi-v1.mp4`, `Unit-05-Ravi-v1.mp4` and the combined Units 1–2 v2, and whether he has seen Unit 6 v1 (he didn't mention 6).
3. **The decision sheet** (`files/Morning-Decisions-Units-3-6.pdf`) has 20-odd calls that he hasn't answered. Section 1 above supersedes it with the arrow-related changes. Send one consolidated list so he answers once.
4. **The speed-test gate for Unit 7** (2.11): he set it on Dec 22 and it has never been formally closed.
5. **Unit 6's Dec 22 note about the original step shrinking to a tick** (2.10a) dropped out of every later list.
6. **Arrows reopen Units 1–2** if they contain arrows (1.8). He called 1–2 "consolidated", so he needs to say yes before they're touched.
7. **The order changed:** with arrows, "lock as delivered → Cut 17 in an hour" is gone. The realistic order is: answer the decisions → one build per unit (arrows + labels + gaps + accepted fixes) → one render per unit → review → his lock → Cut 17 → Unit 7. Give him that order with honest estimates once ARROW-INVENTORY and the GAPS files land.

---

## Where the other workers' files plug in

- **ARROW-INVENTORY.md:** confirms which units and shots have arrows, 2D vs 3D per shot (decision 1.7), whether Units 1–2 have arrows (1.8), which accents sit on arrows (1.9), photo re-exposures (3.4) and render cost per unit.
- **GAPS-U3-U4.md / GAPS-U5-U6.md:** add new decision rows under each unit (only necessary emphasis, especially "purpose" in Unit 4 around 0:38–0:44 and Unit 6's purpose groups at about 0:36–0:43). They should also check 2.10 (Unit 6 original step and long stills) and the Unit 6 group-label entrances (2.6).
- When those land, the main agent folds their rows into section 1 and sends Hadi one list.
