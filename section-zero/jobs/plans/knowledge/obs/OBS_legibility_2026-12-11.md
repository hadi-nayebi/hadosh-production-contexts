# OBS — text legibility on phone (topic 6), 2026-12-11

## What the standards say

**Reading speed (captions / burned-in text).** Netflix English (USA) TTSG: ≤20 characters per
second for adult programmes, 17 for children's; 42 characters per line; 2 lines max; cue
5/6 s–7 s; ≥2 frames between cues. BBC Subtitle Guidelines v1.2.5 (Mar 2026): 160–180 wpm
(0.33–0.375 s/word); 37 chars broadcast, online 68% of a 16:9 frame width (≈25 chars in
9:16 vertical, 90% of frame width); 2 lines, 3 allowed in vertical 9:16; ≥0.3 s/word minimum.
DCMP Captioning Key (educational media): 130–160 wpm. TED: ≤21 CPS. Working band for this
film (explainer, technical vocabulary, dyslexic viewer): **target ≤17 CPS, hard cap 20 CPS** —
the BBC/DCMP end, not the Netflix ceiling.
- Netflix TTSG (English USA): https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide
- Netflix General Requirements (duration 5/6 s–7 s, 2 lines max): https://partnerhelp.netflixstudios.com/hc/en-us/articles/215758617-Timed-Text-Style-Guide-General-Requirements
- Netflix Subtitle Timing Guidelines: https://partnerhelp.netflixstudios.com/hc/en-us/articles/360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines
- BBC numbers as checked 2026-10-15: https://www.markstudios.com/tools/caption-checker ; vertical equivalence (~25 chars in 9:16): https://aitoolsforapps.com/capcut-srt-subtitles-edit-plan-png-titles-245/blog/vertical-video-subtitles-characters-per-line-cps
- CPS limits compared: https://dev.to/ray_mac/subtitle-reading-speed-cps-the-limits-and-why-ai-subtitles-break-them-892

**Size (vision science).** Legge & Bigelow (2011), J Vis 11(5):8: fluent reading needs
x-height 0.2°–2° of visual angle; below the critical print size (~0.2°) speed falls sharply.
At a 40 cm phone distance 0.2° = 1.4 mm x-height. House derivation already in STANDARDS §6
(ANSI/HFES 100-2007 + ISO 9241-303: 16′ minimum, 20–22′ preferred; Bababekova 2011 phone
distance 32.2 cm): label cap height **target ≥34 px at 1280×720, hard floor 27 px**
(≥11 / 8.7 CSS px in 412-wide portrait). This topic adopts that number unchanged — it is
already the house rule; the new work is speed, time on screen and words per label.
- Legge & Bigelow (2011): https://pmc.ncbi.nlm.nih.gov/articles/PMC3428264/

**Size (platforms).** Apple HIG: body 17 pt, minimum 11 pt (Caption 2, the floor). Material 3:
Body Large 16 sp, smallest style Label Small 11 sp. Both platforms stop at 11 — nothing
people must read goes below it. At 412 CSS px wide, 11 pt ≈ 15 CSS px.
- https://brainy.ink/paper/mobile-font-size ; https://appinstitute.com/app-design-guide/

**Contrast.** WCAG 2.1 §1.4.3: ≥4.5:1 normal text, ≥3:1 large text (≥24 px, or ≥18.66 px bold);
§1.4.6 AAA: ≥7:1. House rule already in STANDARDS §6: labels over imagery target ≥7:1 via
solid plaque, floor 4.5:1; plaque edge ≥3:1 (§1.4.11). Adopted unchanged.
- Ratios as stated: https://subtools.cc/blog/subtitle-readability-optimization

**Words per label / line length.** No standard caps label words directly; the caps that bind
are CPS + time on screen + the CLUTTER caps (≤6 labels/frame, ≤8 chunks). A label is read
while the narration names it: at 17 CPS a 1-word label (≤10 chars) needs ≥0.6 s, a 3-word
label (≤19 chars) needs ≥1.1 s. House band: **labels ≤3 words, ≤20 chars**; longer text is
a caption (2 lines max, ≤42 chars/line, ≤25 in 9:16) or it is split across beats.

## What our film measures (legibility_census.py, live wt, B001–B040)

- Review captions: 3.3 cqh font = **30 px at 412×915**, max-width 80 cqw, max 2 lines, white
  on rgba(0,0,0,.55) (review-overlay.js). Worst-case contrast (white frame behind the box)
  **4.7:1** — passes AA 4.5:1 with 0.2 margin; best case 21:1. Carve-out, not a breach: these
  are Hadi-set auxiliary review captions (15:31, "small; removed in final"), not film labels;
  the 34 px label rule does not apply to them. Final film carries no burned-in captions
  (YouTube provides them).
- Caption CPS (narration chars ÷ voice-clip seconds in the beat; clip spans include in-clip
  pauses, so true speech-rate CPS is higher): **median 17.1 CPS** (n=40 beats). Over the 20 CPS
  cap: **B015 21.9, B005 21.0**; at the cap: B004 20.1, B001 20.0. 36 of 40 beats inside.
  Note B001–B010 are Hadi-approved/DONE — these are informational, not fix triggers.
- Labels: longest real label **19 chars** ("More recent designs"), max **3 words** — inside
  the band. Shortest label persistence **2.77 s** (B031 word chips, one beat) — well above the
  0.83 s Netflix minimum cue. The 59-char "1, 2, 3…" string in B003 is a notes artifact in
  `on_screen_text`, not a rendered label.
- NOT measurable from JSON: rendered label cap height on the phone frame (chip PNGs are
  78–84 px tall at scene scale; on-screen height = asset × node scale × camera scale, which
  lives in the render tree). STANDARDS §6 already prescribes measuring it on a 1280×720 PNG
  of the rendered frame; the census flags beats whose labels were never frame-measured.
  Label contrast vs the tray/plaque likewise needs frames, not JSON.

## Breaches found (objective, live film)

1. **B015 caption speed 21.9 CPS** (130 chars / 5.95 s) and **B005 21.0 CPS** (69 / 3.28 s) —
   over the 20 CPS cap. Both beats are Hadi-approved/DONE (B001–B010), so this goes to HQ as
   a proposed eye-check / re-time job, not a live fix: either the caption split or the line
   pace. (PACING already flags B015's running rate; this is the caption side of the same
   density.)
2. **Rendered label height unmeasured for every beat** — the 34 px rule exists in STANDARDS §6
   but no census has ever run it on the live film. Proposed: a frame-measure job (measure cap
   height on 1280×720 renders, B001–B040, flag <27 px FAIL / 27–33 WARN).

## Method note (for STD jobs)

`plans/knowledge/obs/legibility_census.py [BEAT ...]` — reads pipeline/wt fragments only.
Per beat: narration chars, voice-clip seconds (audio_runs, ids voice/take-/ravi-/line-),
CPS, label count, max words/label, max chars/label, shortest label persistence
(first→last beat containing the string). Caption size/contrast are constants from
review-overlay.js, recomputed in-script. A beat with no voice clip in audio_runs reports
no CPS, never a number from a sliver overlap (B030 was 989.9 CPS before this fix).
