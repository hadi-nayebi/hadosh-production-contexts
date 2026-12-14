# ALT opening 1 — hook first (row 8434, UALT-U01-1)

Default: approved Unit 1 v9 (`../unit-01-APPROVED-v9.pdf`, sha256
3900601ba7b6d3c8253f286332244753ce9d2b51b32db0f2bba6cb902ee13d98, Hadi
approved 100% 2026-12-12 18:26 EST) keeps playing. This is one reasoned
alternate for the A/B circles; it never blocks on Hadi's pick and never
silently replaces the default. Voice: Ravi TTS only for the changed lines
(no clone voice until Hadi calls the final run, 2026-12-13 17:32).

## The one change

Payoff image before the question, then the task. Only B001–B002 change;
B003–B008 and the B009 hinge ("Let's try the simplest thing.") are
word-for-word and move-for-move the approved unit, so the variant rejoins
exactly where the default does and the total stays 40.09 s (0 s delta,
inside the ±5 s budget).

| Beat | Default (approved v9) | ALT-1 (hook first) |
|---|---|---|
| B001 | "Have you ever wondered how a language model turns words into numbers without losing their meaning?" WORDS/NUMBERS land on their spoken words, 0.00–4.62 s | 0.00–1.10 s silent payoff: bench lamp up, LANGUAGE MODELS sign lights, WORDS curls into "1, 2, 3…" carrying its green colour. Then, 1.10–4.62 s: "A language model turns words into numbers — without losing their meaning." Sign dims back down as the line ends |
| B002 | "Suppose I gave you every word in English, and asked you to do one thing." 5.30–8.88 s | "How? Suppose I gave you every word in English, and asked you to do one thing." Same pages-turn / ENGLISH landing |
| B003–B008 | approved | unchanged |
| B009 | rejoin hinge | unchanged, outside the variant container |

Pace (syllables over speech, band 4.8–5.4): B001 alt = 18 syllables /
3.52 s speech (1.10–4.62) = 5.11 syl/s. B002 alt = 19 syllables /
3.58 s (5.30–8.88) = 5.31 syl/s. Both are targets for the Ravi TTS takes
in the ALT-ADD rows; the take is measured, never time-stretched.

## Why — purpose and retention reasoning

Unit 1's job on YouTube is to hook in the first seconds and pose the
question the film answers (row 8434 lens: hook-first). The approved
opening spends its first 1.9 s on "Have you ever wondered how a language
model…" over a still workshop before anything lands; the payoff objects
(WORDS, NUMBERS) arrive at 2.30/2.93 s and the LANGUAGE MODELS sign not
until 28.77 s (`../desc_v4.json` P01–P02, P10; `../STRENGTHS_WEAKNESSES.md`
strengths 1 and 5). ALT-1 shows the destination first — sign lit, a word
visibly becoming numbers with its colour (meaning) carried across — and
only then asks "How?", turning the question into a gap the viewer already
wants closed.

Outside source: YouTube's own audience-retention report names the first
30 seconds "Intro" — the percentage of viewers still watching after
0:30 — and a high Intro is read as the opening matching the title and
thumbnail promise, with the standard fix for a weak Intro being to bring
compelling content forward (summarised from YouTube Help in
https://narrationbox.com/blog/why-viewers-drop-off-after-30-seconds-youtube
and https://www.teleprompter.com/blog/youtube-audience-retention, both
checked 2026-12-13). The preview/payoff hook — show the result, then the
context — is the same pattern those guides and the YouTube Creator
Playbook's "start with something that will immediately grab attention"
guidance point to (https://monitoryt.com/blog/youtube-video-hooks).
ALT-1 is exactly that shape applied to our own payoff image, not a new
gimmick: every object in the hook already exists in the approved unit.

ARC cite: ARC-1 Opening ("its own camera move", B001–?, split point OPEN)
in `plans/context/HADI_ARC_20261211-1635.md` (src: hadi-chat 2026-12-11
16:35 ARC-1), handing to ARC-2 1D at the tray. ALT-1 serves ARC-1 by
posing the opening question as a shown transformation; it also answers
`../STRENGTHS_WEAKNESSES.md` weakness 2 — "without losing their meaning"
is never pictured in the default — by making the colour-carrying curl
the first thing seen. Strengths protected: WORDS-from-book and
NUMBERS-from-computer still land on their spoken words (now inside the
payoff), the curl-arrow transformation (strength 2) is promoted, not
removed, and the empty-tray rejoin (strength 6) is untouched.

## Risks, named

1. Spoiler: lighting the sign at 0 s spends the B007 reveal (28.77 s).
   Mitigation written into the panels: the sign dims after B001 and
   B007 relights it on "language" as approved — a recall pulse, not a
   first reveal. If Hadi prefers, ALT-ADD-B001 can keep the sign dark
   and hook on the curl alone; that is a one-value JSON change.
2. A statement opener can read flatter than a question. The "How?" at
   B002 is the counterweight; it is also the A/B-testable difference.
3. Silent first 1.10 s: motion (lamp, sign, curl) carries it; if the
   Intro metric were ever measured worse, the speech start is one JSON
   value to move earlier.

## How it would be judged

Not by opinion: the A/B circles (playbooks/ALT.md) put default and
hook-first side by side in the player; if ever published as a test, the
Intro retention number (viewers still watching at 0:30) is the metric
the outside sources above define. Until Hadi picks, `decided: null`
and the default plays.

## Files

- `unit-01-storyboard-ALT-1.pdf` — alternate unit PDF in the approved
  Unit 1 format (PANEL_SPEC: A4 landscape, 2×2, ≤2 balloons/panel).
  P01/P02 visuals are NEW VISUAL (not yet in film): proposed panels
  built from our own player frames p10 (sign lit) and p04 (curl arrow),
  labelled as such in the PDF; P03–P14 are the approved frames.
- `variants.proposed.json` — unit-scope variant group `alt-u01-1`,
  fork B001 / rejoin B009, in the VARIANTS.md shape
  (system/compiler/v2/VARIANTS.md). Proposed only: audio takes and
  nodes are owed by the ALT-ADD rows, and unit scope waits on row 8464
  (UALT-ABUNIT).
- ALT-ADD rows: 25222 (ALT-ADD-B001) and 25262 (ALT-ADD-B002), target
  `system/scenes/section-zero/alt-u01-1.json` on staging via
  stage_writer.py only.
