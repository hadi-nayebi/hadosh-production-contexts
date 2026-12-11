# Text legibility on phone — condensed rules (learning loop topic 6, 2026-12-11)

One screen. All sizes at the 412×915 phone portrait unless stated. Full study:
`plans/knowledge/obs/OBS_legibility_2026-12-11.md`; census `plans/knowledge/obs/legibility_census.py`.

## Rules (number + band + how to measure)

| # | Rule | Band (min / target / max) | Measure from JSON / frames |
|---|---|---|---|
| L1 | Label cap height (cap = capital "H", rendered frame) | **27 px floor / 34 px target** at 1280×720 (≥11 / 8.7 CSS px in portrait). Below 27 = FAIL; 27–33 = WARN only with a written layout reason | On a 1280×720 PNG of the frame as rendered (asset × node scale × camera scale), NOT the asset. Chips, plaques, axis labels, coordinate tags all count. House rule from STANDARDS §6 (ANSI/HFES 100-2007 + ISO 9241-303: 16′ min, 20–22′ preferred; Bababekova 2011 distance 32.2 cm; Apple HIG 11 pt floor) — adopted unchanged |
| L2 | Label contrast vs its backing | **4.5:1 floor / 7:1 target** (WCAG 1.4.3 / 1.4.6). Plaque edge ≥3:1 vs scene (§1.4.11) | Text ink (darkest 3%) vs plaque median on every readable frame. Solid plaque (alpha ≥0.9, padding ≥0.35 cap) — never colour alone over imagery. Exception: labels written on the tray (Hadi 02:27) — no plaque; ink vs tray median ≥4.5:1. House rule from STANDARDS §6, adopted unchanged |
| L3 | Caption reading speed (chars ÷ seconds on screen) | **≤17 CPS target / 20 CPS hard cap** (Netflix adult cap 20, children's 17; BBC 160–180 wpm ≈ 14–16 CPS; DCMP educational 130–160 wpm) | `legibility_census.py`: narration chars ÷ voice-clip seconds per beat. A beat over 20 CPS is a BREACH; 17–20 is WARN. True speech-rate CPS is higher (clip spans include pauses), so 20 is a ceiling, not a goal |
| L4 | Caption time on screen | **≥0.83 s min** (Netflix 5/6 s), **≤7 s max**; ≥0.3 s per word (BBC) | Same census: clip span per cue. A cue under 0.83 s is a BREACH even if short |
| L5 | Caption line length / lines | **≤42 chars/line, ≤25 in 9:16** (BBC vertical equivalence); **≤2 lines** (3 only in vertical 9:16) | Count chars per caption line from the narration split in `live.js captions()`; max-width 80 cqw |
| L6 | Words per label / label length | **≤3 words, ≤20 chars** per label | Count in `on_screen_text`. Longer text is a caption (L5) or split across beats. A label is read while the narration names it: at 17 CPS a 3-word label needs ≥1.1 s on screen |
| L7 | Label persistence | **≥0.83 s** on screen (same floor as L4); a label that flashes for one frame is a BREACH | First beat the label string appears → end of last beat containing it (census). B031 chips persist 2.77 s — the current minimum |
| L8 | Caption size (review overlay only) | **3.3% of frame height** = 30 px font at 412×915; max-width 80 cqw; white on rgba(0,0,0,.55) | Constant from `review-overlay.js`. Worst-case contrast 4.7:1 (white frame behind) — passes AA 4.5:1 with 0.2 margin. CARVE-OUT: these are Hadi-set auxiliary review captions (15:31, "small; removed in final") — the 34 px label rule (L1) does NOT apply to them. Final film has no burned-in captions; YouTube provides them |

## What the film measures (B001–B040, legibility_census.py, 2026-12-11)

- Caption CPS median **17.1** (n=40). Over cap: **B015 21.9, B005 21.0**; at cap: B004 20.1, B001 20.0. 36/40 inside.
- Labels: longest real label 19 chars, max 3 words — inside L6. Shortest persistence 2.77 s — inside L7.
- Rendered label height (L1) **unmeasured for every beat** — no census has ever run the STANDARDS §6
  frame measurement on the live film. That is the open gap; see proposed jobs.
- B001–B010 are Hadi-approved/DONE: L3 breaches there are informational for PLAN, not fix triggers.

## Sources

- Netflix English (USA) TTSG (42 chars/line; ≤20 CPS adult, 17 children's): https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide
- Netflix General Requirements (5/6 s–7 s, 2 lines max): https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements
- Netflix Subtitle Timing Guidelines: https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines
- BBC Subtitle Guidelines v1.2.5 (160–180 wpm, 37 chars, 0.3 s/word, ~25 chars in 9:16), as checked 2026-10-15: https://www.markstudios.com/tools/caption-checker
- Legge & Bigelow (2011), J Vis 11(5):8 — critical print size ~0.2° x-height, fluent range 0.2°–2°: https://pmc.ncbi.nlm.nih.gov/articles/PMC3428264/
- Apple HIG (body 17 pt, min 11 pt) / Material 3 (Body Large 16 sp, Label Small 11 sp): https://brainy.ink/paper/mobile-font-size
- WCAG 2.1 §1.4.3 (4.5:1 / 3:1 large) and §1.4.6 (7:1), ratios as stated: https://subtools.cc/blog/subtitle-readability-optimization

## Load this doc

- `plans/STANDARDS.md` §6 (label size + contrast rows) · `plans/playbooks/STD.md` (measure L1–L7 per beat) ·
  `plans/playbooks/OBSERVE.md` · `plans/playbooks/REVIEW.md` · `plans/playbooks/PLAN.md` ·
  `plans/playbooks/CTX.md` · `plans/context/WORKER_BRIEF.md`
