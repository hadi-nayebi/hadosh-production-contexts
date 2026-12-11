# OBS-P007: Language-space transition (concepts → languages → first text-calculator step)
- stage: OBSERVE    - job: J0015 (JOBS.md)    - agent: 4a9d8f55
- upstream: plans/jobs/pending/P007.md; observe/CHATGPT_MATCH_B036-086.md; observe/OBS_concept-ladder.md (P006); Hadi 22:40 + 23:07 (relayed by Ravi)
- Drive: doc https://drive.google.com/file/d/1fS1adyuURmNcBeUVh2oAwJ2iGLGRa6-t/view · infographic https://drive.google.com/file/d/12N3oZElFIhlrRz0IPVmGYiHENc9m8_j6/view
- downstream: P016 `OBS_story-arc-after-concepts.md` (whole arc, owns wording/order); PLAN job for b081-085 / b086-090 fragments (to be created)
- stretch/scope: B081–B087 (cut 8:43.1–9:23.8) · branch: muse/sz-plans
- started / finished (EST, real clock): see JOBS.md J0015
- read-only on the video. No scene, asset or live-branch change.

## 0. Summary (one screen)
ChatGPT's language step fails for one reason above all: **its picture says the opposite of its words.** The narration asks "can you still find the *same* idea?", but the screen sends each language off to its *own* place on a 12-spoke wheel (English ≈ 31° up-right, Spanish ≈ 2°, 29° apart), with each language's own tiny fan there. At phone size those fans are ~24 CSS px, the labels are ~5–6 CSS px, a whole beat (B085) holds still for ~9 s, and two labels are cut by the frame top.

Hadi's 23:07 order gives a better and more honest picture: **after the sphere, pull back to the familiar few (boat, house, boatness), then "look through another dimension".** That is literally what research shows: multilingual models keep the *same* arrangement of meaning directions in every language (language-neutral axes) and set languages apart by an *offset* along separate language-sensitive axes (Chang, Tu & Bergen, EMNLP 2022: language subspaces are near-identical after mean-centering, < 5° rotation; shifting by the language offset makes the model predict tokens in the other language). Anthropic (2025) likewise finds concept features shared across languages.

So the recommended transition ("**Sheets**", §4): the concept space we know becomes one glass sheet, *English*. Turning the camera reveals a new dimension, and behind it parallel sheets — Spanish, French… — each carrying **the same arrows pointing the same way**. Moving from boat to barco is **one step along that new dimension**. That one step is the first use of the text calculator: **translation** (boat + "to Spanish" → barco; the same step from house → casa). Calm: one camera move at a time, ≤ 3 labels on screen, labels at the 34 px cap standard (STANDARDS §6; the 22 px figure in P007's brief was rejected there).

Runtime ≈ 40 s vs 26.9 s today (B083–B086), +13 s, of which ~8 s is the new calculator step that P016 may count as its own beat.

## 1. What was looked at
- ChatGPT cut `review-cut-2e35928.mp4` (= Drive 1J58Q0n5RBjmZ6C7s0Ny1NGmpLBzTovR3 review cut), B078–B086: existing contact sheet `observe/sheet_B078-086.jpg` (3 frames/beat, 640×360) + crops `language-transition/crop_B085m.png`, `crop_B086z.png`. A 2 fps extraction of 520–572 s was queued on the render lock (see blind spots for whether it landed).
- ChatGPT's source `assets-intake/computer/language_space.py` (read as text, not run): 12 languages, `MAP` "Authored projected neighborhoods. Distances are illustrative, not a language metric."
- Narration B079–B087 from the scene JSON (v19 mirror), comment ledger #27–#32.
- Translations: Wiktionary "boat" translation table (en.wiktionary.org/wiki/boat), Cambridge Spanish–English "barco", SpanishDict, WordReference.
- Research: Chang, Tu & Bergen 2022 (https://arxiv.org/pdf/2205.10964); Anthropic, *Tracing the thoughts of a large language model* (2025, https://www.anthropic.com/research/tracing-thoughts-language-model).
- STANDARDS.md §6 (labels 34 px cap target, 27 px floor, contrast ≥ 4.5 / target 7, ≤ 3 words), TOOL-3DLINE.md (generic `space3d` layer, R1–R20), OBS_concept-ladder.md §3–4.

## 2. Findings
| # | time / beat | what is wrong or could be better | evidence | label | severity |
|---|---|---|---|---|---|
| 1 | B083z–B086 (8:59–9:23) | **Picture contradicts narration.** "Same idea" is shown as 12 languages in 12 different directions; English vs Spanish shafts ≈ 29° apart (from `MAP`: English (955,174), Spanish (1072,345), centre (640,360)). The real point (the local fan *shape* repeats) is too small to see. | sheet_B078-086 rows B083–B086; crop_B086z | objective (visual contradicts the spoken claim; Mayer coherence) | high |
| 2 | B083m (≈ 9:00) | Near-empty frame: one thin English shaft and a tiny fan; the four families (B081–082) vanish with no link to what follows. No visual bridge from concepts to languages (comment #32 "barco transition terrible"). | sheet row B083 middle | objective (unmotivated loss of context) | high |
| 3 | B083z, B084a, B086 | 12 language labels + 12 fans at once; "why twelve?" (comment #29) never answered. | sheet rows B083z/B084a/B086 | objective (> 3 labels at once; STANDARDS signalling/coherence) | high |
| 4 | B083–B086 | Labels too small: "English" cap ≈ 17 px at 720p, "boat"/"barco" ascender ≈ 23 px → 5–7 CSS px in portrait. Floor is 27 px, target 34 px. Inner fan rays ≈ 1 px → invisible at phone size. | crop_B085m (3× crop) | objective (STANDARDS §6) | high |
| 5 | B084m–z | "Swahili" and "German" labels cut by the top edge during the zoom. | sheet row B084 | objective (off-frame) | medium |
| 6 | B085 (9:07.4–9:16.4) | ~9 s with nothing moving while the key sentence is spoken; "same direction" never drawn; gold rays thin (#28). | sheet row B085 (3 identical frames) | objective (static > 3 s target; CHATGPT_MATCH #5) | high |
| 7 | B086 | Pull-back to 12 identical mini-fans: richness missing (#30); nothing lights for "follow one meaning from one language to another". | sheet row B086 | standard choice (plan decides) | medium |
| 8 | B084/B085 | The two words are not pulsed on "boat"/"barco"/"both"; no label is anchored to the arrow it names in the wide shots. | sheet B084–B085 | objective (pulse rule; spatial contiguity) | medium |
| 9 | Hadi 22:40 | "The visual transition into language space is still very bad/tough." | Hadi (relayed) | Hadi's flag | high |
| 10 | Hadi 23:07 | Order: sphere → pull back to familiar few → look through another dimension into language space (same directions) → text calculator introduced there, first as translation, one step. | Hadi (relayed) | story-leading (Hadi, already given) | — |

## 3. Context that shapes the design
- **Honest model** (cite on screen? no; cite in plan): same directions in every language + a separate language offset (Chang et al. 2022: middle-layer language subspaces differ by < 5° rotation after centring; shifting by the language mean raised target-language token predictions from 10 % to 47 %). That gives three true, drawable statements: (a) the arrangement repeats; (b) languages sit apart along *other* dimensions; (c) translation ≈ one shared step. Caveat to keep the picture honest: the real "language dimension" is several axes, and translations land *near*, not exactly on, each other — draw a small spread, not a perfect copy.
- **Why not ChatGPT's "same shape, different place" wheel**: it is the same truth seen from the wrong angle (we look *along* the language offset, so every sheet collapses into a different direction on the screen). Turning the camera 90° so the offset becomes depth is exactly Hadi's "look through another dimension".
- **Checked translations of "boat"** (Wiktionary table; Spanish also Cambridge/SpanishDict/WordReference): Spanish **barco** (also bote, barca), French **bateau**, German **Boot**, Portuguese **barco**, Italian **barca**, Mandarin **船** chuán, Japanese **舟/ボート** (fune / bōto), Hindi **नाव** nāv, Arabic **قارب** qārib, Swahili **mashua**, Persian **قایق** qâyeq. "house" → Spanish **casa** (to be re-checked by the IMG-T job against Cambridge before typesetting; common knowledge, not yet sourced here).
- Use at most 4 languages beyond English on screen, one at a time: Spanish (already in narration), French, German, Mandarin 船 (one non-Latin script shows "the name can look completely different"). Persian/Hindi/Arabic optional; each needs a font with that script (IMG-T checks Noto availability).

## 4. Options
### Option S "Sheets" — RECOMMENDED (fits Hadi's 23:07 order; works with or without the sphere)
Handover IN (owned by P006/P016): the sphere pull-back ends on the familiar few — three 3D arrows *boatness*, *house*, *boat* in the concept space, labels at 34 px cap, ≤ 3 labels.

| step | ≈ s | picture (one move at a time, eased, ≤ 3 labels) | narration (existing beat or NEW draft — P016/plan owns final words) |
|---|---|---|---|
| S1 familiar few | 4 | Hold on boat / house / boatness; slow orbit (≤ 6°/s) so it is never static. "boat" plaque on its tip. | B083 first half: "We've been following the idea of a boat." |
| S2 look through | 6 | The space's floor-grid becomes a pale glass **sheet**, small tag "English". Camera yaws ~90° (trapezoid ease, ≤ 4 %/s push): a new dashed axis appears pointing into depth; along it 3–4 parallel sheets fade in one by one (67 ms stagger would be too fast for meaning: use ~0.5 s each), each with faint copies of the same three arrows **pointing the same way**. | B083 second half: "If I change the word you hear, can you still find the same idea?" + NEW (optional): "Let's look through one more dimension, the one that sets languages apart." |
| S3 boat → barco | 7 | Camera glides along the new axis from the English sheet to the Spanish sheet (one move). On the Spanish sheet the boat arrow brightens; plaque "barco" lands at its tip. A short ghost of the English boat arrow rides along so both are visible **parallel**. Pulse "boat" at its word, "barco" at its word (≥ 0.5 s apart). Labels: boat, barco, tag "Spanish" = 3. | B084: "In English, it's boat. In Spanish, it's barco. See where the Spanish example lands." |
| S4 same direction | 7 | Pull back slightly: both arrows side by side, a small arc mark shows ~0° between them; a dashed link joins the two tips, parallel to the language axis. Both pulse on "both". Slow orbit keeps it alive (replaces the 9 s static). | B085: "The name changes. The idea of a vessel that travels on water is still recognizable in both languages." |
| S5 one step = translation (text calculator, first use) | 8 | The dashed link becomes a solid **step arrow** with a small tag "→ Spanish". Copy the step (the house-step device from B063 "Copy the step"): it slides to the house tip and lands on "casa". Labels: house, casa, step tag = 3. | NEW (P016 owns): "That step is a translation. Take the same step from house, and you land on casa." Then P016/ending names the text calculator here. |
| S6 widen | 8 | Camera rises to see the stack of sheets; French **bateau**, German **Boot**, Mandarin **船** light one at a time on their sheets (each plaque fades out as the next arrives: never > 3). Ends on the step arrows → handover. | B086: "That gives us a way to follow one meaning from one language to another. Now try it without either name." |

Handover OUT (to P016 / ending, B087+): the step-arrow is the first calculator operation; next is "try it without either name" (phrase → boatness). If P016 moves the calculator naming later, S5 still stands as "one step" without the word "calculator".

Without the sphere: identical; S1 starts from the flat B079–B082 chart narrowed to its three arrows (one eased fade of the rest, ~1.5 s).

### Option W "Wheel, repaired" (ChatGPT layout made legible) — not recommended
Keep the 12-spoke language wheel, cut to 4 languages, 34 px labels, thicken rays, add the dashed link. Cheaper (2D only), but still shows translations in *different* directions, so finding #1 stays. Fails Hadi's "same directions" and "look through another dimension".

### Option O "One place, many names" (flat) — fallback
No language axis: the boat tip on the globe/flat map, and words from several languages land on (near) the same tip one at a time. Simplest and true to shared concept features, but it drops "another dimension" and gives the calculator step nothing to be (there is no step). Use only if S is cut for runtime.

## 5. What S needs
**Assets (IMG-T, plaques per STANDARDS §6: solid plaque, ≥ 34 px cap at 720p as rendered, ≤ 3 words):** word plaques boat, house, boatness (existing style if they already meet the standard), barco, casa, bateau, Boot, 船; language tags English, Spanish, French, German, Chinese; step tag "→ Spanish". Glass sheet: either a `space3d` plane primitive with alpha (preferred, no asset) or a small tileable PNG for an R11 image plane. No Blender needed.
**Generic player (all already in TOOL-3DLINE.md, nothing new):** R1 keyframed perspective camera (yaw + glide + rise), R3/R4 rays with arrowheads + draw-on, R5 per-point keyframes (step arrow sliding to house), R6 dashed link/axis, R9 anchors for plaques, R11 plane (sheet), R16 trapezoid/standard easing, R17 pulses on arrows, R19 determinism. Possibly one small addition: a "copy" helper is NOT needed — the copied step is just a second arrow with keyframes. So S is blocked only on TOOL-3DLINE T1–T9 landing.
**Voice (cloned, via HQ.json, the pipeline posts):** 0 new takes required for S1–S4/S6 (existing B083–B086 lines fit). Optional S2 line + S5 line = 2 new takes, owned by P016 so all arc takes go in one request.
**Music:** no clean score after ~4:00 (P012). This stretch needs the extended bed.

## 6. Recommended next plans
1. **PLN language-transition S** (fragments b081-085 + b086-090, after P006/P016 placement is settled): execution list per §4 steps with camera keys, ray coordinates (port English concept-space directions from `language_space.py` LAYOUT/TARGET as data; add a language axis orthogonal to the view at S2), sheet spacing, label anchors, pulses (forced-aligned onsets for boat, barco, both, house, casa). Verification list = §7 measures at 1280×720 and 412×915, frame by frame through the camera yaw and glide.
2. **IMG-T job**: 13 plaques above; verify casa + each translation against two dictionaries; font coverage for 船 (and any other non-Latin word chosen).
3. Feed P016: the two optional lines (S2, S5) and the handover point (step arrow = first calculator operation).

## 7. Before / after measures (for the PLAN's effectiveness table)
| metric | method | BEFORE (ChatGPT cut) | target AFTER |
|---|---|---|---|
| angle between the "boat" and "barco" arrows on screen | measure on frame at "both languages" | ≈ 29° (shafts) | ≤ 5° (parallel, with honest small spread) |
| labels visible at once (max over B083–B086) | count per 0.5 s frame | 12–14 | ≤ 3 |
| smallest label cap height at 1280×720 | measure capitals on rendered frames | ≈ 17 px ("English"); words ≈ 23 px ascender | ≥ 34 px (floor 27) |
| longest hold with no motion | frame-diff at 2 fps | ≈ 9 s (B085) | ≤ 3 s |
| labels cut by frame edge | per-frame bbox check | 2 (Swahili, German, B084) | 0 |
| empty/context-free frames (no concept object on screen) | per-frame check | 1 beat-middle (B083m) | 0 |
| visual link concept→language | does an object persist across the boundary? | no (families vanish) | yes (the boat arrow is on screen continuously S1→S6) |
| pulses on named words (boat, barco, both, house, casa) | onset alignment −40…0 ms | 0 | 5, all within spec |

## 8. Blind-spot check
- **Frame-by-frame:** only 3 frames/beat (existing sheet) plus two 3× crops were inspected. A 2 fps pass of 520–572 s was queued behind ~4 other jobs on the render lock; if it has not landed, one-frame pops/splice glitches inside B081–B086 are unchecked here (CHATGPT_MATCH scanned 238–566 s for hard cuts and found only B040).
- **Audio** not listened to in this range (no clean score there anyway, P012).
- **Phone size**: sizes computed (0.322 CSS px per 720p px), not screenshotted on a phone.
- **Translations**: "house → casa" not yet sourced; non-"boat" words chosen are from Wiktionary + Cambridge only (no native speaker).
- **Honesty**: S draws one language axis; the real model uses several language-sensitive axes and only "near" overlap. The plan must keep the small spread and avoid saying "exactly the same".
- Did not design the sphere itself or the post-B087 arc (P006/P016 own them).
