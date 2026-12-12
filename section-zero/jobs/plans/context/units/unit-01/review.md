# Unit 1 comic-collage PDF — different-worker review (r-107 E)

Reviewer did not build the PDF. Read `preview/page-1.png`–`page-5.png`
visually, `transcript-beats.md`, `frame-comparison.md`; spot-checked source
frames `b001-handoff-5.27s`, `b002-middle-7.33s`, `b004-middle-15.33s`,
`b006-handoff-23.30s`, `b007-handoff-30.63s`,
`b009-entry-35.30s-lets-try.png` against their panels.

## Verdict: FAIL

Not 11/11 CONFIRMED. Balloon wording is exact in all 11 panels and no
title/unit/page/beat/newspaper label appears on collage pages, but one panel
shows a prop the beat file says does not exist, two named effects are absent
from the chosen stills (LLM reveal, curl arrow), several effects are barely
legible at panel scale, SFX words are extra non-transcript text, and the
description pages contain one factual error (CRT in hinge panel). Fixes below.

## Per-panel table

| panel | frame identity / undistorted | balloon vs transcript-beats.md | effect visible? | occlusion | verdict |
|---|---|---|---|---|---|
| 1.1 B001 entry 0.00s | Correct: closed book left, blank teal CRT right; 16:9, no stretch | "Have you ever wondered how a language model" — exact part 1/3 | Pre-reveal state correct; no effect yet (by design) | Shelves only | CONFIRMED |
| 1.2 B001 middle 2.63s | Correct still; undistorted | "turns words into numbers" — exact part 2/3 | Book open ✓; WORDS drop ✗ barely legible, tiny behind book; LLM on CRT ✗ CRT still blank teal (reveal ~1.5–2.0s per transcript-beats B001) | Balloon tail near WORDS; WORDS lost by scale/book, not balloon | OFF |
| 1.3 B001 handoff 5.27s | Matches source frame exactly (spot-checked); undistorted | "without losing their meaning?" — exact part 3/3; concat. of 1.1–1.3 = exact B001 line | WORDS+NUMBERS settled ✓; **MEANING prop settled on table — transcript-beats B001: "No MEANING prop in B001 — do not draw one"**; LLM still absent (blank CRT) | Shelves only | NEW (MEANING) / OFF |
| 1.4 B002 middle 7.33s | Matches source (spot-checked): ENGLISH raised left of open book, WORDS front-right; undistorted | "Suppose I gave you every word in English, and asked you to do one thing." — exact incl. comma | ENGLISH present but reads settled on table, not flying; dictionary page-turn not shown; NUMBERS exit ✓ (absent) | Shelves only | OFF (fly not shown) |
| 2.1 B003 middle 11.97s | Correct; undistorted | "Turn each word into numbers in such a way that a computer could understand what they mean." — exact | WORDS → "1, 2, 3…" centre ✓; **green curl arrow MISSING** (already faded by 11.97s; transient 10.2–11.4s) | Shelves only | OFF (arrow missing) |
| 2.2 B004 middle 15.33s | Matches source (spot-checked): card+pencil centre-right; undistorted | "Where would you begin?" — exact | Card+pencil visible but small; drawn squiggle barely legible at panel scale | Shelves only | OFF (weak) |
| 2.3 B005 handoff 19.57s | Correct; undistorted | "At a few points, we will stop just where that idea runs into trouble." — exact | Pencil fork: card visible, two dashed branches illegible at preview/panel scale | Shelves only | OFF (weak) |
| 2.4 B006 handoff 23.30s | Matches source (spot-checked); undistorted | "Before the answer appears, try to find the next move." — exact final/live wording (oned variant flagged OPEN p.5 ✓) | CRT fork ✓ small green fork in CRT glass; tabletop fork card ✓ | Shelves only | CONFIRMED |
| 3.1 B007 handoff 30.63s | Matches source (spot-checked); undistorted | "Starting with what you already know about words and numbers, you can discover some of the reasoning behind the language model that researchers at Google built." — exact final wording (oned/voice "transformers" flagged OPEN ✓) | TRANSFORMER sign ✓ legible below balloon; "Google" on CRT ✓; WORDS/1,2,3…/card ✓ | Balloon bottom crowds TRANSFORMER but does not cover it | CONFIRMED |
| 3.2 B008 middle 32.97s | Correct; undistorted | "And the picture you develop here will be one of our tools throughout the rest of the series." — exact | Table clear ✓ closed book left, blank CRT right, bare centre; tray not yet (correct for 32.97s) | Shelves only | CONFIRMED |
| 3.3 B009 hinge 35.30s | Matches source (spot-checked): closed book left, celadon tray centre, **no CRT/computer in frame**; undistorted | "Let's try the simplest thing." — exact B009 opening sentence | Hinge tray ✓ static wide, before camera push ✓ | Shelves only | CONFIRMED as panel; description of it wrong (below) |

Count: 5 CONFIRMED, 5 OFF, 1 NEW/OFF. Balloon spelling/punctuation exact
11/11 (incl. B002 comma, B009 apostrophe, B006/B007 final-wording variants).

## Extra text / SFX

- No titles, unit/page/beat labels, captions, or newspaper text on collage
  pages 1–3 ✓.
- Extra non-transcript text present: SFX bursts DROP! (1.3), FLY! (1.4),
  DRAW! (2.2), FORK! (2.3), CLEAR! (3.2). Minimal (5 words, comic style)
  but they are extra text under a strict transcript-only rule, and FLY!/DRAW!
  label effects the stills do not actually show in motion. Needs Hadi/Ravi
  ruling: keep as sanctioned SFX or remove.

## Description pages 4–5

- Lines exact for B001–B008 + B009 hinge, matching transcript-beats.md
  (final wording for B006/B007) ✓.
- Cites match transcript-beats.md (src/B001.md:17,117-127 … src/B009.md:18-33,40;
  final_script.json lines) ✓, though B002/B005 cite lists are shortened
  (B002 omits :127-135 push-in; B005 omits :109-121) — minor.
- Times are rounded chapter spans ([0.0-5.3s] … [30.7-35.3s]), not the
  speech times in transcript-beats.md (e.g. B004 speech 14.64–15.42 shown as
  [14.6-16.1s]; B007 speech 23.96–30.88 shown as [23.3-30.7s]) — not labelled
  as chapter vs speech; minor, could mislead.
- **Error:** p.5 B009 hinge row says "closed book left, celadon tray centre,
  CRT right" — source frame and panel 3.3 have no CRT. Fix description.
- OPEN items present ✓ all five: boundary/B009 hinge, B006 variant, B007
  variant/no clean take, pending Ravi live-player renders/no mid-motion
  frames, B001 MEANING conflict. None silently resolved ✓.

## Defects by severity

1. **Major — 1.3 MEANING prop** contradicts beat file ("no MEANING prop in
   B001"). Either replace still with a frame without MEANING (live-player
   render) or get Hadi/Ravi ruling that oned still supersedes beat file;
   keep OPEN flag until then. Do not present as settled.
2. **Major — LLM reveal absent** in 1.2/1.3 (CRT blank throughout B001)
   though description p.4 claims "CRT reveals LLM". Pick a still with LLM
   visible or correct description/panel choice.
3. **Major — curl arrow missing** in 2.1 (words→numbers link is the beat's
   point). Use a ~10.2–11.4s frame with arrow, or accept words→count
   tableau explicitly.
4. **Minor — weak effects:** WORDS in 1.2, ENGLISH flight in 1.4, pencil
   squiggle 2.2, fork branches 2.3 illegible/small at panel scale. Mid-motion
   live-player frames (already OPEN) or larger crop would fix; SFX words
   currently substitute for visible motion.
5. **Minor — description error:** remove "CRT right" from B009 hinge row p.5;
   label times as chapter spans or use speech times; restore full B002/B005
   cites.
6. **Ruling needed — SFX extra text** DROP/FLY/DRAW/FORK/CLEAR vs
   transcript-only collage rule.

PASS requires: MEANING resolved, LLM + arrow shown or explicitly waived,
description CRT fix, SFX ruled sanctioned — then re-review changed panels.
