# T2 — Timing guidance for the local-origin grid event (sourced)

Researched 2026-12-24 (web only). Numbers are from the sources listed below. Lines marked **[reasoning]** are my own conclusions and are not sourced.

## Diagnosis of the current event [reasoning]
At present the grid takes about 1.8 s to grow in and starts fading at about 1.2 s, so it begins to leave before it has fully arrived, and it is gone after about 2.6 to 3.0 s. It never holds still on screen. All the sources below agree on three phases: an entrance, a readable **hold** with no motion, then an exit. The current event has no hold at all.

## 1. Minimum time on screen to be noticed and understood
- **Shifting attention takes time.** It takes about 200 ms to launch an eye movement. A centrally cued shift of attention takes about 240 ms. Shifting between streams takes 300 to 500 ms (Carlson et al. 2006). Registering something consciously (the P3b brain response) takes about 300 to 450 ms after it appears.
- **Broadcast lower thirds** (the closest broadcast equivalent to a supporting graphic): hold them long enough to read twice, typically **3 to 5 s** of hold. LIGR gives 4 to 7 s for a name plus role, *not counting* the in and out animations.
- **Captions:** Netflix's minimum is 5/6 s and the DCMP Captioning Key's minimum is 40 frames (about 1.33 s). Those minimums are for text people already expect to read. A spatial grid that viewers have to *find and interpret* needs more time **[reasoning]**.
- **Chart transitions research:** Heer & Robertson tested transitions of 1.25 s and 2 s, held the display for 3 s after the change began, and recommend about **1 s per stage** rather than 0.5 s.
- → **[reasoning]** Aim for a full-strength still hold of at least **2 s**, with a total presence of at least **3.5 to 4 s**, and longer if the sentence runs longer.

## 2. Holding relative to the narration
- **Mayer, temporal contiguity:** people learn more deeply when narration and the matching visual appear *at the same time* rather than one after the other. This held in 8 of 8 tests (effect size d about 1.30) and in 9 of 9 tests in the 2014 update (effect size 1.22). The effect is strongest when the viewer cannot control the pace, which is the case in a film.
- **Eye-tracking of listeners (Cooper 1974, Allopenna 1998):** listeners look at a named object about **200 ms after the word starts**. More than 90% of those looks begin while the word is spoken or within 200 ms after it ends. So the grid must **already be visible at the word's onset**. Displays in this research typically appear at the same time as the speech or about 1 s before it.
- **BBC Subtitle Guidelines (as summarised by secondary sites):** a subtitle should appear no more than 1.5 s before the speech and stay no more than 1.5 s after it. A deliberate pause gap should be at least 1 s, preferably 1.5 s, because shorter gaps look jerky.
- → **[reasoning]** Start the entrance about **0.2 to 0.5 s before** the referring word. Hold the grid **until the sentence or phrase ends**, then add a **settle beat of about 0.5 to 1.0 s** (never more than 1.5 s) before the exit begins. Let the narration set the timing, not a fixed clock.

## 3. Entrance and exit durations for a calm supporting element
- **Material Design 3:** entering elements decelerate, exiting elements accelerate, and exits are shorter. Typical values are 400 to 500 ms in and 200 ms out. Durations run up to 700 to 1000 ms ("extra-long") for large or ambient motion. The larger the area that changes, the longer the duration.
- **NN/g (Laubheimer 2020, via secondary sources):** most UI motion takes 100 to 500 ms, and from 500 ms it starts to feel slow. That rule is for *repeated, user-triggered* interface motion, not for narrated film **[reasoning]**. Entrances are slightly longer than exits (300 ms in, 200 to 250 ms out).
- **NN/g "Animation for Attention and Comprehension" (Harley 2014):** slower transitions are less likely to pull attention and less distracting. A slow fade with no position change distracts less than a slide-in. Fast motion outside the viewer's focus grabs attention.
- **Lower-third practice:** 12 to 18 frames in (0.4 to 0.6 s), 8 to 12 frames out (0.27 to 0.4 s). Another guide gives 10 to 15 frames each way, with the text still while it is being read. Animation should be "brief and boring", for example a 300 to 500 ms fade.
- → **[reasoning]** For a faint grid at 30 fps: grow or fade in over **0.5 to 0.8 s (15 to 24 frames)**, eased out. Fade out over **0.5 to 0.8 s (15 to 24 frames)**, eased in. That is slower than UI exits because the grid is a background element the viewer did not trigger, and NN/g says slower means calmer. The current 1.8 s grow-in is longer than any source suggests.

## 4. A brief flash versus a sustained presence
- **NN/g:** motion that hijacks attention (flashing, blinking) is distracting and can even be a dark pattern. Supporting motion should be quiet.
- **Lower-third practice:** if a graphic leaves before it can be read twice, it is missed.
- **Heer & Robertson:** heavy staging increased errors, so they recommend simple staging of about 2 stages at about 1 s each.
- **Mayer, signaling:** cues help by guiding attention to what matters.
- → **[reasoning]** A single short accent such as the **one ring pulse** is fine *as a cue*, as long as it happens **while the grid holds**. The pulse should last about 0.8 to 1.2 s and be timed to the referring word. The *grid itself* is reference information the viewer uses while listening, so it should stay on screen through the sentence rather than flash. Suggested event: in 0.6 s → hold, with the pulse at the word → hold to sentence end + 0.7 s → out 0.6 s. That usually totals **about 4 to 6 s**.

## Sources
- Mayer & Fiorella (2014), *Principles for reducing extraneous processing… temporal contiguity*, APA PsycNet: https://psycnet.apa.org/record/2015-00153-012
- Mayer & Moreno (2002), *Animation as an Aid to Multimedia Learning*, Educ. Psych. Review: http://ydraw.com/wp-content/uploads/2012/04/Stop-Motion-Aids-Multimedia-Learning.pdf
- Mayer (2008), *Applying the Science of Learning*, American Psychologist: https://courseware.epfl.ch/assets/courseware/v1/2d72fc86ef1f00456f217c7389e65ff8/asset-v1:EPFL+DEMO+2020+type@asset+block/_www.instructionaldesign.institute_uploads_3_1_2_2_31221959_richard_mayer_article_applying_the_science_of_learning.pdf
- Huettig, Rommers & Meyer, *Using the visual world paradigm…* (review; Cooper 1974 figures): https://pure.mpg.de/rest/items/item_539635_3/component/file_539634/content
- Mishra, Olivers & Huettig (200 ms after word onset; saccade programming about 200 ms): https://pure.mpg.de/rest/items/item_1480989/component/file_1480988/content
- Carlson, Hogendoorn & Verstraten (2006), *The speed of visual attention: What time is it?*, J. Vision: https://pdfs.semanticscholar.org/3978/e6e56a76ea875206c652c2c236679f10aff0.pdf
- Heer & Robertson (2007), *Animated Transitions in Statistical Data Graphics*, IEEE TVCG: https://www.ida.liu.se/~732A98/info/5/04376146.pdf
- Google, *Material Design 3: Easing and duration*: https://m3.material.io/styles/motion/easing-and-duration
- NN/g (Harley 2014; Laubheimer 2020), quoted in MIT 6.S063 lecture *Animation & Feedback*: https://designftw.mit.edu/lectures/animation/ and summarised at https://www.fernandoux.com/en/wiki/techniques/functional-animation-principles/ (the NN/g originals were not fetched directly)
- LIGR, *Lower Thirds Explained*: https://www.ligrsystems.com/blog/lower-thirds-explained
- ToolBrigade, *Lower Thirds That Stay Readable*: https://toolbrigade.com/guides/lower-thirds-that-stay-readable/
- Lower-thirds frame budget (practitioner skill doc): https://skills.yangsir.net/en/skill/gh-lower-thirds
- BBC / Netflix / DCMP caption timing (secondary summaries of BBC Subtitle Guidelines v1.2.5): https://www.captioncraft.studio/guides/subtitle-guidelines and https://www.markstudios.com/tools/caption-checker

Caveat: the BBC and NN/g figures come from secondary summaries, not the original pages. The lower-third numbers are practitioner conventions, not experiments. No source gives a measured duration for this kind of "reference grid" element, so the recommended numbers in the → lines are my own synthesis.
