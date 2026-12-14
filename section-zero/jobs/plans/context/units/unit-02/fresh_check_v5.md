# Unit 2 v5 — fresh independent check of P8–P14 ("twice" token)

Checker: fresh subagent, 2026-12-13 ~21:40 EST. Looked at: panels_v5/p08–p14.jpg (full frames for P8 and P13, a crop sheet of all 7 at x540–1100/y300–620, a 3x zoom of the P13 link), PDF pages 3–4 rendered at 100 dpi, desc_v5.json moves + balloon_text for 8–14.
Pixel diff v5 vs panels_v3 (grey, |Δ|>25):
P8 2054 px bbox x738–904 y474–535 · P9/P10/P12 1769 px x737–905 y497–535 · P11 2054 px x738–904 y474–535 · P13 14545 px x388–1074 y187–587 (6626 px outside the box, all in x388–550 y187–395, which is the galleon boat and card dimming) · P14 3456 px x656–989 y497–587. Apart from P13's dimming, every panel has 0 changed px outside x560–1100 / y160–600.
The token bbox is identical in all 7 panels, so it never moves (this covers P10/P11).

| Panel | Verdict | Reason |
|---|---|---|
| P8 | CONFIRMED | “twice” with curly quotes, dark green serif in the numerals' ink, centred between 4 and 8 on the label row, touching nothing. It has the gold glow and 5 ticks (the pulse), and the bent rule doesn't reach it. Diff is limited to the token, glow and ticks. In the PDF the balloon sits top-left away from the token, there's 1 balloon, and the strip reads "P8 NEW VISUAL". |
| P9 | CONFIRMED | Token in the same spot with no glow or ticks (no pulse), clear of yacht/galleon cards and the rule. Diff is the token only. PDF has 1 balloon at the top, away from the token, and the strip reads "P9 NEW VISUAL". |
| P10 | CONFIRMED | Token bbox is identical to P9 while the cards are mid-trade, with no pulse. It doesn't touch the canoe/yacht/galleon cards. Diff is the token only. PDF has 1 balloon, top-left, and the strip reads "P10 NEW VISUAL". |
| P11 | CONFIRMED | Trade is done (galleon/yacht/canoe), the token is in the same place, and it pulses (glow + ticks). It's clear of the cards and the rule. Diff is the token, glow and ticks. In the PDF, 1 balloon at the top right holds both lines and doesn't cover the token; the strip reads "P11 NEW VISUAL". |
| P12 | CONFIRMED | Token in place with no pulse. The setting tool and 'anything' card above 8 stay well clear. Diff is the token only. PDF has 1 balloon, top-left, and the strip reads "P12 NEW VISUAL". |
| P13 | CONFIRMED | Token pulses (glow + ticks). The ink link arrow runs from under 4 to under 8, below the numerals, with a small gap from both glyphs in the 3x zoom (no touch). Galleon, yacht and anything cards are dimmed, and the rule and numerals are unchanged. The only diff outside the box is the galleon dim, which the moves call for. PDF has 1 balloon, top-right, clear of the token and link, and the strip reads "P13 NEW VISUAL". |
| P14 | CONFIRMED | Cards are gone. The token (no pulse) and the 4→8 link are present, with the rule and numerals unchanged. Diff is the token and link only. PDF has 1 balloon, top-left, clear of them, and the strip reads "P14 NEW VISUAL". |

Look check: no halos, jagged edges or compositing seams at panel or 3x zoom. The glow is soft and the colour matches the numerals.

Minor PDF defect (outside the 5 criteria, not about the token): the panel strips for P8, P13 and P14 are clipped at the panel's right edge. The end of "frame 62.80 s", "frame 80.70 s" and "frame 82.60 s" gets cut off. Recommend shortening the strip text or letting it wrap in the next build.

Result: 7/7 CONFIRMED
