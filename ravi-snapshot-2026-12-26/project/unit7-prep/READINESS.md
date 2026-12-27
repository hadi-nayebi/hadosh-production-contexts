# Section Zero · Unit 7 readiness audit

Research worker, Dec 23, 2026, 22:23–22:40 EST. Nothing was built, rendered, generated or spent. No scene, plan, kit or narration file was changed.
New files are only `unit7-prep/READINESS.md` (this file) and the scratch folder `unit7-prep/readiness/`, which holds the colour scripts, `axis-colours.json`, two Unit 5/6 frame grabs and the swatch `axis-colours-on-dark.png` (plus a 400 px copy).

Sources read: `unit7-prep/PLAN.md` (§1–§7), `narration-find/BATCH-PIPELINE.md`, `narration-find/batch/batch-plan.json`, `narration-find/GENERATION-PLAN.md` §2, `unit7-prep/NARRATION-REQUEST-U7.md`, `custom-skills/section_zero_standards/SKILL.md`, `kit/style.py`, `kit/selftest_labels.py`, `unit6-ravi-v2/CHANGES.md`, `work/cut16/Guide/Transcript.md`, and the custom.fal connector doc and helper.

---

## 1. §7 conflicts resolved against the current standards

### 1a. Origin grid

| # | §7 conflict | Resolution |
|---|---|---|
| G1 | B066's opening state is matched to Unit 6 **v1**. | Match the final frame of the Unit 6 version Hadi locks. That is expected to be **v4** (`unit6-ravi-v2/work/project/unit-06/Direction-06-Ravi-v4.blend`, frame 2346), which is rendering tonight. Unit 6's only grid is D2 at about f505–590, so its last frames carry no grid, and B066 opens the house-map grid fresh, as Hadi approved at 19:39. The arrowhead shrink in v3b/v4 changes head sizes on the house-map arrows from f2166 onward. Copy B066's starting values (head factors, camera, pins) **from the v4 scene's last frame**, not from v1 numbers. This follows the "unit opens on the same shot → copy the previous final-frame state from the scene" lesson. Write a handoff JSON like Unit 3's `u3-f4084-cards.json`. |
| G2 | B071/B072 shared-origin "halo". | Glow only. Make **no** `origin_grid` call at the global origin, and no ring pulse. The kit has no guard for this, so it becomes a review check: no grid objects alive at B071–B072 frames once the B066 grid has exited. |
| G3 | Material/Z axis colour unspecified. | The grid's Z axis keeps the **dashed-ruler style** used inside the computer (Unit 5 C), and the grid stays in the shared Unit 4 aqua vocabulary. The colour code lives on the **MATERIAL axis pill** (plum `#733F6A`, §1d). Never use SPEED violet. |
| G4 | (new) The B066 grid holds from B066 through B068.1, about 20 s. | The kit refuses events longer than about 70–100 frames unless `allow_long=True`, which is how the Unit 5 A1/A2 restyles ran. Set `allow_long=True`. Put a quiet range on B067's question pause padded by **14 frames**, so the ring tail stays out of the pause (kit review finding). Peak the pulse 4 frames after "again" in "local map again". |
| G5 | (new) Grid brightness cap. | The kit caps the grid below the dimmest arrow shaft. Unit 6's pastel house shafts are bright, so the cap should be workable, but the kit review warned that the grid can come out nearly invisible. Print the bake report per event and check a 400 px frame at the pulse peak before rendering. |
| G6 | B071 grid exit. | Thin, dim, and retract the outer lines first over about 30 frames, as the plan says, and finish before the shared-origin glow. Every line must dissolve smoothly to nothing (Hadi 19:50). The final kit (96 pieces, `INNER_SEGS=12`) does this. Run `check_masks.py` at ≤0.15 step on the baked B066 event before any render. |

### 1b. Arrows (Dec 23 standard; `kit/arrows.py`)

| # | §7 conflict | Resolution |
|---|---|---|
| A1 | B066 "13 arrows". | **The scene has 12.** Unit 6 ends on 12 house arrows (counted on the Unit 6 v2 frame at 77.0 s, `readiness/u6-77.0.png`; §1 of the plan also says "twelve house vectors"). B066 reuses those 12 arrows, already built to the standard with time-stable shrink factors in v3b/v4. Fix the "13" in PLAN §2 when the plan is next edited. The 13 directions belong to B078's concept star, a different set. |
| A2 | Step arrows (B071, B076, B073). | Build them with kit `arrows.py`: doubled heads (about 8.5× shaft), the tip never moves, round shaft plus cone (3D void), base about 11–30 px, head no more than half the arrow. Overlaps use `stable_overlap_factors` (one constant factor per overlap episode, equal heads within 1.25× shrink together). Gate: `size_jumps(shrunk, unshrunk)` = 0 over every frame range the arrows are on screen, plus a per-frame size plot reviewed. A phone-size still alone does not pass. |
| A3 | B078 13 star directions. | Same standard. Concept directions are straight (no bend). In a sphere sector some directions point end-on at some framings: lengthen the cone backwards from the fixed tip to at least 14 px visible, with the darker back disc. Pick framings where no **labelled** direction is end-on during its label's read window. |
| A4 | B079 faint "many more" arrows. | Same head geometry as the 13; only brightness (and no label) differs, so they never read as headless lines. 44 faint arrows plus 13 labelled ones means 57 heads crowding one star, and the overlap shrink will be heavy. Measure that before choosing a density (it feeds Q7). |
| A5 | (new) Material steps leave the house tip and copies travel to the origin (the B063 move). | Moving copies change overlap episodes frame by frame. Compute overlap factors on the **final animated paths** after the timing pass (block F), not before, or the factors will be stale. Retiming rule: never linearly resample per-frame keys across an on/off switch (the Unit 5 f1962 lesson). |

### 1c. Labels (option B, Dec 23)

| # | §7 conflict | Resolution |
|---|---|---|
| L1 | Q2 and "cap_px 16/24 awaiting Hadi". | **Settled. Remove Q2.** Axis names in CAPITALS, 16 px. Item names in lowercase Lora, 20 px (18 px in crowded frames). Readouts at least 24 px. |
| L2 | B066/B068 axis titles. | **FLOOR AREA, AGE, MATERIAL**: Oswald capitals, 16 px, paper lettering on pills in the new colours (§1d). This uses the Unit 5 dark-scene pill style, which is `kit/labels.axis_title`'s default. Q4 (axis titles versus the storyboard's two-line key) is still open in the plan. The titles keep one style per label kind and are the recommended choice. |
| L3 | Cabin/cottage tags. | Use the Unit 5 inside-computer tag precedent: lowercase Lora 20 px, dark ink on a cream card. Both compared homes get **honey** borders (package item 11: both compared boats honey), and the other homes are grey context. The B067 readout `48 sq m, 75 yr` is at least 24 px, paper on ink. Measure the **ascender** (l/h/b/k baseline to top) at the read frame, never the ink height. |
| L4 | Bundle labels (B068.1), "house" (B071), step labels (B076/B073), 13 star labels (B078), family words (B081/B082). | Follow the Unit 6 group-label precedent: lowercase, 20 px, grow in place from a 3% dot, full size on the spoken word. These are **luminous text** (Unit 6 dark-space rule: no cards). Keep the cap of at most 6 star labels readable at once. They need a new kit kind (`direction_label` / `family_word`) measured from Unit 6's group labels and selftested at 20 px. That is a kit edit for one named editor, and it is not done. |
| L5 | (new) Glowing-text colour on dark space. | Unit 6's drum words are cream because violet is about 0.8:1 on the dark glaze, and Hadi has not yet answered "cream versus bright axis tints film-wide". This audit measured that **bright tints of the three new axis colours at 7:1 lose their separation** (worst ΔE 12.8 under colour-blind simulation, below the kit's 15). So on dark space the colour code belongs on **pills**, and glowing text stays cream. That supports the cream answer. |

### 1d. Proposed FLOOR AREA / AGE / MATERIAL colours

**Background measured** from Unit 5 v3 (1:00) and Unit 6 v2 (0:10, 1:17) frames: median space `#071A24`, brightest 20% of background `#0F2330`, corners `#030E19`.

**Rule applied** (the kit's own checks, extended to dark space):
- PAPER `#FFF0CA` lettering on the pill at least 4.5:1, because 16 px is small text.
- Each colour at least ΔE76 20 from every reserved role colour in normal vision (teal `#00595B`, navy `#132B39`, violet `#5B2A86`, honey `#B16D19`, grey `#857D70`).
- Every pair of colours on screen together in B066–B068.1 (the three axes, honey and grey) at least ΔE 15 in normal vision **and** simulated deuteranopia, protanopia and tritanopia (Machado 2009, the same matrices as `kit/selftest_labels.py`).
- Pill against space no worse than SIZE teal's 2.18:1, which was already accepted on dark in Unit 5.

| Axis | Colour | PAPER on pill | Pill vs space (median) | Nearest reserved, ΔE | Why this hue |
|---|---|---:|---:|---|---|
| **FLOOR AREA** | brick red `#992626` | **6.98:1** | 2.25:1 | honey, 39.9 | Warm and strong, and clearly not honey or orange, even colour-blind. |
| **AGE** | cobalt blue `#3E5AB0` | **5.64:1** | 2.79:1 | violet, 26.2 | Deliberately in navy's blue family, so "age" feels related to the boats' time axis while staying a different, readable colour. Navy itself is 1.21:1 on dark and nearly vanishes (see swatch). |
| **MATERIAL** | plum `#733F6A` | **7.01:1** | 2.24:1 | violet, 30.2 | Kept away from the planned material inks (amber, rose, blue-grey) so the axis is never mistaken for one of its own values. |

- **Worst on-screen pair**, all four vision types: **ΔE 26.0** (FLOOR AREA against honey). Kit minimum is 15. PASS.
- **Pairwise among the three**: all ≥ 26 (script output in `readiness/`).
- Found by searching 714 qualifying colours, best triple by worst-case ΔE (`readiness/search3.py`; checker `readiness/check_set2.py`).
- Swatch on the real Unit 6 end frame: `readiness/axis-colours-on-dark.png`, new pills on top, reserved ones below for comparison.
- Rejected:
  - The pure maximum-distance optimiser picked neon (`#310DFF`, `#B80BD6`, `#BEFF26`), wrong for this muted film.
  - Every olive/green FLOOR AREA candidate collapses into honey under red-green colour blindness (ΔE 6–14).

Two flags for the builder and Hadi:
- **The material inks are not yet defined as colours.** The plan names only "wood amber, brick rose, stone blue-grey". Amber sits next to honey, which is the focus colour on the cabin and cottage in the same shot. Choose the inks **together with** these axes and with honey/grey, using the same check, before block C.
- **Unit 6's 12 homes already use a spread of pastel colours** (coral, gold, pink, lilac, blue, teal; see the frame). This is the per-item colour issue already flagged for Unit 5's star. When the material regroup happens (B068.1), either the homes take their material ink or the bundles become unreadable. Recommend homes recolour to their material ink on "point together".

To adopt these colours: add them to `kit/style.py` as reserved axis colours and extend the selftest's role list. That is a kit edit for one named editor, after Hadi agrees. Nothing has been changed.

---

## 2. First paid step for Unit 7 narration

### Preconditions (all free)
1. Hadi has locked Units 1–6 and said go for Unit 7. **Nothing below runs before that.**
2. B078 answered (question below). If he keeps the words, R03 joins the same step.
3. Balance read: `fal_api.py balance`. Last reading was **$10.93** (Dec 23). Needs at least $0.50 for this step plus re-takes.
4. Price read: `fal_api.py pricing fal-ai/chatterbox/text-to-speech` must still be **$0.025 per 1,000 characters**.
5. **Free estimate check** (fal's pricing-estimate endpoint, documented as not billed): one input of about 450 characters must estimate **$0.025**. Any other figure: **stop and re-plan**.
6. Reference audio: `approved-unit-one-voice.mp3` (SHA-256 `85268d80…dc21c`, 15.6 s). Its fal-hosted link is in `narration-find/fal-urls/` and stays private. Check it still resolves before submitting. If it has expired, re-hosting the user's own voice clip on his own fal account counts as an upload, so ask first.

### The requests (texts verbatim in `batch-plan.json`; character counts re-measured tonight by joining each request's beats with one space)

| Request | Beats | Characters | Est. speech | Calls | Cost |
|---|---|---:|---:|---:|---:|
| U07-R01 | B066 B067 B068 B068.1 (includes question B067) | **445** | 25.2 s | 3 | $0.075 |
| U07-R02 | B071 B076 B073 B075.1 | **459** | 25.0 s | 3 | $0.075 |
| U07-R04 | B081 B082 B079 | **307** | 16.9 s | 3 | $0.075 |
| U07-R03 | B072 B078 (**if B078 words unchanged**) | **119** | 6.1 s | 3 | $0.075 |
| **Step total** | 13 beats | | | **12** | **$0.30** |

- **Settings, every call:** exaggeration 0.62, cfg 0.30, temperature 0.70. The reference is the approved clip. Use three distinct fixed seeds per request, and record each seed **with** its exact request text, because a seed only reproduces identical text.
- **Cost check:** every call is under 1,000 characters, so each bills exactly **one** 1,000-character unit at $0.025, and 12 calls cost $0.30. Re-take reserve is about $0.15 (6 solo beats). Afterwards, `fal_api.py usage … --start <today>` must show $0.30, plus any re-takes. Server errors (500+) are not billed. 4xx errors are not promised free, so validate inputs first.
- **Truncation guard:** the model silently stops at 40 s. Every request here is at most 25.2 s estimated. A take passes only if it is under 38 s **and** ends on the request's last word.
- **After generation:** run `split.py REQUEST.json TAKE.wav OUTDIR`. Every cut sits in silence (gap ≥120 ms), and every beat must pass word-for-word, with `--recheck` on the chosen candidate. Pace must be 4.8–5.4 syllables/s, with first and last beat within 10% pace and 1 semitone pitch. B067 must rise. Ravi listens to every chosen beat, then Hadi picks.

### B078 question for Hadi (ready to send)

> **Unit 7 · about 0:59–1:02 (estimate; the real time is set by the narration takes) · beat B078**
>
> **Words:** "Size, age, and speed join them, each with a direction of its own."
>
> **On screen then:** the concept space assembles. Straight arrows fan out from one glowing origin in 3D, each with a small lowercase label at its tip, and size, age and speed arrive brighter, each on its own word. The storyboard labels **13** directions: brick, wood, house, **home**, boat, patrol, sport, transport, speed, age, size, **floor area**, stone. Two of them, **home** and **floor area**, are never said in this line or in the regrouping lines after it. Next, B081 and B082 sort the arrows into four families ("from nature", "things people make", "how we describe them", "things people do"), and those lines don't name home or floor area either.
>
> **What the viewer has already heard:** "floor area" is spoken in Unit 7's first line ("homes spread out by floor area and age"). "home" is spoken twice earlier: Unit 4, "the houseboat was designed to be a home. Where does that purpose show up?", and Unit 6, "One was designed to be a home."
>
> **Options:**
> - **A. Keep the words. Show all 13 labelled.** In the regroup, floor area joins size, age and speed ("how we describe them"), and home joins patrol, sport and transport ("things people do"), because Unit 4 called home the houseboat's *purpose*. Both labels are callbacks to words the viewer has heard. No narration change.
> - **B. Keep the words. Drop the home and floor area arrows.** 11 directions, each one spoken. Cleanest, but it loses two callbacks, and the storyboard's end frame becomes sparser.
> - **C. Change the words to name them**, for example "Size, floor area, age, and speed join them…" (and a home mention elsewhere). Every arrow gets spoken, but it changes your locked transcript, and the line gets longer.
>
> **Recommendation: A.** Every label is something the viewer has already heard, nothing on screen is unexplained, and each arrow lands in a family that matches what the film said about it. It also keeps your locked words, so B078 can be voiced in the same batch as the rest of Unit 7 for no extra cost or delay. (Not recommended: keeping the arrows but leaving them unlabelled. Unlabelled arrows would read as meaningless directions, which breaks the one-idea-per-arrow rule.)

---

## 3. Still missing before Unit 7 can start

**Gates (Hadi):**
1. Locks on Units 3, 4, 5 and 6, then his go for Unit 7. Cut 17 publishes between the two.
2. The B078 answer above. PLAN Q3 becomes this question.
3. Still-open PLAN questions: **Q4** axis titles versus two-line key (recommend titles), **Q5** music restart at 6→7 (forced: only 21.6 s of the recording remain after Unit 6), **Q6** chapter title, **Q7** faint-arrow density (feed in the A4 overlap measurement).
4. Agreement on the three axis colours (§1d), and the open film-wide "cream versus bright tints" call (§1c L5 supports cream).
5. Q1 is answered: package item 41, "all 118 lines fresh", in his cloned voice. Q2 is answered (labels B).

**Build tools not yet existing:**
6. **No fal submit or estimate tool exists.** `custom.fal/bin/fal_api.py` is read-only GET (balance, pricing, history, usage). The first paid step needs a small submit script: a POST to `queue.fal.run/fal-ai/chatterbox/text-to-speech` with the recipe, seeds and reference, storing request IDs in hidden files. It also needs the POST estimate call. Build it now with a **dry-run mode** that prints payload, character count and estimate, and gate real submission on Hadi's go. This can be done tonight without spending anything.
7. Kit: the `direction_label` / `family_word` label kinds (L4), and the new axis colours in `style.py` plus selftest (§1d). One named editor; the build coordinator owns nothing in `kit/` after tonight's grid work.
8. Material ink colours, defined and checked against axes, honey and grey (§1d flag).
9. Unit 6 **final** handoff: last-frame state JSON and still from the locked Unit 6 v4 scene (G1). This needs the v4 render and Hadi's lock first.
10. Music: a restart in-point for Unit 7 picked with `clean-music/joint.py`, after the narration length is known (block G). Unit 6's grid work must not change its audio. The plan's 240.41 s end point holds as long as Unit 6 stays 2,346 frames.

**Stale documents (text only, fix when the plan is next edited):**
11. PLAN §1/§6 still say "Unit 6 v1". §2 B066 says "13 arrows" (the scene has 12). §3 says "11 further home props", but Unit 6 already has all 12 house props in the scene, so reuse them. Q2 is still listed as open.
12. `unit7-prep/NARRATION-REQUEST-U7.md` is **superseded** by BATCH-PIPELINE: it plans solo ≤250-character requests split A/B, a "Codex runs it" route and an unconfirmed 48 kHz/24-bit delivery. Mark it superseded so nobody runs from it.
13. GENERATION-PLAN per-unit cost table (about line 389) (`~$0.11`, 56 calls for Unit 7) is obsolete. BATCH-PIPELINE's $0.30 / 12 calls is the current figure.

**Already in place:** linked workshop set and kit labels/arrows/origin_grid (proven Dec 23); BATCH-PIPELINE with `split.py` tested 19/19 cuts in silence; local faster-whisper installed; batch texts verbatim; reference clip found and hashed; block plan A–L with estimates (PLAN §4).
