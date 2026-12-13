# Unit 7 (B066–B068, provisional) — STANDARDS for the PDF/builders

Row 10284 LEARN-UNIT07-STANDARDS (Learning), 2026-12-12 23:47 EST.
**Boundary status:** Hadi confirmed only that Unit 7 **opens at B066**
(2026-12-12 23:29). The B066–B068 extent in `unit-07.json` is **NOT
confirmed** with Hadi (its own `maturity` field: "old 21-unit map boundary,
NOT discussed with Hadi", renumbered unit-11→unit-07); `unit-07/` holds only
`unit-07.json` — **no transcript file exists**. Narration below is therefore
measured from the beat files' first `- **narration**:` lines (B066.md:24,
B067.md:21, B068.md:21, all `src: none — maturity: raw`), not from a locked
transcript. This file never edits the PDF/JSON/beat files; Hadi's decisions
win over every number below; no wording cuts are proposed.

## 1. Measured state today: nothing measured yet (verified this run)

- **0 BREACH rows for B066–B068** in `plans/knowledge/BREACHES.md`
  (generated 2026-12-12 22:48 EST): fresh `grep -cE 'B06[6-8]'` = **0**.
  That is absence of measurement, not a pass.
- Beat files carry only `## STANDARDS TARGETS`, no measured `## STANDARDS`
  section: B066.md:186, B067.md:202, B068.md:127 (grep `## STANDARDS`,
  this run; the only other hits are recount notes quoting those headers,
  B067.md:728, B068.md:588).
- So no breach here has a builder row yet; the flags below are the input for
  creating them once the unit is built/measured on staging.

## 2. Narration measured (script, this run)

Method: words/chars on the spoken line only. Syllables = vowel-group count
per word, silent-e dropped (estimate, ±5% — e.g. it counts "homes"/"helped"
as 2); speech seconds = syllables ÷ 4.8–5.4 syl/s (house pace band,
PACING.md), mid @5.1; CPS speech-only = chars ÷ mid speech if one caption
card held the full line over speech only; CPS over min beat =
chars ÷ (mid speech/0.75); cards = max(⌈mid speech/7⌉, ⌈chars/84⌉);
sentences = [.?!] count; min beat = mid speech/0.75 (≤75% density).
CPS caveat: splitting a line into cards does **not** lower CPS; only holding
cards longer (into the pauses) or fewer chars does.

| Beat | words | chars | syl | speech s @4.8–5.4 (mid @5.1) | CPS speech-only | CPS over min beat | cards (7 s / 84 ch) | sentences | min beat s (speech/0.75) |
|---|---|---|---|---|---|---|---|---|---|
| B066 | 22 | 101 | 28 | 5.2–5.8 (5.5) | 18.4 | 13.8 | 2 (1/2) | 2 | 7.3 |
| B067 | 15 | 85 | 21 | 3.9–4.4 (4.1) | 20.6 | 15.5 | 2 (1/2) | 2 | 5.5 |
| B068 | 15 | 71 | 16 | 3.0–3.3 (3.1) | 22.6 | 17.0 | 1 (1/1) | 1 | 4.2 |

Unit total (provisional B066–B068): 52 spoken words, ~12.7 s speech at
5.1 syl/s; min film time at ≤75% density ≈17.0 s plus between-beat gaps.
Cross-check vs beat-file take timings already recorded: B066 101 chars /
5.74 s = 17.6 CPS (B066.md STANDARDS TARGETS), B067 85 / 4.07 s = 20.9 CPS,
B068 71 / 4.64 s = 15.3 CPS — the estimate and the takes agree on B066/B067;
B068's recorded take is slower than the 4.8–5.4 estimate, so its CPS flag
below must be re-measured on the actual placed take before any ATOM row.

### HARD flags (caps: caption ≤7 s/card, CPS ≤20 cap / ≤17 target LEGIBILITY.md L3–L4; 1–2 sentences/beat, flag ≥4 ATTENTION.md; new term + ≥0.6 s pause NARRATION.md)

- **Caption time >7 s if one card/beat:** none — longest mid speech is
  B066 5.5 s. The 7 s cap does not bind in this unit.
- **Cards by chars (84/card):** B066 101 chars → **≥2 cards** (split at the
  sentence break: "…local map again." / "We can compare homes…"); B067
  85 chars → **≥2 cards** (split recall sentence from the question:
  "Speed helped us tell boats apart." / "What third property…?"). B068
  71 chars → 1 card suffices by chars and by time.
- **CPS >20 cap (speech-only, one card):** B067 20.6 (take-measured 20.9 —
  confirmed flag), B068 22.6 by estimate but 15.3 on the recorded take
  (unconfirmed — re-measure placed take). B066 18.4 = WARN band (17–20).
  All three fall to ≤17.0 over the min beat, so the fix is card hold into
  the pauses, never faster voice or cut words.
- **Sentences:** B066 2, B067 2, B068 1 — all inside the 1–2 band, no
  attention flag. B067's question is the unit's key idea: it earns the
  ~1.2 s key-idea hold after it (below), not a split.
- **New-term ≥0.6 s pause required:** B066 "local map" (recall of the boats'
  move — keep ≥0.6 s after "again." before the floor-area/age sentence
  loads the axes) and B068 the material set "Wood, brick, and stone"
  (≥0.6 s after "stone" before "can be sorted…" names the axis, so the
  three materials land as one grouped set first).

## 3. Targets the PDF/builders must carry

- **13 arrows, second 2D→3D lift** (Hadi thirteen-arrow rule; SPACE3D.md
  std.space3d.arrows): B066 is the houses' repeat of the boats' lift — the
  local space at the house-arrow tip shows **13 arrows**, 5–8 labels
  (later-unit band), ≤6 labels readable at once (CLUTTER.md rule 3).
  Known defect to not copy: the cut shows **12 rays** at B068
  (B068.md:62,119 per its STANDARDS TARGETS) — build 13, never 12.
  0 labelled tips occluded; rays ≥10 px, axes/leaders ≥4 px at 720p;
  ≥2 depth cues; camera FOV/distance in JSON.
- **Floor area / age first, then material:** B066 labels only the two named
  axes — "floor area" (2 words) and "age" — plus ≤4 cued homes; never label
  all 13 homes at once (CLUTTER: ≤4 at a glance, ≤8 chunks/frame). Home
  instances arrive as one grouped set (B066 already spends its ≤3–4 new
  things on map + two axes). B067 introduces **only** the third-property
  question: do not pre-reveal materials here or B068's reveal is spent;
  dim/drop the held map to one chunk while the question lands (no speed/
  boat inset + full map + question text together = >8 chunks).
- **Material labels wood/brick/stone (B068):** three labels, each 1 word,
  ≤20 chars, cap ≥34 px target (27 px floor) at 720p, persistence
  ≥0.83 s (LEGIBILITY.md L1/L6/L7), ≥1 cap-height clear space between
  neighbours, inside the 5% safe area and out of the bottom 12%.
  Materials arrive as **one grouped set** + the chosen third axis only —
  wood+brick+stone+price+durability as five separate novelties breaks the
  ≤3–4 new-things budget; durability stays spoken-only unless Hadi says
  otherwise, and if ever labelled it is "durability" (1 word), never
  "how long they last" (4 words, breaks L6).
- **Entry sync:** every visual entry/move starts **≥0.2 s before** the word
  that names it and settles before it is spoken (SYNC.md rule 6): floor-area
  axis before "floor area", age axis before "age", each material before its
  name, third axis before "price". Pulse peak −40..0 ms vs stressed
  syllable (target −20 ms), one pulse per onset, peaks ≥0.5 s apart —
  B068's wood/brick/stone pulses must be spaced to satisfy this, not fired
  as a triple.
- **Density ≤75%:** beat duration ≥ speech/0.75 — B066 ≥7.3 s, B067 ≥5.5 s,
  B068 ≥4.2 s. Fix density with pauses/placement, never by slowing the
  voice out of 4.8–5.4 syl/s or time-stretching.
- **Gaps 0.6–1.2 s** between lines (target 0.8–1.0 s; PACING.md); ~1.2 s
  key-idea hold after B067's question. Recorded cut gaps around this unit
  exceed the cap — B066→B067 1.45 s, B067→B068 1.64 s, B068 out 1.69 s —
  and the beat files record them already tagged deliberate (key-idea hold /
  question-breath / held beat, GAPCLOSE rows 6550/6591); keep the tags in
  JSON `why` or tighten — an untagged gap >1.2 s is a defect. At the unit
  boundary itself (camera lift into the house local map) PACING rule 3
  allows 1.5–2 s, tagged.
- **Captions:** ≤17 CPS target / 20 hard cap, ≤7 s and ≥0.83 s per card,
  ≤42 chars/line, 2 lines; card counts per §2 (B066 ≥2, B067 ≥2, B068 1),
  cards held into the pauses so CPS lands at the over-min-beat values
  (13.8 / 15.5 / 17.0), not the speech-only ones.
- **Labels:** ≤3 words / ≤20 chars, ≥0.83 s persistence (above); axis labels
  at their tips (3/3 axes named once the third axis lands in B068).
- **Beat length:** 2–10 s flag (TRANSITIONS.md) — all three min beats
  (7.3 / 5.5 / 4.2 s) sit inside the band; no internal-change requirement.

## Exemptions (Hadi wins)

Unit 7's opening at B066 and the boats→houses mirror (floor area, age, then
material as the third property) are Hadi's structure (ARC-9; confirmed
opening 2026-12-12 23:29); the B066–B068 extent is unconfirmed, so if Hadi
moves the boundary this file is re-measured, not defended. Where a cap and
his wording/structure conflict, the build absorbs it (card splits, holds,
placement, grouping) and the doc number is what gets revisited. No number
above proposes cutting or rewording a line.
