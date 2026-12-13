# Unit 2 — ONE CLOCK table (UPDF-CTX-U02CLOCK-1944, row 9166, 2026-12-12 19:45 EST, CTXREV-1944)

Purpose: reconcile screen (desc/storyboard) time, cut speech time, and film/JSON beat
window for every Unit-2 panel (B009–B021), so desc, beat files and JSON read on one clock.
Template: plans/context/units/unit-01/groundtruth/ONE_CLOCK.md. Sources, all existing files:
- plans/context/units/unit-02/desc_v1.json (27 panels sharing 25 frames; beats{} = voice-clip
  screen windows; in-clip panel splits word-proportional APPROX, no ASR yet — consolidation
  description evidence) + groundtruth/v1/INDEX.csv (25 frame rows, frame_t matches desc exactly)
- plans/context/CLOCK.md:14-26 (cut speech ASR+RMS and final_clock cut window per beat)
- beat files plans/context/B009.md…B021.md (film beat window, cite per row, sed-verified)

## The mapping (recomputable, measured only)
**Film beat window = cut final_clock window + 2.145 s, exact at both ends, all 13 beats
B009–B021** (durations identical cut vs film every beat; table below). No drift, no per-beat
exception — B020 is +2.145 like the rest (plans/context/B020.md:33), not a special case.
This is the beat-boundary offset; the node-local JSON key offset after scene 33.47 is +2.133
(Unit-1 ONE_CLOCK.md film mapping), 12 ms less — use +2.145 for beat boundaries/PLAN,
+2.133 only for node-local keys (plans/context/B021.md:21). The +0.6333 s era shift
(Noema n-046) matches no offset here and is not applied (plans/context/CLOCK.md:43).
Screen voice-clip starts are NOT cut speech + a constant: clip−cut-speech-start ranges
+1.592 (B009) to +2.397 (B015) because clips carry different lead silence / new takes and
four clips start before their beat window (B009 −0.366, B010 −0.055, B012 −0.100,
B019 −0.033 s). That is clip placement, not clock drift: the beat windows never move.
Rule for builders: quote screen/film time for anything Hadi sees/hears; a cut time converts
to film by +2.145 (window) — never convert a desc panel split by +2.145, splits are
word-proportional inside the screen clip until ASR word times land.

## Per beat: screen clip vs cut vs film window, offsets
| beat | screen clip t0–t1 (desc beats) | cut speech (CLOCK.md) | cut window (final_clock) | film beat window (cite) | film−cut window | clip−cut speech start |
|---|---|---|---|---|---|---|
| B009 | 38.212–45.605 | 36.62–43.32 (CLOCK.md:14) | 36.433–43.967 | 38.578–46.112 (plans/context/B009.md:55) | +2.145/+2.145 | +1.592 |
| B010 | 46.057–50.812 | 44.34–48.32 (CLOCK.md:15) | 43.967–48.667 | 46.112–50.812 (plans/context/B010.md:115) | +2.145/+2.145 | +1.717 |
| B011 | 50.987–53.267 | 48.92–50.96 (CLOCK.md:16) | 48.667–52.133 | 50.812–54.278 (plans/context/B011.md:72) | +2.145/+2.145 | +2.067 |
| B012 | 54.178–59.218 | 52.20–56.66 (CLOCK.md:17) | 52.133–57.367 | 54.278–59.512 (plans/context/B012.md:37 + B013.md:55 (contiguous end)) | +2.145/+2.145 | +1.978 |
| B013 | 60.078–66.308 | 57.84–63.84 (CLOCK.md:18) | 57.367–64.667 | 59.512–66.812 (plans/context/B013.md:55) | +2.145/+2.145 | +2.238 |
| B014 | 66.945–74.075 | 64.96–71.72 (CLOCK.md:19) | 64.667–72.800 | 66.812–74.945 (plans/context/B014.md:126) | +2.145/+2.145 | +1.985 |
| B015 | 75.037–80.986 | 72.64–80.22 (CLOCK.md:20) | 72.800–81.267 | 74.945–83.412 (plans/context/B015.md:144) | +2.145/+2.145 | +2.397 |
| B016 | 83.612–91.012 | 81.57–88.46 (CLOCK.md:21) | 81.267–89.633 | 83.412–91.778 (plans/context/B016.md:131) | +2.145/+2.145 | +2.042 |
| B017 | 91.812–97.932 | 89.76–95.46 (CLOCK.md:22) | 89.633–96.733 | 91.778–98.878 (plans/context/B017.md:77) | +2.145/+2.145 | +2.052 |
| B018 | 99.078–106.313 | 96.98–103.96 (CLOCK.md:23) | 96.733–104.700 | 98.878–106.845 (plans/context/B018.md:81) | +2.145/+2.145 | +2.098 |
| B019 | 106.812–114.312 | 104.91–111.78 (CLOCK.md:24) | 104.700–112.467 | 106.845–114.612 (plans/context/B019.md:38) | +2.145/+2.145 | +1.902 |
| B020 | 114.745–121.825 | 112.80–119.38 (CLOCK.md:25) | 112.467–121.433 | 114.612–123.578 (plans/context/B020.md:26) | +2.145/+2.145 | +1.945 |
| B021 | 123.775–131.365 | 121.84–128.68 (CLOCK.md:26) | 121.433–129.367 | 123.578–131.512 (plans/context/B021.md:20) | +2.145/+2.145 | +1.935 |

## Per panel: screen t0/t1/frame_t (desc_v1.json + INDEX.csv frame)
| panel | beat | frame | screen t0–t1 | frame_t | frame−t1 | line |
|---|---|---|---|---|---|---|
| P1 | B009 | p01.jpg | 38.21–39.97 | 40.0 | +0.03 | Let's try the simplest thing. |
| P2 | B009 | p02.jpg | 39.97–41.73 | 42.5 | +0.77 | One number for every word. |
| P3 | B009 | p03.jpg | 41.73–45.60 | 45.3 | -0.30 | Say canoe is two, yacht is four, and galleon is eight. |
| P4 | B010 | p04.jpg | 46.06–50.81 | 49.5 | -1.31 | Give the computer a four and this list, and it can look up th... |
| P5 | B011 | p05.jpg | 50.99–53.27 | 52.8 | -0.47 | So one number can serve as a name tag. |
| P6 | B012 | p06.jpg | 54.18–56.14 | 56.0 | -0.14 | But suppose you only had the numbers. |
| P7 | B012 | p07.jpg | 56.14–59.22 | 58.9 | -0.32 | What could they tell you about the meanings of the words? |
| P8 | B013 | p08.jpg | 60.08–62.75 | 62.8 | +0.05 | Look at four and eight. Eight is twice four. |
| P9 | B013 | p09.jpg | 62.75–66.31 | 66.0 | -0.31 | Was there anything in the word galleon that meant twice a yacht? |
| P10 | B014 | p10.jpg | 66.94–69.54 | 69.0 | -0.54 | Watch what happens if we trade two labels. |
| P11 | B014 | p11.jpg | 69.54–74.08 | 73.5 | -0.58 | Now a canoe is twice a yacht. Did we just discover something ... |
| P12 | B015 | p12.jpg | 75.04–78.40 | 77.5 | -0.90 | We could give anything twice yacht's number by putting its na... |
| P13 | B015 | p13.jpg | 78.40–80.99 | 80.7 | -0.29 | That "twice" belongs to the numbers, not to the words. |
| P14 | B015 | p14.jpg | 81.00–83.40 | 82.6 | -0.80 | The arithmetic relationship was there before we put a single ... |
| P15 | B016 | p15.jpg | 83.61–89.40 | 86.0 | -3.40 | Maybe we could choose the numbers more carefully. Suppose we ... |
| P16 | B016 | p16.jpg | 89.40–91.01 | 90.5 | -0.51 | Now farther right means larger. |
| P17 | B017 | p17.jpg | 91.81–94.59 | 94.0 | -0.59 | But a galleon also brings to mind an earlier era. |
| P18 | B017 | p18.jpg | 94.59–97.93 | 97.5 | -0.43 | Where on this size line could you move it to show that? |
| P19 | B018 | p19.jpg | 99.08–102.04 | 102.0 | -0.04 | Move it left and the size number gets smaller. |
| P20 | B018 | p20.jpg | 102.04–104.34 | 105.8 | +1.46 | Move it right and it gets larger. |
| P21 | B018 | p20.jpg | 104.34–106.31 | 105.8 | -0.51 | Both moves change what we're saying about size. |
| P22 | B019 | p21.jpg | 106.81–109.09 | 110.0 | +0.91 | So one number can identify a word. |
| P23 | B019 | p22.jpg | 109.09–111.70 | 114.0 | +2.30 | And if we assign the numbers by size, |
| P24 | B019 | p22.jpg | 111.70–114.31 | 114.0 | -0.31 | their order can express one aspect of meaning. |
| P25 | B020 | p23.jpg | 114.75–118.13 | 117.0 | -1.13 | We want to build a map of meaning for all words. |
| P26 | B020 | p24.jpg | 118.13–121.83 | 121.5 | -0.33 | What could we add to represent the galleon's size and era ind... |
| P27 | B021 | p25.jpg | 123.78–124.86 | 125.0 | +0.14 | You guessed it right. |

## Anomalies (measured, not smoothed over)
- **27 panels, 25 frames**: desc_v1.json has 27 panels; INDEX.csv 25 rows. P20/P21 share
  p20.jpg (105.8) and P23/P24 share p22.jpg (114.0) — split lines on one frame each.
- **Frame after panel t1** (frame shows the next line's picture): P2 +0.77 (42.5, inside P3),
  P20 +1.46 (105.8, inside P21), P22 +0.91 (110.0, inside P23), P23 +2.30 (114.0, inside P24);
  small: P1 +0.03, P8 +0.05, P27 +0.14. Builder: these frames cannot prove their own panel's
  moment; P2/P20/P22/P23 need an in-window frame or a stated hold reason.
- **B015 wording change**: cut clock 72.64–80.22 is the cut's predecessor wording; script/desc
  sentence 2 is 'That "twice" belongs to the numbers, not to the words.' and P14 restored
  arithmetic line (81.0–83.4) is not in the current audio — proposed slot in the 81.0–83.6
  pause, frame 82.6 (plans/context/CLOCK.md:20,45; desc beats B015 clip ends 80.986).
  B015 clip−cut-speech-end is +0.766 vs +2.3…+2.7 elsewhere for exactly this reason; do not
  time the new B015 lines off the cut clock — they time from their own take (row 8954 swap).
- **B021 hinge-out**: desc clip 123.775–131.365 is the whole B021 voice run; P27 covers only
  'You guessed it right.' 123.78–124.86 (word-proportional), the rest is Unit 3. Cut speech
  121.84–128.68 likewise covers all three B021 sentences (CLOCK.md:26).
- **B009 hinge-in**: P1 'Let's try the simplest thing.' 38.21–39.97 is Unit 1's last line
  inside the B009 clip; clip starts 0.366 s before the B009 film beat window 38.578.

## What this moves
consolidation.json clock item (done 0.3, 'all times screen clock; no CLOCK_TABLE for
B009–B021 yet'): the table now exists, every panel/beat on screen+cut+film clocks with
recomputable +2.145 mapping and named anomalies. Evidence supports clock done ≈0.9:
remaining 0.1 is ASR word times replacing word-proportional panel splits (description
item's open work) and the builder's in-window frames for P2/P20/P22/P23. Score itself
is the builder's to set; this lane did not edit consolidation.json.
