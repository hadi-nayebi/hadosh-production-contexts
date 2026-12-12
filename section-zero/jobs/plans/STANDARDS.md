# Section Zero: STANDARDS for planning (v1.1)

Sourced numbers a professional explainer or motion-graphics team would use. Each rule is written as: **rule → number(s) → source → how to apply here**.
Sources were found by web search on 2026-12-10. Where a primary page was not fetched, the citation names the secondary page that quotes it. Anything without a source is marked **unsourced — practice**.
Video facts used below: the cut is 1280×720 at 30 fps, and the player renders without motion blur. Hadi reviews on a phone (412×915 portrait) and on landscape full screen.

---

## 1. Pulses and cues (signalling)

Load: `plans/knowledge/SYNC.md` (condensed rules per event type + sync-census method; learning loop topic 4, 2026-12-11).

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Sound/picture timing: detectable when sound **leads** picture by more than +45 ms or **lags** by more than −125 ms. Acceptable limits are +90 / −185 ms. Producer zone: +25 / −100 ms. | +45 / −125 ms (detect); +90 / −185 ms (accept) | ITU-R BT.1359-1 (1998), *Relative timing of sound and vision for broadcasting*, https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.1359-1-199811-I!!PDF-E.pdf | The pulse peak must land 0 to 40 ms **before** the stressed-syllable onset. The picture must never trail the sound by more than 45 ms. That keeps the JSON rule of −40..0 ms. Take onsets from the placed clean voice clip and refine them to the waveform onset. |
| Impact SFX (the shutter) vs its flash: a predictable impact is caught sooner than speech — audio-lead detected at 75 ms, audio-lag at 188 ms. | **click within ±33 ms (±1 frame) of the flash; audio-lead ≤75 ms** | Dixon & Spitz (1980), *Perception* 9(6), 719–721, https://psycnet.apa.org/record/1981-31739-001 | **Measured here:** B033 click 10 ms before the flash (221.280 vs 221.290) — inside, with margin. Full rules: `plans/knowledge/SYNC.md`. |
| Signalling (cueing) helps learning. | Retention g+ = 0.53 [0.42, 0.64]; transfer g+ = 0.33 [0.22, 0.43]; 103 studies, N = 12,201; cognitive load reduced | Schneider, Beege, Nebel & Rey (2018), *Educational Research Review* 23, 1–24, doi 10.1016/j.edurev.2017.11.001 (abstract quoted at https://www.scribd.com/document/505402442/1-s2-0-S1747938X17300581-main) | Cue only what the narration is talking about at that moment: one pulse per mention of an on-screen object. |
| Signalling principle (Mayer): highlight the essential material. | d = 0.46 (18 of 20 tests, 2017); 0.69 (16 tests, 2021 ed.) | Mayer (2017), *J. Computer Assisted Learning* 33, 403–423, https://onlinelibrary.wiley.com/doi/10.1111/jcal.12197?cookieSet=1 ; 2021 figures via https://www.coursebox.ai/blog/mayers-cognitive-theory-of-multimedia-learning | Same rule as the row above. |
| Coherence: leave out extraneous material. | d = 0.70 (12 of 12 tests, 2017); 0.86 (2021) | Mayer 2017 (same link) | No decorative glints, no unmotivated motion, no SFX beyond the shutter. |
| Pulse shape (+10 % scale, 0.15 s attack, 0.20 s release, ≥0.5 s apart, no colour change) | — | **unsourced — practice** (Hadi's rule in story.rules) | Keep the rule as it is. The 0.5 s spacing is consistent with a 5/6 s minimum time on screen (§6), but it is not derived from it. |

## 2. Narration pacing and pauses

Load: `plans/knowledge/PACING.md` (condensed rules + gap-census method; learning loop topic 1, 2026-12-11).

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Speaking rate in educational video | Mean 156 wpm (range 48–254, sd 31). Engagement rose with rate, but for 6–12 min videos the 145–165 wpm band dipped. | Guo, Kim & Rubin (2014), ACM L@S, https://up.csail.mit.edu/other-pubs/las2014-pguo-engagement.pdf?utm_source | The voice is Hadi's cloned voice, so never time-stretch it. Judge pace by running rate. |
| Running rate of narration over film time (pauses included) | ≤140 wpm narration; "optimum about 100 words per minute of film"; narration fills about 2/3 of film time | Verhagen (1994) review citing Dwyer (1978), https://ris.utwente.nl/ws/portalfiles/portal/194533146/Verhagen1994functions.pdf | **Measured here:** Doc narration divided by beat duration has a median of **171 wpm** (range 67–221, n = 105 beats; my calculation from the scene JSON). Gap census 2026-12-11 (`speech.py`, live wt): 128 gaps, median 1.10 s, 47 (37%) > 1.2 s; narration density **82%** (654.5 s speech / 800.4 s film) vs ~2/3 reference. That is dense, so leave silence where the picture must land. Do not shorten pauses that already exist; tighten untagged gaps > 1.2 s to 0.8–1.0 s (P105/P127/P129). Full rules: `plans/knowledge/PACING.md`. |
| Engagement drops after about 6 min | Median engagement ≤6 min, regardless of video length | Guo et al. 2014 (same link) | Units should feel like chapters of 6 min or less, with a clear audible and visual boundary between them. |
| Pause length that sounds most natural | 0.6 s within a sentence; 0.6 or 1.2 s between sentences. Rated naturalness falls outside that range. | *How Pause Duration Influences Impressions of English Speech*, Frontiers in Psychology (2022), https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2022.778018/full | Sentence gap 0.6–1.2 s. Use about 1.2 s after a key idea is named, while its visual lands. |
| Narration pauses are longer than news reading | +486 ms between sentences and +206 ms within sentences, compared with neutral reading | ICPhS 2019, *Prosodic characteristics of Japanese newscaster speech*, https://assta.org/proceedings/ICPhS2019/papers/ICPhS_3442.pdf | Supports the longer narrative gaps in the row above. |
| Segmenting: break the lesson into meaningful segments with a pause between them. Works for system-paced video too. | 56 studies, 88 comparisons, small-to-medium effects on retention and transfer, lower load; confirmed for system-paced. Reference dose: 5–7 segments per example with **2 s** pauses (Spanjers et al.). Pauses of about 1–2 s helped a little (Spanjers 2012). | Rey et al. (2019), *Educational Psychology Review* 31, 389–419, https://maria-wirzberger.de/wp-content/uploads/2019/01/Rey2019_Article_AMeta-analysisOfTheSegmentingE.pdf ; doses via https://wiki.learningdesignalliance.org/principles/segmenting/ and https://github.com/nikbearbrown/brutalist.art/blob/HEAD/skills/make/duration-planner/reference/duration-evidence.md | At a unit or section transition, hold **1.5–2 s** of no new narration while the music carries (or the camera settles). Cut only at conceptual breaks, never in the middle of a step. |
| Mayer segmenting / pre-training | Segmenting d = 0.70; pre-training d = 0.46 (2017) | Mayer 2017 (link in §1) | Name and show each object (boat, number) before it is used in an operation. The 1D stickers do this before the 2D lift. |

## 3. Cognitive load

Load: `plans/knowledge/DENSITY.md` (condensed rules + event-census method; learning loop topic 2, 2026-12-11).
Load: `plans/knowledge/CLUTTER.md` (condensed rules + frame-elements census method; learning loop topic 3, 2026-12-11) — check ≤4 items at a glance, ≤8 chunks and ≤6 labels per frame, ≥1 cap-height label spacing.

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Working-memory capacity | About **4 ± 1 chunks** (3–5) | Cowan (2001), *Behavioral and Brain Sciences* 24, 87–114, https://clcs-sustech.github.io/course/cse5026/2026/readings/Cowan.2001.the-magical-number-4-in-short-term-memory.pdf | At most 3–4 new, separately meaningful elements on screen per idea. Group the rest (e.g. a row of boats = one chunk). |
| New animated events at once | **≤3–4 new elements per beat; ≥0.5 s between attention-demanding events (≤2/s); one pulse per onset, never two at once** | Cowan 2001 (row above); visual STM <4 items, Wolfe (2006), *Visual Cognition* 14, 749–780; attentional blink 200–500 ms, Raymond et al. (1992), Dux & Marois (2009) | Per beat: one primary event (entry, move or pulse) at any moment, ≥0.5 s from the next. Secondary motion (follow-through) is allowed if it is not new information. **Measured here:** B001–B045 census 2026-12-11 (`plans/knowledge/obs/events_census.py`): median 1 event/beat, but B031 12 events in 2.77 s and B041 13 in 4.17 s — both over the cap (P143). Full rules: `plans/knowledge/DENSITY.md`. |
| Elements in one frame (total, not just new) | **≤4 items at a glance; ≤8 chunks per frame; ≤6 labels; ≥1 cap-height clear space between adjacent labels** | Subitizing ≤4 (Trick & Pylyshyn 1994, 40–100 ms/item vs counting 250–350 ms/item); tracking ≤4–5 moving objects (Pylyshyn & Storm 1988); crowding critical spacing ≈0.5× eccentricity (Bouma 1970; Whitney & Levi 2011); feature congestion = local colour/luminance/orientation variance (Rosenholtz et al. 2007) | Per frame: count distinct meaningful items, grouping identical/repeated items as one chunk (a fleet, a rack of cards = 1). **Measured here:** B001–B039 census 2026-12-11 (`plans/knowledge/obs/frame_elements_census.py`): median 5 elements/frame, max 18 at B031 (15 labels) — over the cap (P143). Full rules: `plans/knowledge/CLUTTER.md`. |
| Temporal contiguity: narration and the matching graphic together | d = 1.30 (8 of 8 tests) | Mayer 2017 | A visual appears or changes within the same spoken phrase that names it. Pulses use the ITU window (§1). Entries should start at least 0.2 s before the word, so the object is settled when named (Material entry 225 ms, §4). |
| Spatial contiguity: labels next to their object | d = 0.79 (Mayer 2017); g = 0.63 [0.55, 0.71], k = 58 (Schroeder & Cenkci 2018) | Mayer 2017; Schroeder & Cenkci via https://github.com/kimkimsh/easy_speak/blob/HEAD/docs/background/06-presentations-and-multimedia.md | Number labels sit on or touching their boat and move with it (one shared transform). No legend boxes. |
| Redundancy: don't print the narration on screen | d = 0.87 (2017); 0.10 in 2021, effect mainly for fast-paced lessons; shrinks when text is short | Mayer 2017; 2021 via coursebox link (§1) | On-screen words only as short labels or keywords (1–3 words), never full narration sentences. Review captions are proxy-only, never in the final. |

## 4. Motion (animation)

Load: `plans/knowledge/MOTION.md` (condensed motion rules + motion-census method; learning loop topic 5, 2026-12-11).

| Rule | Number | Source | Apply here (at 30 fps) |
|---|---|---|---|
| UI-scale durations | Enter 225 ms, exit 195 ms, standard 300 ms, full screen up to 375 ms; "transitions that exceed 400ms may feel too slow"; tablet +30 % | Material Design 1, *Duration & easing* (copy at https://www.getbook.com/en/book/material-design-1/motion/duration-easing ; movement page https://m1.material.io/motion/movement.html) | Label or sticker pop-in: about 7 frames (225 ms). Small on-screen move: 9–12 frames. This is a big 16:9 frame watched like a tablet, so +30 % gives about 290 ms enter and 390 ms move. |
| M3 duration tokens | short 50–200, medium 250–400, long 450–600, extra-long 700–1000 ms. Longer distance or larger area means a longer duration. | Material Design 3 tokens (quoted at https://github.com/cgallic/design-os/blob/HEAD/design_os/canon/motion-design.md) | Large prop travel across the table: 450–600 ms. Whole-scene changes: 700–1000 ms. Camera moves follow §5 instead. |
| Easing | Standard (move) cubic-bezier(0.4,0,0.2,1); decelerate (enter) (0,0,0.2,1); accelerate (exit) (0.4,0,1,1). M3 standard (0.2,0,0,1), emphasized-decelerate (0.05,0.7,0.1,1). | Material Design 1 and 3 (same links) | Entries ease out, exits ease in, on-screen moves ease in-out. **Never linear** except for continuous mechanical motion. |
| Slow in / slow out, arcs, follow-through and overlapping action, anticipation | — (qualitative) | Thomas & Johnston (1981), *The Illusion of Life: Disney Animation*; summary https://en.wikipedia.org/wiki/12_basic_principles_of_animation | One continuous eased path per move (no per-axis stop-start). Organic objects travel on arcs; mechanical parts move straight. Bounce settle = 1–2 decaying overshoots (Hadi-approved for words). A small anticipation only on big deliberate moves. |
| Stagger between grouped items | 30–60 ms; or 50 / 75 / 100 ms (subtle / balanced / dramatic) | Secondary only: https://github.com/nemolabsdev/conversion-craft/blob/HEAD/curriculum/research/motion-performance.md ; https://github.com/usrbinkat/presentations/blob/HEAD/docs/CSS.md → treat as **practice** | Rows of boats or labels: about 2 frames (67 ms) stagger. |
| Hold after a move before the next event on the same object | ≥ 5/6 s (borrowed from the minimum time on screen, §6) | **unsourced — practice** (borrowed from Netflix's minimum duration) | An object must be at rest for at least 25 frames before it is pulsed or moved again. That fits the existing rule "no pulse on a moving or entering object". |
| Thin lines moving at non-integer px/frame flicker (sub-pixel interpolation); critical speeds judder | Use integer px/frame for thin type or lines | Rick Gerard, *Avoiding Judder in Motion Graphics*, Adobe Community, https://community.adobe.com/questions-529/avoiding-judder-in-motion-graphics-by-rick-gerard-36294 | Labels that slide linearly: pick a speed of whole pixels per frame, or ease so that the critical speed is crossed quickly. |

## 5. Camera moves

Load: `plans/knowledge/MOTION.md` (condensed motion rules + motion-census method; learning loop topic 5, 2026-12-11).

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Pan speed to avoid judder | No faster than **one image width per 7 s** (24 fps, 180° shutter); higher fps judders less | RED, *Panning Speed Best Practices*, https://www.reddigitalcinema.com/red-101/camera-panning-speed | At 1280 px and 30 fps: peak ≤ 1280/7/30 ≈ **6 px/frame** (about 0.5 % of width per frame). Our renders have **no motion blur**, so treat this as a hard ceiling at the **peak** of the ease, not the average. |
| Avoid the "6–15 discrete images crossing the frame" zone | 24/30p: 10–20 s per frame width, or a fast whip | DV Info Net forum, practitioner advice (secondary), https://www.dvinfo.net/forum/archive/index.php/t-476074.html → **practice** | Slow lifts or tilts are fine. Never use a mid-speed sweep. |
| Push-in / zoom on a still | Ease in and out; scale change ≤ 20 % per 5 s | Secondary: https://renderweld.com/docs/mcp/skills (cites Bowen, *Grammar of the Shot*) → **practice** | **Slow push-in on a still only: ≤ 4 %/s scale change at peak. A dolly-zoom push is different — house reference B009 (Hadi-locked, measured 2026-12-11, `plans/knowledge/obs/motion_census.py`): 2.40 s, scale +62.7%, peak 47.7 %/s, peak translation 6.03 px/frame. The old "B009-style push ≤ 4 %/s" wording was wrong for the locked push and is corrected here.** The B021 lift: ease both ends; peak screen-space speed ≤ 6 px/frame for detailed areas. |
| Hold before and after a camera move | ≥ 1 s settled before the next narration-driven event | **unsourced — practice** | Start a move only when the frame is at rest. After it lands, wait at least 25–30 frames before pulses. |
| One camera per shot | Every prop on a surface shares the surface transform | Hadi's rule (AGENTS.md); **practice** in any 3D/compositing pipeline | Never move a prop and the camera separately for the same shot. |

## 6. On-screen text and legibility (v1.1: rewritten for phone portrait)
Load: `plans/knowledge/LEGIBILITY.md` (condensed rules + legibility-census method; learning loop topic 6, 2026-12-11) — caption speed ≤17 CPS target / 20 CPS cap, ≥0.83 s on screen, labels ≤3 words / ≤20 chars; size + contrast rows below are the house rules it adopts unchanged.

**Viewing case that sets the numbers.** Hadi watches on a 412×915 CSS px phone held in portrait. The 16:9 video fills the width, so it is only **232 px tall** (412 × 720/1280). One 720p pixel = **0.322 CSS px**. Landscape full screen (915 CSS px wide) is 2.2× larger, so any label that passes in portrait passes in landscape. Measured at v18 (observe/VERIFY_v17_v18.md): axis labels ≈ 5 CSS px tall in portrait (cap ≈ 16–22 px at 720p), contrast 4.72–4.90:1 (Size 5.53).

**Derivation of the size floor** (cap height = height of a capital such as "H", measured on the 1280×720 frame):
| step | number | source |
|---|---|---|
| Minimum legible capital height | **16 arcmin**; 20–22 arcmin preferred for reading | ANSI/HFES 100-2007 and ISO 9241-303:2011 (Table 1 of *Analysis of real-world visual ergonomics at the visual display unit*, Ophthalmic Physiol Opt (Wiley), https://onlinelibrary.wiley.com/doi/10.1111/opo.13170 ; ANSI text "at least 16 arc minutes … increased to at least 20 to 22 arc minutes for readability", excerpt at https://conversecountywy.gov/DocumentCenter/View/1257/Appendix-B---ANSI_HFES-100-2007--Furniture-Sections-PDF ; "capital letter height" wording at https://www.ocufuse.com/tools/text-size) |
| Phone viewing distance | 32.2 cm mean for web viewing (36.2 cm for text messages; range 17.5–60) | Bababekova et al. (2011), *Optom Vis Sci* 88(7):795–7, https://pubmed.ncbi.nlm.nih.gov/21499163/ |
| CSS px size on a 412-wide phone | ≈ 0.173 mm (a 6.7″ 19.5:9 screen is 71.3 mm wide ÷ 412) | **calculation**, device class assumed (412×915 CSS) |
| 16′ at 32.2 cm | 1.50 mm = 8.7 CSS px = **27 px at 720p** | calculation: h = 2·d·tan(θ/2) |
| 20′ at 32.2 cm | 1.87 mm = 10.8 CSS px = **34 px at 720p** (at 36.2 cm still 17.9′ > 16′) | calculation |
| Apple minimum text size | 11 pt on iOS (default 17 pt). As cap height (Noto Sans cap = 0.714 em): 7.9 CSS px = 24 px at 720p. 11 px *cap* = 34 px at 720p | Apple HIG Typography, https://developer.apple.com/design/human-interface-guidelines/typography#Supporting-Dynamic-Type ; "at least 11 points … legible at a typical viewing distance without zooming", https://developer.apple.com/design/tips/ |
| Cross-check with subtitles | BBC: subtitle line height 7–8 % of frame height (16:9) = 50–58 px at 720p, i.e. a cap of about 35–40 px. A 34 px label cap is about subtitle size | BBC Subtitle Guidelines (quoted at https://typographyedit.com/tools/video-font-size-calculator) |
| **Rejected alternative: 22 px** | observe/DEFECTS_B001-035.md #3 proposed cap ≥ 22 px at 1280×720 (3 % of frame height). It was derived for a *landscape* phone (390 px tall video) and treated portrait as a preview. Hadi's live player is used in portrait too (412×915, his layout rule: portrait = controls below the video; all live checks are run there), so the binding (smallest) view is the **232 px tall** video: 22 px × 0.322 = **7.1 CSS px ≈ 13′ at 32.2 cm**, below the 16′ ANSI/HFES/ISO minimum and below Apple's 11 pt (7.9 CSS px cap). Rejected. (That observation also measured *x-height* 13–16 px; the rule here is cap height.) | calculation from the rows above |
| No user scaling | WCAG 1.4.4 Resize Text exempts captions and images of text. Burned-in video labels are images of text, so nothing can enlarge them for the viewer, and the floor must hold in the smallest view (portrait) as rendered | W3C WCAG 2.2 SC 1.4.4 / 1.4.5 |

**Rules**
| Rule | Number | Source | Apply here |
|---|---|---|---|
| **Label size (cap height at 1280×720): THE ONE NUMBER = 34 px** | **Target ≥ 34 px** (⇒ ≥ 11 CSS px in phone portrait ≈ 20′ at 32 cm). **Hard floor 27 px** (⇒ 8.7 CSS px ≈ 16′). Below 27 = FAIL; 27–33 = WARN (allowed only where layout measurably cannot fit 34, with the reason written in the plan); ≥ 34 = PASS. Lower-case x-height follows from the font (Noto Sans Bold x ≈ 0.75 cap ≈ 25 px). | ANSI/HFES 100-2007, ISO 9241-303, Bababekova 2011, Apple HIG (table above) | Measure on a 1280×720 PNG of the frame as rendered (asset size × node scale × camera scale), on the capital of each label. Chips, plaques, axis labels and coordinate tags all count. If a bigger label collides, re-lay out (move along its leader, longer leaders, or one eased camera push ≤ 4 %/s, §5). Never shrink below the floor. |
| **Text contrast** | **Floor 4.5:1** (AA 1.4.3, not rounded: 4.49 fails). **Target ≥ 7:1** (AAA 1.4.6) for every label drawn over imagery. | W3C WCAG 2.2 SC 1.4.3 / 1.4.6 (quoted at https://www.equalweb.com/academy/standards/criterion-1-4-3.html and https://www.frontendhelpers.com/wcag-colour-contrast-guide) | Reach 7:1 with a **solid plaque/backing** behind the text (opaque fill, alpha ≥ 0.9, padding ≥ 0.35 cap on each side), with dark ink on cream or light ink on dark. Do not rely on text colour alone over a photo or render. With a solid plaque the ratio is text vs plaque, so grades, dims and the scene behind cannot pull it under. Measured value = text ink (darkest 3 %) vs plaque median, on every readable frame (VERIFY method). **Exception, labels written on the tray (axis/area names; Hadi 2026-12-11 02:27): no plaque ever; dark ink lying on the tray plane (homography + depth elongation, MUTCD §3B.20), contrast = ink median vs tray median ≥ 4.5:1 (J0065 measured 5.98–6.99).** |
| Plaque vs scene | Plaque edge ≥ **3:1** against the pixels around it, or a ≥ 2 px darker rim/shadow | WCAG 2.2 SC 1.4.11 (non-text contrast) | The plaque reads as an object, in line with the sticker/chip material stage (§8). |
| Non-text contrast (graphics needed to understand) | **3:1** against adjacent colours | WCAG 2.2 SC 1.4.11 | Axis lines, arrows, boat outlines, grid lines and guides: ≥ 3:1 against their background. |
| Text over images | Automated tools miss images, gradients and overlays, so measure by hand. Fix with a solid or semi-opaque backing, a reserved zone, or an outline or shadow. | https://www.equalweb.com/academy/standards/criterion-1-4-3.html ; https://sosyally.com/academy/on-screen-text-readability-vertical-video/ | Solid plaque first (rule above). Never lower text opacity to "soften" a label. |
| **Caption reading speed + label words** | **≤17 CPS target / 20 CPS hard cap** (Netflix adult 20, children's 17; BBC 160–180 wpm ≈ 14–16 CPS; DCMP educational 130–160 wpm); cue **≥0.83 s** (Netflix 5/6 s) and ≤7 s; **≤42 chars/line, ≤25 in 9:16**, ≤2 lines; labels **≤3 words, ≤20 chars**, on screen **≥0.83 s** | Netflix TTSG (English USA); BBC Subtitle Guidelines v1.2.5; DCMP Captioning Key | **Measured here:** B001–B040 census 2026-12-11 (`plans/knowledge/obs/legibility_census.py`): median **17.1 CPS**; over cap B015 21.9, B005 21.0; labels max 3 words / 19 chars, shortest persistence 2.77 s (B031 chips). Review captions 3.3% of frame height = 30 px at 412×915, worst-case contrast 4.7:1 (Hadi-set auxiliary, removed in final — the 34 px label rule does not apply to them). Full rules: `plans/knowledge/LEGIBILITY.md`. |
| Reading time | Max 20 chars/s (adult), 17 (children's); min **5/6 s** (20 frames at 24 fps, 25 at 30 fps), max 7 s on screen | Netflix Timed Text Style Guide via https://www.closedcaptioncreator.com/blog/articles/how-to-conform-closed-captioning-for-netflix.html | Label hold ≥ max(0.83 s, chars ÷ 17). For example, "LANGUAGE MODELS" (15 chars) needs ≥ 0.9 s fully legible. |
| Words-based reading rate | 160–180 wpm; ≈ 0.3 s per word minimum | BBC Subtitle Guidelines (via https://sosyally.com/academy/on-screen-text-readability-vertical-video/) | Plaques and cards: ≥ 0.3 s per word on top of the 0.83 s floor. |
| **Safe area (where a label may sit)** | Graphics (title) safe = **5 % in from every edge**: at 1280×720 keep every label box inside x 64–1216, y 36–684. Plus keep labels out of the **bottom 12 % (y > 634)** while narration captions show: review captions and platform captions/controls cover the bottom 8–12 %. | EBU R 95 v1.1 (2017) note 5, https://tech.ebu.ch/docs/r/r095.pdf ; caption/controls band: https://www.ligrsystems.com/blog/lower-thirds-explained | JSON audit checks each projected label box per sample (15/s) against both limits. J0213/P141: B079 "concept space" and "material cost" were cut by the top edge, and B082b "things people make" sat under the caption box (phone check 07:17–07:29). |
| **Frame coverage** | Every frame shows an opaque full-frame background owned by the current stretch; no earlier scene shows through any fade | Objective defect (leaks P135 at 514.3, J0220 B046–B050) | Visibility timeline (`J0202 vis.py`) + first 2 s of each stretch rendered with slates dropped. |
| Legibility over time | No unmotivated dims or fades of labels | Hadi's rule (B030 axis labels) + WCAG thresholds above | Audit contrast **and** size on every frame where the label is meant to be read, at 1280×720 and on a 412×915 portrait screenshot. |


## 7. Audio

| Rule | Number | Source | Apply here |
|---|---|---|---|
| YouTube playback normalisation | **−14 LUFS** integrated (turns loud uploads down, never up); deliver TP ≤ **−1 dBTP** | YouTube publishes no number. Measured from player data by Mark Studios, https://www.markstudios.com/tools/lufs-meter ; DaVinci Resolve manual quoted at https://umbrellacreators.com/blog/how-to-normalize-audio-for-youtube | Final mix at −14 LUFS ±1 LU, true peak ≤ −1 dBTP (aim for −1.5 dBTP to survive AAC). |
| Broadcast reference | −23.0 LUFS ±0.5 LU; max true peak −1 dBTP; meter per ITU-R BS.1770 + EBU Tech 3341; measured on the whole programme | EBU R 128 (2014 / 2023), https://tech.ebu.ch/docs/r/r128-2014.pdf ; https://tech.ebu.ch/docs/r/r128.pdf | Measure with a BS.1770 gated meter (ffmpeg ebur128/loudnorm is compliant). |
| Speech-heavy loudness range | News or talk about 4–8 LU LRA | Secondary: https://audioscene.org/article/adhering-to-ebu-r128-practical-tips-for-broadcast-engineers-and-sound-mixers/ → **practice** | Narration-led explainer: LRA ≤ 8 LU. |
| Music under commentary (ducked) | **≥ 10 LU** commentary-over-music (non-experts preferred about 4 LU more); ≥ 15 LU over ambience; German broadcasters ≥ 7 LU | Torcoli et al. (2019), JAES 67(12), 1003–1011, doi 10.17743/jaes.2019.0052, https://cris.fau.de/publications/234640600/ | Ducked music sits 10–14 LU under the voice (short-term loudness), towards 14 LU because the audience is non-expert. **Measured here:** ducked gap **29.3 dB** (music_census.py 2026-12-11: static gap 23.3 dB + duck −6 dB) — far above the band, past the 20 dB AAA stretch target; music inaudible under narration, breathes only in pauses. **Hadi approved this mix live 2026-12-11 06:39 by ear — recorded deviation, NOT a breach; no job to change it.** Judge the TOTAL gap, never duck depth alone. Full rules: `plans/knowledge/MUSIC.md`. |
| Bar-line edits (extend / cut / loop the score) | Every edit on a **downbeat**; loops whole phrases of **4, 8 or 16 bars**; bar = 240 ÷ BPM s; click-hiding crossfade **10–50 ms**, musical loop seam **1–2 beats** equal-power; keep the real ending on the final downbeat, no fade-out unless Hadi asks | StockSounds https://stocksounds.io/guides/how-to-edit-music-to-fit-your-video/ ; SoundMe https://www.soundme.net/guides/how-to-loop-music-for-a-video ; SkillVeris https://www.skillveris.com/blog/scoring-music-to-video-cue-points | Edits are GENERATED by `tools/music_fill.py` — never hand-edit. **Measured here:** 3/3 edits on bar lines (music_census.py 2026-12-11; 68 BPM, bar 3.5297 s, grid fit offset IQR −10.0..+3.6 ms); score's own outro closes on its downbeat after the last line (BA-B039). |
| Accessibility ceiling for background under speech | Background ≥ **20 dB** below speech (AAA, audio-only content) | W3C WCAG SC 1.4.7, https://w3c.github.io/wcag/understanding/low-or-no-background-audio.html | 20 dB is the stretch target for dense teaching passages. |
| Ducker timing | Attack 20–50 ms; release 300–600 ms; avoid pumping | Secondary: https://tunaryinstruments.com/guides/mixing-music-under-dialogue/ ; Resolve ducker 150 ms hold, 750 ms release (quoted at https://github.com/lucasavila00/aula/issues/801) → **practice** | Duck ramps: about 40 ms down (with lookahead so the first syllable is clean), release about 500–750 ms. Hold through gaps < 1 s. |
| SFX | Use sparingly; coherence principle (d = 0.70) | Mayer 2017; Hadi's rule | Only the camera shutter at B033 and B040. |

## 8. Visual consistency (material, light, colour)

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Consistent light direction, shadow softness and colour temperature across props in one shot | — | **unsourced — practice** (compositing standard) | One key-light direction per scene. Sticker shadows match the table plate's light. Each Blender render reuses the scene's light rig. |
| Material stage matches unit | — | Hadi's story rule (MATERIAL_PROGRESSION.md) | 1D = thick die-cut stickers; 2D = 3D objects; 3D = refined or glass-like. Never mix stages within one shot except during the transition itself. |
| Value (lightness) contrast carries figure/ground more than hue | Graphics ≥ 3:1 luminance contrast | WCAG 1.4.11 (number); the value-over-hue principle is **practice** | Check each key object in greyscale: it must separate from its background without colour. |
| Grade continuity at splices | No brightness step between adjacent frames unless the cut motivates it | **unsourced — practice** (Hadi's never-copy rule) | Grade keys in JSON ramp over ≥ 0.5 s or sit on a cut. Check mean luma frame to frame at every splice. |

## 9. Explaining attention + end screens / cards

Load: `plans/knowledge/ATTENTION.md` (condensed rules + attention-census method; HQ-asked topic, 2026-12-11) — one idea per beat (1–2 narration sentences, flag ≥4), one head + one layer + ≤8 tokens per attention view, weights sum to 1 per row, one visible change per pass; end screen last 5–20 s (target 15 s), 2 elements, clean plate, voice through the first 10 s; cards ≤5 hard / ≤2 target, fire within 5 s of the spoken mention, never in the hook, mid-payoff or final 20 s; callback card fires at the Attention beat when the 2017 paper is named.

| Rule | Number | Source | Apply here |
|---|---|---|---|
| One idea per beat | 1–2 narration sentences / beat; ≥4 flagged for a split review | Mayer (2020) segmenting, 10/10 comparisons; Guo et al. (2014) edX median engagement ≤6 min | Count sentences in `written.narration` (attention_census.py). Film: median 2, max 5 (B032); B009 multi-idea (3 sentences + 6 new labels, approved — informational). |
| Attention view | 1 head + 1 layer per view; ≤8 tokens; one query row at a time; row weights sum to 1.00 | Vaswani et al. (2017) softmax rows sum to 1; heat-map practice (one head/layer at a time) | Full n×n matrix or all heads at once = breach (CLUTTER ≤8 chunks agrees). |
| End screen | Last 5–20 s (target 15 s); 2 elements (1 specific next video + subscribe); clean plate; voice through first 10 s | YouTube Help (5–20 s, ≤4 elements, ≥25 s video); practice (2 elements, 15 s sweet spot) | No end-screen zone exists in the live JSON yet — PLAN target for the ending beats (ARC-16..19). |
| Cards | ≤5 hard, ≤2 target; teaser ~5 s; fire within 5 s of the spoken mention; never in hook, mid-payoff or final 20 s | YouTube Help (≤5 cards); practice (within 5 s of mention, 1–2 per video) | Callback card fires at the Attention beat when the paper is named; B007 (23.9 s) is the setup and stays uncarded. |

## 10. Transitions and holds at scene changes

Load: `plans/knowledge/TRANSITIONS.md` (condensed rules + transitions-census method; learning topic 8, 2026-12-11) — hard cut is the default (cut on motion / 1–2 frames before the blink, Murch); dissolve 0.5–2 s standard, <0.33 s presented as a dissolve reads as a mistake (a sub-0.33 s ramp is a pop-in, i.e. a cut); fade to/from black 1–2 s, structural only, never mid-scene; beat 2–10 s target, >10 s flag unless it has an internal camera/visual change; ≥0.5 s without a new event on at least one side of a boundary, both sides <0.5 s = flag; J-cut audio ~2 s before the picture.

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Cut vs dissolve | Hard cut default; dissolve only for time passage or comparison | Murch (2001) Rule of Six; Smith & Henderson (2008) edit blindness | Film: 36 hard cuts / 2 dissolves of 38 boundaries, both in-band — no breach. |
| Dissolve duration | 0.5–2 s standard; 1.5–3 s memory/emotion; >3 s once per film; <0.33 s as a dissolve = mistake | Practice guides (12–48 frames @24 fps; <8 frames = mistake) | Opacity ramps (transitions_census.py): 56 in-band, 120 pop-like <0.33 s (pop-ins, not dissolves). |
| Fade to black | 1–2 s, unit/act break only | Practice (fade = structural punctuation) | No fade to black in live B001–B039 — decide at the arc, do not add one now. |
| Beat duration | 2–10 s target; >10 s flag without an internal camera/visual change | ASL context: Cutting 4.3 s / Follows ~4.7 s modern median; one beat = one idea here | Film median 7.47 s; >10 s: B035 13.10 s, B027 12.33 s, B032 11.23 s, B030 10.42 s — check each for an internal change. |
| Hold at a scene change | ≥0.5 s event-free on at least one side of the boundary; both <0.5 s = flag | DENSITY ≥0.5 s spacing, applied across the boundary | Cue-based (B001–B020): 6 of 20 fail — B009, B012, B013, B016, B017, B019. |

## 11. Explainer story structure (setup/payoff, signposting, recap spacing)

Load: `plans/knowledge/STORY.md` (condensed rules + story-census method; learning topic 9, 2026-12-11) — one segment (unit) ≤6 min target, 540 s hard cap; hook (the video's question + the viewer's role) in the first 30 s; one advance organizer per unit in its first beat (≤1 sentence: states the unit's move, links back to what the viewer knows); one idea per beat (1–2 narration sentences, flag ≥4 — rule lives in ATTENTION.md, adopted here); ≥1 signpost per beat, spoken (first/next/now/so/remember/…) or visual (camera move, new label, cut) — 0 spoken + 0 visual = REVIEW, never BREACH on the spoken count alone; every setup PLAN names carries a payoff beat (100%, unlisted = OPEN gap); setup→payoff gap 60–180 s (10–20% of the ~13-min video; <60 s is still working memory, >180 s needs a reminder line); ≥1 recap beat per unit (re-uses a term planted ≥5 beats earlier); payoff becomes the next setup (≥1 forward pointer per unit); motif terms pay off ≥2×.

| Rule | Number | Source | Apply here |
|---|---|---|---|
| Segment (unit) | ≤360 s target; 540 s hard cap | Guo et al. (2014), Brame (2016): median engagement ≤6 min | Film: live units 39–107 s, all OK; U05–U08 future. |
| Hook | Question + viewer role ≤30 s | Guo/Brame: engagement decided early | Film: B001 poses it at 0.0 s — OK. |
| Advance organizer | 1 per unit, first beat, ≤1 sentence | Ausubel; Luiten et al. (1980), 135 studies | Film: U01–U04 openers all state the move/question — OK. |
| Signpost | ≥1 per beat, spoken or visual | Mayer signaling d=0.38–0.70 | Film: 21/39 beats have 0 spoken signposts — REVIEW at PLAN (visual check unmeasured). |
| Setup → payoff | Every named setup has a payoff beat; gap 60–180 s | McKee (1997); Cepeda et al. (2008), 10–20% of retention interval | Film: median gap 27.9 s; 11/65 in-window; "google" correctly unclosed in live (payoff = ARC-17 callback). |
| Recap | ≥1 recap beat per unit | Cepeda et al. (2006/2008), spaced return | Film: 32 first reuses ≥5 beats later (word proxy over-counts; PLAN names the real recap beats). |

---

## 12. 3D data/space readability (depth cues, labels, line weights, camera)
Load: `plans/knowledge/SPACE3D.md` (learning topic 10, 2026-12-11) — 3D only when the data is 3D (name x/y/z); values read off position/labels, never angle/area alone; 13 arrows per local space, 5–8 labels (Hadi rule); line weights at 720p: data rays ≥10 px, axes ≥4 px, leaders ≥4 px (≥1 px on a 412 px phone; film leaders are 2 px = breach); ≥2 depth cues (occlusion/shadow/blur/camera motion); 0 labelled things occluded at a held frame; every axis named at its tip; camera FOV + eye distance stated in JSON (film: FOV absent = unmeasured). Census: `plans/knowledge/obs/space3d_census.py`.

## Checklist for a stretch plan (4–6 beats) (one page)

Each plan (plans/B0xx-0yy.md) states pass, fail or n/a for each line, with the timecode.

**Pulses (§1)**
- [ ] Each pulse is tied to one spoken mention of an on-screen object. No decorative glints.
- [ ] Peak at −40..0 ms before the stressed-syllable onset (never > 45 ms after the sound; ITU-R BT.1359-1). Onset = first consonant of the **stressed** syllable, measured on the waveform/spectrogram of the placed clip, not the Vosk word start (Vosk word starts were 0–35 ms off here, and it cannot see stress, e.g. ca-NOE: /n/ is 55–70 ms after the word start; see observe/PULSE_ONSETS_B021-035.md). Cue `at` = onset − 0.17 with attack 0.15 (peak = at + attack = onset − 0.02). Run the sync census (`plans/knowledge/obs/sync_census.py`) — 0 measured pulses outside −40..0 ms, 0 signals off the 0.10/0.15/0.20 shape. Full rules: `plans/knowledge/SYNC.md`.
- [ ] Pulses ≥ 0.5 s apart; none on moving or entering objects; object at rest ≥ 0.83 s before it is pulsed.
- [ ] Shape: +10 % scale, 0.15 s attack, 0.20 s release, no colour change.

**Narration and pauses (§2)**
- [ ] Running wpm per beat listed (words ÷ beat duration). Beats > 170 wpm flagged for a pause check (median now 171).
- [ ] Sentence gaps 0.6–1.2 s; about 1.2 s after a key idea; 1.5–2 s with no new narration at a unit or section boundary.
- [ ] No time-stretching of voice files. Pauses are made in JSON placement only.

**Cognitive load (§3)**
- [ ] ≤ 1 primary animated event at any moment; ≤ 3–4 new elements per beat (Cowan 4 ± 1); events ≥ 0.5 s apart (attentional blink); one pulse per onset. Run the event census (`plans/knowledge/obs/events_census.py`) before approving a stretch plan — 0 beats with ≥5 events, 0 beats over 2 events/s. Full rules: `plans/knowledge/DENSITY.md`.
- [ ] One idea per beat: ≤ 2 narration sentences per beat; ≥ 4 sentences flagged for a split review; ≥ 3 sentences + ≥ 2 new labels in one beat = multi-idea breach. Run the attention census (`plans/knowledge/obs/attention_census.py`). Full rules: `plans/knowledge/ATTENTION.md`.
- [ ] Story holds together: each unit ≤ 6 min with its organizer in the first beat, ≥ 1 signpost per beat (spoken or visual), every setup PLAN names has a payoff beat listed (gap 60–180 s), ≥ 1 recap beat per unit. Run the story census (`plans/knowledge/obs/story_census.py`). Full rules: `plans/knowledge/STORY.md`.
- [ ] Total in one frame: ≤ 8 chunks, ≤ 6 labels, ≤ 4–5 moving objects; adjacent labels ≥ 1 cap-height apart, inside the 5 % safe area. Run the frame-elements census (`plans/knowledge/obs/frame_elements_census.py`) — 0 beats with ≥ 9 elements, 0 beats with ≥ 7 text items. A grouped set (fleet, card rack) counts as one chunk only if it arrives as one group and is named as one thing. Full rules: `plans/knowledge/CLUTTER.md`.
- [ ] Each visual appears or changes within the phrase that names it. Entries start ≥ 0.2 s before the word (temporal contiguity, d = 1.30).
- [ ] Labels touch their object and share its transform (spatial contiguity).
- [ ] On-screen words ≤ 3 per label; no narration sentences on screen (redundancy).

**Motion (§4)**
- [ ] Every move is one continuous eased path (enter: decelerate; exit: accelerate; move: standard 0.4,0,0.2,1). No linear, no per-axis stop-start.
- [ ] Durations: pop-in 225–290 ms (7–9 frames), small move 300–400 ms, big prop travel 450–600 ms, scene change 700–1000 ms.
- [ ] Arcs for organic travel; 1–2 decaying overshoots on landings; stagger about 67 ms in groups.

**Camera (§5)**
- [ ] Peak screen speed ≤ 6 px/frame at 1280×720 (≤ 1 width per 7 s); push-in ≤ 4 %/s scale change.
- [ ] Ease in and out; ≥ 1 s settled before and after; one shared camera for all props on a surface.

**Text and legibility (§6, v1.1)**
- [ ] Every label, chip, plaque and tag: cap height **≥ 34 px at 1280×720** (≥ 11 CSS px in 412-wide portrait); hard floor 27 px (FAIL below); 27–33 px only with a written layout reason. Measured on the rendered frame, not the asset.
- [ ] Text contrast **≥ 4.5:1 floor, ≥ 7:1 target** over imagery, achieved with a solid plaque (alpha ≥ 0.9); plaque edge ≥ 3:1 vs the scene; graphics ≥ 3:1. Checked on every readable frame, through grades and dims.
- [ ] 412×915 portrait screenshot of each label's first fully legible frame: readable by eye. Bigger labels do not collide with each other, rays, arrows or objects (re-layout planned if they would).
- [ ] On screen ≥ max(0.83 s, chars ÷ 17 s) fully legible; ≥ 0.3 s per word for plaques.

**Audio (§7)**
- [ ] Final −14 LUFS ±1, TP ≤ −1 dBTP (BS.1770 meter); LRA ≤ 8 LU.
- [ ] Ducked music 10–14 LU under the voice (≥ 10 LU, Torcoli 2019); duck attack about 40 ms, release 500–750 ms; no pumping. (This film: 29.3 dB ducked gap, Hadi-approved 2026-12-11 — see MUSIC.md; do not flag as a breach.)
- [ ] Every score edit on a downbeat, loops whole phrases (4/8/16 bars); run the music census (`plans/knowledge/obs/music_census.py`) — 0 edits off bar lines, 0 edits hand-made. Full rules: `plans/knowledge/MUSIC.md`.
- [ ] No SFX except the shutter (B033 / B040). Clean voice only; no ghost fragments. Shutter click within ±33 ms of its flash, on the early side by ≤10 ms (SYNC.md rule 5; measured B033: click 10 ms before the flash).

**Visual consistency (§8)**
- [ ] Material stage correct for the unit (1D stickers → 2D 3D objects → refined 3D).
- [ ] One light direction; shadows match; greyscale check: key objects separate by value.
- [ ] No luma step at splices (grade keys ramp ≥ 0.5 s or sit on a cut).

**Attention + outro (§9)**
- [ ] Attention shown one head + one layer at a time, ≤ 8 tokens per view, one query row at a time; every row's weights sum to 1.00; narration names "learned".
- [ ] One visible change per attention pass (1 pass = 1 beat, ≥ 0.5 s at rest between passes).
- [ ] End screen in the last 5–20 s only (target 15 s), 2 elements (1 specific next video + subscribe), clean plate underneath, voice through the first 10 s.
- [ ] Cards ≤ 2 per video, each fired within 5 s of its spoken mention; none in the hook, mid-payoff or final 20 s. Callback card fires at the Attention beat when the 2017 paper is named.

- [ ] 3D readable: true-3D data only, 13 arrows/5–8 labels, rays ≥10 px / axes ≥4 px / leaders ≥4 px at 720p, ≥2 depth cues, 0 labelled occluded, FOV in JSON (`space3d_census.py`, SPACE3D.md).

**Narration speed (§13)**
- [ ] Running rate 110–140 wpm over ≥30 s window (flag >170); speech 140–170 wpm; voice 4.8–5.4 syl/s; density ≤75%; new term ≤140 wpm + ≥0.6 s pause (`narration_census.py`, NARRATION.md).

**Colour + emphasis (§14)**
- [ ] Categorical ≤6 target / ≤8 hard per frame; 1 accent hue per unit; colour never alone (label/shape/position or lightness ≥3:1); meaningful graphics ≥3:1 vs adjacent bg; dim context opacity 0.25–0.45, 1 highlighted group; palette hex/opacity in JSON (`colour_census.py`, COLOUR.md).
Load: `plans/knowledge/COLOUR.md` — check categorical count, accent count, colour-alone, graphic contrast, dim opacity; measure by colour_census.py + JSON opacity values.

**Timing estimate:** use only category medians (n, IQR) from tldr/STATS.md; write "no measurement" otherwise.

---
Changelog
- v1, 2026-12-10 ~21:4x EST, std-wrk (standards research worker): first version; 8 sections + checklist; wpm figure computed from the scene JSON (Doc narration ÷ beat duration).
- v1.1, 2026-12-10 22:44–22:47 EST, lbl-std worker (f0a1e613): §6 rewritten for phone portrait. The 232 px tall video measured in VERIFY_v17_v18 (labels ≈ 5 CSS px, 4.72–4.90:1). Size now derived from ANSI/HFES 100-2007 / ISO 9241-303 (16′ min, 20–22′ preferred) at Bababekova 2011 phone distance (32.2 cm), cross-checked with Apple HIG 11 pt and BBC subtitle size: **cap ≥ 34 px at 720p target (≥ 11 CSS px portrait), 27 px hard floor** (was ≈ 32 px, derived loosely). Contrast: 4.5:1 floor, **≥ 7:1 (AAA 1.4.6) target over imagery via solid plaques**; plaque edge ≥ 3:1 (1.4.11); WCAG 1.4.4 note (images of text cannot be resized). Checklist §6 updated, and the pulse line now names the onset method (waveform onset of the stressed syllable, `at` = onset − 0.17).
- v1.1a, 2026-12-10 22:44–22:52 EST, lbl-std worker (f0a1e613): reconciled with observe/DEFECTS_B001-035.md #3. One number, 34 px cap at 720p (27 px hard floor); the 22 px proposal is rejected with the reason (portrait 232 px video → 7.1 CSS px ≈ 13′ < 16′ minimum). Plans B021–B035 use 34/27 only.
