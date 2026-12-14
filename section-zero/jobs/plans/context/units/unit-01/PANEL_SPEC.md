# PANEL_SPEC — comic-layout standard for every Unit PDF (v1, Ravi, 2026-12-12 12:55 EST)

Applies to every Section Zero unit storyboard PDF. Unit 1 is the first application, shown below.

## 1. Hard limits from Hadi (2026-12-12 12:45 EST), never broken
- **At most 2 word balloons per panel.**
- **Balloons never cover the picture's subject.** The panel shows the motion, and the words come second.
- **Many specific images, not one crowded collage.** One frozen moment per panel.
- **Multi-page grid, 2×2 by default.**
- Style from last night (unit-01.json `style_preference`) still applies: part-2 comic, realistic to our existing video assets, transcript-only cloudy balloons, motion and effects shown, no extra labels in the art (no unit, page or "second half" words), not newspaper.

## 2. Industry basis
| Source | Rule |
|---|---|
| Dark Horse script guide (https://images.darkhorse.com/darkhorse08/company/submissions/scriptguide.pdf) | About 25 words per balloon and about 50 words per panel at most. Use 3–4 panels per page for action. A double dash carries speech across balloons or panels. |
| Mort Weisinger rule, as relayed by Alan Moore (https://www.comicsbeat.com/making-comics-letterer-role/) | 35 words per panel at 6 panels, about 210 words per page. Over 20–25 words, a balloon looks too big. |
| BookZeta script guide (https://bookzeta.ai/blog/how-to-write-a-comic-book-script) | 4–6 panels per page is the sweet spot. One frozen moment per panel; never put two sequential actions in one panel. |
| Draw Comics Academy (https://drawcomicsacademy.com/speech-bubbles-and-lettering) | Reading order is top-left first. Stagger balloons, don't stack them; each next balloon sits lower and further right. |

Our numbers are stricter than the trade norms. A storyboard's job is to show motion, and most of our panels carry a single narrator line.

## 3. Our numbers
| Item | Value | Why |
|---|---|---|
| Page | A4 landscape (297 × 210 mm), 2×2 grid = 4 panels per page | Inside the 3–4 panels per page action norm; one page reads at phone size |
| Margins / gutters | Outer margin 10 mm, gutter 5 mm, white | Standard white gutter |
| Panel | 136 × 76.5 mm, **16:9**, the same frame as the video | The panel *is* a video frame, so the reference matches the film |
| Strip under each panel (outside the art) | 6 mm, panel number + timecode + beat in 7 pt grey | Links the panel to the written description; keeps labels out of the art |
| Balloon text | **Max 20 words**; aim for 8–12 | Below the 25-word ceiling: small panels, art first |
| Panel text | **Max 2 balloons and 30 words** | Hadi's 2-balloon limit; under Weisinger's 35 |
| Balloon area | **≤ 20 % of panel area**, combined | Keeps the picture dominant |
| Placement | Over static background (wall, windows, shelves, sky); never over the moving object or the on-screen word of that moment. First balloon top-left, second lower-right, staggered | Reading order; motion stays visible |
| Lettering | Hands, sizes, jitter and colours per `../LETTERING_STANDARD.md` (Noema's hand, toned down; Hadi 13:49). Sentence case, exact transcript text placed **by code** from the caption JSON (never AI-lettered). Min 10 pt at print, about 3.5 mm cap height; balloon padding ≥ 2 mm | Readable on a phone at full-page zoom; zero spelling drift |
| Balloon shape | Cloudy narrator balloon, tail toward the source of sound off-panel (or no tail) | Last night's style: transcript-only clouds |
| Long lines | A line over 20 words is split at a comma into linked balloons, using a double dash for the carry. If the split would make a panel exceed 2 balloons, the second half goes to a **new panel** showing the next visual moment | Dark Horse carry convention plus Hadi's 2-balloon limit |
| New panel trigger | The picture changes meaningfully (an object enters or leaves, a screen changes, the camera moves) **or** a balloon limit would be broken | One frozen moment per panel |
| Variants (A/B) | Each variant gets its own panel row, marked A/B in the strip under the panel, never inside the art | Unit PDF carries all versions |
| Reading order | Left→right, top→bottom; page 1 panel 1 = unit's first frame | Western comic standard |

## 4. PDF structure, per unit
1. Storyboard pages (2×2 grids, as many as needed).
2. Written description: one entry per spoken line, `[t0–t1] B00x "exact words"`, then what is on screen and what moves (from→to, easing, camera), then the JSON path.
3. Appendix: consolidated transcript, variants, open mismatches, sources (frame index, JSON commit).

## 5. Unit 1 applied (B001–B008 + first sentence of B009), 14 panels → 4 pages (last page 2 panels)
Times: beat start/end come from the scene JSON. Splits inside a beat are word-proportional and **approximate**; replace them with caption word timings from `groundtruth/captions.json` when they land. Full data is in `panel_list.json`.

| P | Page/slot | Beat | ~Time s | Balloon (exact) | Words | Visual moment |
|---|---|---|---|---|---|---|
| 1 | 1/1 | B001 | 0.00–2.63 | Have you ever wondered how a language model -- | 8 | Still wide workshop; reflection sweeps the CRT, screen flashes → LLM; dictionary starts to open |
| 2 | 1/2 | B001 | 2.63–5.27 | -- turns words into numbers without losing their meaning? | 8 | WORDS rises from the book with a bounce; NUMBERS out of the computer, bounces |
| 3 | 1/3 | B002 | 5.27–9.37 | Suppose I gave you every word in English, and asked you to do one thing. | 15 | Pages turn; ENGLISH rises and bounces; NUMBERS leaves |
| 4 | 1/4 | B003 | 9.37–10.76 | Turn each word into numbers -- | 5 | "1, 2, 3…" out of the computer, bounces; curl arrow; ENGLISH leaves |
| 5 | 2/1 | B003 | 10.76–14.10 | -- in such a way that a computer could understand what they mean. | 12 | Second CRT flash on "a computer could understand" |
| 6 | 2/2 | B004 | 14.10–16.27 | Where would you begin? | 4 | Card and pencil arrive on the bench |
| 7 | 2/3 | B005 | 16.27–20.30 | At a few points, we will stop just where that idea runs into trouble. | 14 | Pencil route on the card forks |
| 8 | 2/4 | B006 | 20.30–23.90 | Before the answer appears, try to find the next move. | 10 | CRT swaps LLM for the fork icon and next-step dot |
| 9 | 3/1 | B007 | 23.90–27.20 | Starting with what you already know about words and numbers, | 10 | WORDS pulses; "1, 2, 3…" glaze sweep |
| 10 | 3/2 | B007 | 27.20–30.51 | you can discover some of the reasoning behind language models, | 10 | Title lettering rises on the back bench; warm bulb on |
| 11 | 3/3 | B007 | 30.51–33.48 | built on the transformer that researchers at Google introduced. | 9 | Google on the CRT |
| 12 | 3/4 | B008 | 33.48–36.88 | And the picture you develop here will be one of our tools -- | 12 | Card, pencil, WORDS and numbers withdraw; book closes and slides; title light withdraws |
| 13 | 4/1 | B008 | 36.88–38.58 | -- throughout the rest of the series. | 6 | Screen dark; ceramic tray lands beside the computer |
| 14 | 4/2 | B009 | 38.58–~40.4 | Let’s try the simplest thing. | 5 | Camera push begins from the wide room toward the tray (hand-off to Unit 2) |

Totals: 128 words, 14 panels, 1 balloon per panel, max 15 words per panel. Every panel is within all limits.

## 6. OPEN items, not decided here
- **OPEN-B007-WORDING:** the scene JSON B007 narration is 29 words (the brief said 31; the measured count is 29): "…reasoning behind language models, built on the transformer that researchers at Google introduced." Hadi's 2026-12-11 02:35 EST revert is "…the language model that researchers at Google built." Panels 9–11 letter the JSON wording as it stands until this is settled.
- **OPEN-B007-SIGN:** the B007 title layer says LANGUAGE MODELS rises. The B007 notes say "existing Transformer lettering", and the B008 layer says "TRANSFORMER and its light withdraw". Read the word on the sign from rendered frames.
- **OPEN-B009-BOUNDARY:** the unit ends on the first sentence of B009 (starts 38.578 s). The B009 beat itself belongs to Unit 2.
- **OPEN-VISUAL-DRAFT:** most B006–B009 layer notes are tagged "draft: needs Hadi". The visual moments come from JSON notes and must be confirmed against our rendered frames before any image is made.
- **Source staleness:** the narration was read from the local checkout `push/section-zero/muse-polish/system/scenes/section-zero-b001-035.final.json`, file date 2026-12-11 03:05. The live head cc698c6 is from 2026-12-11 11:02. Re-verify the wording against the live head before lettering.

## Written sections (Hadi 2026-12-13 21:41)
After the panel pages: VISUAL STORY narration pages and WHY IT WORKS pages from `VISUAL_NARRATION_v<N>.md` (see playbooks/UNIT.md § VISUAL NARRATION). Readable type ≥11 pt, dyslexia-friendly lettering standard for headings, one beat block per paragraph with its time. visual_gate --narration must pass for any score ≥80.
