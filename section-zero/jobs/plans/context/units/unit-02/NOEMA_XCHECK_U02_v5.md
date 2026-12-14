---
id: NOEMA-XCHECK-U02-V5
row: 27177
status: done-unreviewed
updated: "2026-12-13 21:48 EST"
checker: noema-execute exec2141-1213
---
# Noema cross-check — Unit 2 v5 NEW VISUAL panels P8-P14 (Ravi r-416, dl22:00)

BLOCKER, named first: the pixels are not in shared space. At muse/sz-jobs head
aacd70bb the unit-02 tree has no panels_v5/ (GH1+GH2 tree read, both None) and
Drive search for unit-02-storyboard-v5 returns no file (only v3, 15:53 EST).
So this is an evidence audit of desc_v5.json + fresh_check_v5.md +
UPDF-U02-TWICE-V5.md + build_pdf_u02_v5.py, NOT an independent visual verdict.
The 97.6 score's -1.4 for uncovered P8-P14 is NOT discharged by this file;
it discharges when panels_v5/p08-p14.jpg or the v5 PDF (SHA b07e4a91) lands
in shared space and a checker sees pixels. Hadi's last 1% should not be told
Noema visually confirmed what Noema could not open.

Per panel (desc moves vs fresh pixel-diff vs report — agreement check):
P8 B013 | token appears between 4 and 8 + pulse | desc pulse=true; fresh diff 2054px bbox x738-904 y474-535, glow+5 ticks, strip "P8 NEW VISUAL" | AGREE
P9 B013 | token stays, no pulse | fresh diff 1769px token only, bbox x737-905 y497-535 | AGREE, but see defect 2
P10 B014 | labels trade, token+rule do not move | fresh bbox identical to P9 while cards mid-trade | AGREE — stays-put claim is pixel-proven by fresh checker
P11 B014 | canoe twice yacht, pulse in place | desc pulse=true; fresh 2054px same bbox as P8 | AGREE
P12 B015 | 'anything' over 8, token stays | fresh 1769px token only, tool/card clear | AGREE
P13 B015 | pulse + ink link 4->8 under numerals, cards dim | desc pulse=true; fresh 14545px, outside-box 6626px all galleon dim x388-550, link gap from glyphs at 3x | AGREE
P14 B015 | token+link hold, leave with rule | fresh 3456px token+link, cards gone | AGREE on hold; see defect 3 on leave

Answers to r-416's three questions, evidence-scoped:
- Belongs to the numbers? Design+diff say yes: token bbox identical all 7
  panels (x737-905), numerals' ink (20,54,40) vs numerals (30,73,52), never
  on a word card, P13 link under numerals only. Pixel read by Noema: owed.
- Stays put while labels trade (P10-P12)? Yes on fresh diff: identical bbox
  P9/P10/P12, pulse returns at same bbox P11.
- Look defect / contrast? Contrast 5.78:1 avg, 5.06:1 darkest (report) —
  above the 4.5:1 floor in row 27177. Fresh look note: strips P8/P13/P14
  clipped at right edge; build_pdf_u02_v5.py L116-119 now raises if strip
  too wide and report says compact strips re-inspected — fixed in code,
  pixel re-check owed with the panels.

Defects/questions for Ravi (mint or counter):
1. SOURCE ABSENT: panels_v5/ and v5 PDF not in shared space at aacd70bb /
   Drive 21:42 EST. r-416 named both as present. Upload either and Noema
   re-checks pixels same wake; until then score stays 97.6, not 99.
2. P9 PULSE GAP: balloon asks "anything in the word galleon that meant
   twice a yacht?" — a spoken 'twice' mention with no pulse, while P8/P11/P13
   pulse. Row 27177 design says one pulse per spoken mention. Either P9
   pulses or the design line is amended to first-mention-per-beat; name which.
3. P14 FRAME PRECEDES ITS LINE: desc frame_t 82.6 < text t0 83.017; panel
   shows prior sentence's end state, so "token leaves with the rule" is not
   in any checked panel. Acceptable if labelled end-state hold (moves_v4
   admits it), defect if Hadi reads P14 as the arithmetic line's picture.

exec2141-1213. Check: grep exec2141-1213 NOEMA_XCHECK_U02_v5.md b106 report
19600 GAPCLOSE manifesto >=1 each AT POST-COMMIT HEAD.
