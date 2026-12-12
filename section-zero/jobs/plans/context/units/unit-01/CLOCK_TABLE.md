# Unit 1 — clock table: screen time vs JSON key time (2026-12-12 ~15:15 EST)

Source: groundtruth/events.json (resolved from the scene that equals live for B001–B008, see HASH_PROOF.md). Every animation key in 0–41.1 s whose screen time differs from its JSON key time by more than 0.05 s. Keys not listed show at their JSON time.
Why: root film clock [[0,0],[29.4,29.4],[31.35,29.78],[33.466,31.333]] slows 29.4–33.47 (after it screen = JSON + 2.13); several groups also carry their own clocks (offsets −0.75…+0.57 before 29.4, +2.90 for the B008 handoff/tray group).

| screen s | JSON key s | offset | what (node) |
|---|---|---|---|
| 1.07–1.90 | 1.26–2.10 | -0.19 | flash1-bezel-spill, flash1-glow |
| 1.09–1.76 | 1.29–1.96 | -0.20 | flash1-glare |
| 1.72–1.81 | 2.21–2.34 | -0.49 | words-dot |
| 1.72–2.30 | 2.21–2.90 | -0.49 | words-label, words-shadow |
| 1.72–2.33 | 2.21–2.91 | -0.49 | words-label, words-shadow |
| 1.72–2.74 | 2.21–3.03 | -0.49 | words-shadow |
| 2.47–2.93 | 2.87–3.40 | -0.40 | numbers-label, numbers-shadow |
| 2.47–2.94 | 2.87–3.40 | -0.40 | numbers-shadow |
| 2.47–3.18 | 2.87–3.60 | -0.40 | numbers-shadow |
| 2.47–6.14 | 2.87–5.77 | -0.40 | numbers-label, numbers-shadow |
| 2.51–2.55 | 2.91–2.95 | -0.40 | numbers-dot |
| 6.16–6.77 | 6.09–6.57 | +0.07 | turning-page-2 |
| 6.27–6.99 | 6.89–7.56 | -0.62 | english-shadow, english-shadow-silhouette |
| 6.27–7.00 | 6.89–7.57 | -0.62 | english-label, english-shadow |
| 6.27–7.08 | 6.89–7.65 | -0.62 | english-shadow |
| 6.27–9.99 | 6.89–10.08 | -0.62 | english-label |
| 6.58–7.19 | 6.42–6.89 | +0.16 | turning-page-3 |
| 9.60–10.38 | 10.33–11.18 | -0.73 | count-label, count-shadow |
| 9.60–10.40 | 10.33–11.20 | -0.73 | count-label, count-shadow |
| 9.60–10.42 | 10.33–11.21 | -0.73 | count-shadow |
| 9.60–10.45 | 10.33–11.25 | -0.73 | count-label, count-shadow-silhouette |
| 9.60–10.68 | 10.33–11.47 | -0.73 | count-shadow |
| 9.66–9.71 | 10.40–10.47 | -0.74 | count-dot |
| 16.52–19.71 | 16.10–19.60 | +0.42 | writing-angle |
| 16.72–18.04 | 16.26–17.47 | +0.46 | junction-ring |
| 19.40–19.40 | 18.83–18.83 | +0.57 | option-upper |
| 19.49–19.49 | 18.96–18.96 | +0.53 | option-lower |
| 19.93–21.89 | 20.29–21.33 | -0.36 | junction-ring |
| 22.36–22.36 | 21.79–21.79 | +0.57 | b7-crt-diagram |
| 22.92–22.92 | 22.35–22.35 | +0.57 | b7-crt-step |
| 23.90–31.95 | 23.33–29.65 | +0.57 | b8-crt-step |
| 25.59–26.02 | 25.02–25.45 | +0.57 | b8-words |
| 26.09–26.66 | 25.52–26.09 | +0.57 | numeral-reflection |
| 26.09–26.69 | 25.52–26.15 | +0.57 | numeral-reflection |
| 26.09–26.72 | 25.52–26.15 | +0.57 | b8-numbers |
| 26.09–26.77 | 25.52–26.20 | +0.57 | b8-numbers |
| 27.94–33.14 | 27.37–30.52 | +0.57 | title-warm-tint |
| 28.71–29.34 | 28.14–28.77 | +0.57 | b8-rear-daylight |
| 28.73–29.26 | 28.16–28.69 | +0.57 | b8-transformer, transformer-warm |
| 28.77–29.26 | 28.20–28.69 | +0.57 | b8-title-contact |
| 31.46–31.95 | 29.29–29.65 | +2.17 | b8-crt-diagram |
| 31.73–32.23 | 29.49–29.86 | +2.24 | b8-google |
| 31.95–32.23 | 29.65–29.86 | +2.30 | b8-google |
| 33.82–34.87 | 30.92–31.97 | +2.90 | handoff-writing-set |
| 34.23–35.65 | 31.33–32.75 | +2.90 | handoff-numbers, handoff-numbers-shadow, handoff-words, handoff-words-shadow |
| 34.68–35.65 | 31.78–32.75 | +2.90 | handoff-numbers, handoff-words |
| 35.12–35.95 | 32.22–33.05 | +2.90 | handoff-google, handoff-rear-bench-mask, handoff-title-contact |
| 35.57–35.95 | 32.67–33.05 | +2.90 | handoff-screen-wakes |
| 36.34–36.52 | 33.44–33.62 | +2.90 | handoff-book-shadow, handoff-rest-shadow |
| 37.53–37.66 | 34.63–34.76 | +2.90 | tray-landing |
| 37.53–37.90 | 34.63–35.00 | +2.90 | tray-landing |
| 37.53–37.93 | 34.63–35.03 | +2.90 | tray-contact-shadow |
| 37.53–38.08 | 34.63–35.18 | +2.90 | tray-contact-shadow, tray-landing |
| 38.74–40.90 | 36.60–38.77 | +2.14 | camera |
| 38.74–40.94 | 36.60–38.80 | +2.14 | camera, tray-pass, tray-shadow-pass |
| 38.74–40.97 | 36.60–38.83 | +2.14 | camera |
| 38.74–41.10 | 36.60–38.97 | +2.14 | book-pass, book-shadow-pass, book-soft-shadow-pass, room-pass, tray-pass, tray-shadow-pass |
| 38.84–40.51 | 36.70–38.38 | +2.14 | book-shadow-pass |
| 39.96–40.51 | 37.83–38.38 | +2.13 | book-soft-shadow-pass |
