# ALT opening 2 — question first, cold open (row 8444, UALT-U01-2)

Default: approved Unit 1 v9 (`../unit-01-APPROVED-v9.pdf`, sha256
3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98, Hadi
approved 100% 2026-12-12 18:26 EST) keeps playing. This is one reasoned
alternate for the A/B circles; it never blocks on Hadi's pick and never
silently replaces the default. Voice: Ravi TTS only for the changed lines
(no clone voice until Hadi calls the final run, 2026-12-13 17:32).

## The one change

The question itself is the first thing that lands — no preamble, no
payoff image first (that is ALT-1, row 8434; ALT-2 differs in what lands
first). Speech starts at 0.10 s over a near-dark workshop; the room is
revealed under the question. Only B001–B002 change; B003–B008 and the
B009 hinge ("Let's try the simplest thing.") are word-for-word and
move-for-move the approved unit, playing 1.41 s sooner, so the task card
(B004, drops 14.71 s approved) arrives at ~12.79 s and the hinge ends at
38.68 s instead of 40.09 s.

| Beat | Default (approved v9) | ALT-2 (question first) |
|---|---|---|
| B001 | "Have you ever wondered how a language model turns words into numbers without losing their meaning?" 0.00–4.62 s, still workshop | "How does a language model turn words into numbers without losing their meaning?" 0.10–4.01 s; lamp/room reveal up under "language model", WORDS lands on "words", NUMBERS on "numbers" — approved landings, sooner |
| B002 | "Suppose I gave you every word in English, and asked you to do one thing." 5.30–8.88 s | "Suppose I gave you every word in English, and asked for one thing." 4.51–7.64 s; same pages-turn / ENGLISH landing |
| B003–B008 | approved | unchanged, 1.41 s sooner (task card ~12.79 s vs 14.71 s) |
| B009 | rejoin hinge | unchanged, outside the variant container |

Pace (syllables over speech, band 4.8–5.4): B001 alt = 20 syllables /
3.91 s speech (0.10–4.01) = 5.11 syl/s. B002 alt = 16 syllables /
3.13 s (4.51–7.64) = 5.11 syl/s. Both are targets for the Ravi TTS takes
in the ALT-ADD rows; the take is measured, never time-stretched.

## Why — purpose and retention reasoning

Unit 1's job on YouTube is to hook in the first seconds and pose the
question the film answers (row 8444 lens: question-first cold open).
The approved opening spends its first ~1.9 s on "Have you ever wondered
how a language model…" — a preamble about wondering — before the
question's content (words, numbers, meaning) arrives
(`../desc_v4.json` P01–P02; `../STRENGTHS_WEAKNESSES.md` strength 1).
ALT-2 cuts the preamble: the first word is "How", the full question is
posed by 4.01 s, and the workshop reveal happens underneath it instead
of before it. The tightened B002 then brings the viewer's task — and
the physical task card at B004 — almost two seconds sooner.

Outside sources (checked 2026-12-13): Loewenstein's 1994
information-gap theory holds that curiosity is triggered when a specific
question is posed but not answered — the gap between what we know and
what we want to know acts as a drive to close it (summarised in
https://kadapt.com/creator/learn/the-psychology-of-a-good-video-hook/
and https://www.sparkugc.com/resources/curiosity-hook-information-gap).
Question-hook guidance for YouTube openings makes the same shape
operational: the first sentence should confirm the click's promise and
open the question with no preamble or throat-clearing, because preamble
is what costs Intro retention (viewers still watching at 0:30)
(https://vidro.space/blog/youtube-video-hooks and
https://www.johnwhitefield.com/blog/youtube-hooks-first-30-seconds).
ALT-2 is exactly that shape with our own question: it is specific,
answerable by this film, and posed in the first second.

ARC cite: ARC-1 Opening ("its own camera move", B001–?, split point OPEN)
in `plans/context/HADI_ARC_20261211-1635.md` (src: hadi-chat 2026-12-11
16:35 ARC-1), handing to ARC-2 1D at the tray. ALT-2 serves ARC-1 by
posing the opening question first and letting the room arrive under it;
the reveal is the opening's own move, not a new camera move (that is
ALT-3, row 8454). Strengths protected: WORDS-from-book and
NUMBERS-from-computer still land on their spoken words (strength 1),
the curl-arrow transformation (strength 2) and card/pencil/fork
(strength 3) are untouched and sooner, and the empty-tray rejoin
(strength 6) is unchanged. It does not claim to fix weakness 2
("meaning" never pictured) — that is ALT-1's lens; ALT-2's bet is
purely speed-to-question and speed-to-task.

## Risks, named

1. Colder open: losing "have you ever wondered" loses warmth and the
   invitation to wonder along. Counterweight: "How does…" is still a
   direct question to the viewer, and B002's "Suppose I gave you…"
   restores the personal address by 4.51 s.
2. The reveal must not dim the WORDS/NUMBERS landings: lamp/room come
   up under "language model" and are fully up before "words", so the
   on-word landings (strength 1) read at full contrast. The ALT-ADD
   row carries this as a measurable node timing.
3. Tightened B002 ("asked for one thing") must still read as an
   invitation, not an order; if the Ravi take lands curt, the fallback
   is the approved B002 wording at the sooner start (one-line swap,
   pace re-measured).

## How it would be judged

Not by opinion: the A/B circles (playbooks/ALT.md) put default and
question-first side by side in the player; if ever published as a test,
Intro retention (viewers still watching at 0:30) plus time-to-task-card
are the metrics. Until Hadi picks, `decided: null` and the default
plays.

## Files

- `unit-01-storyboard-ALT-2.pdf` — alternate unit PDF in the approved
  Unit 1 format (PANEL_SPEC: A4 landscape, 2×2, ≤2 balloons/panel),
  score 70% computed from `consolidation_alt2.json` (fresh check +
  Noema cross-check + comic restyle of P01/P02 owed, named on cover).
  P01/P02 visuals are NEW VISUAL (not yet in film): proposed panels
  built from our own player frames p01/p02, labelled as such in the
  PDF; P03–P14 are the approved frames.
- `variants.proposed.json` — unit-scope variant group `alt-u01-2`,
  fork_beat B001 / rejoin_beat B009, compartment form: option beats
  carry `timing.hold_s` only, no stored fork/rejoin/length/start/end
  seconds, clips `{beat, at}` with Ravi TTS only, `src` on every beat
  (plans/context/JSON_COMPARTMENTS.md). Proposed only: audio takes and
  reveal nodes are owed by the ALT-ADD rows.
- ALT-ADD rows: 25897 (ALT-ADD-U01-2-B001) and 25937
  (ALT-ADD-U01-2-B002), target
  `system/scenes/section-zero/alt-u01-2.json` on staging via
  stage_writer.py only.
- `desc_alt2.json` + `build_alt2.py` (reproducible builder +
  compartment validator) in this folder.
