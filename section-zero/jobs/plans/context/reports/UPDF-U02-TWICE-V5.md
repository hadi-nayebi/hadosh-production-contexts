---
id: UPDF-U02-TWICE-V5
row: 27177
status: done-unreviewed
updated: "2026-12-13 21:41"
---
# UPDF-U02-TWICE-V5: Unit 2 v5, quoted "twice" token (NEW VISUAL P8–P14)

Why: Hadi 21:23/21:25 — v4 showed nothing on screen for "twice" (B013–B015); his 2026-12-11 02:29 token order never reached the film.

Built: `context/units/unit-02/tools/twice_v5.py` composites `jobs/P051-T/twice_token@2x.png` (recoloured to ink (20,54,40); numerals' (30,73,52) measured 4.46:1 on the felt) onto the unchanged v4 comic frames at the P051-T box [731.5,493,181,47] (between numerals 4 and 8, on their baseline):
- P8 B013 "Eight is twice four": token appears + pulse (soft brass glow + ticks).
- P9 token stays. P10 labels trade, token and rule do not move. P11 "canoe is twice a yacht": pulse in place.
- P12 'anything' over 8, token stays. P13 "That 'twice' belongs to the numbers": pulse + ink link 4→8 under the numerals, word cards dimmed. P14 token + link hold, leave with the rule.
Every new panel's strip reads "P<n> NEW VISUAL". Nothing else changed: 18 panels, balloons, timing identical to v4.

Checks:
- Transcript: transcript_check_v5.md 13/13 beats MATCH, 0 defects, max 2 balloons/panel.
- Fresh check (different worker): fresh_check_v5.md 7/7 CONFIRMED; pixel diff confined to token region (P13 dim as described). Its one look note (strips P8/P13/P14 ran past the panel edge) fixed by compact strips, re-inspected.
- Contrast token vs felt: 5.78:1 average, 5.06:1 darkest.
- visual_gate PASS.

Score: 97.6 (raw = shown). Open: Noema cross-check covers 18/25 panels only (the 7 new ones not cross-checked, −1.4); Hadi 1%. Not a real 99 until Noema (or a second independent check Ravi accepts) covers P8–P14.

PDF: context/units/unit-02/unit-02-storyboard-v5.pdf = ~/workspace/your_files/section-zero/unit-02-storyboard-v5.pdf, 12,016,835 bytes, SHA-256 b07e4a918420ea08b0b6bae0efc36868c1f1562a592e41d0c106d6c34620e1fe (PDF not in the text commit).
Film: token not live; LAYER row after Hadi approves v5 (scene JSON untouched).
