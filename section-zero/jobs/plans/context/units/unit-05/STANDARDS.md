# Unit 5 (B049–B056) — STANDARDS for the PDF/builders

Row 9868 LEARN-UNIT05-STANDARDS (Learning), 2026-12-12 22:16 EST. Unit boundary confirmed
21:15; measured against transcript v8 proposed 22:01
(`plans/context/units/unit-05/TRANSCRIPT_v8.md`, 11 beats incl. new B049a/B052a/B053a,
B055 merged). This file never edits the PDF/JSON/beat files/transcript; Hadi's decisions
win over every number below (boatness setup richness, local-origin naming — never cut
them to satisfy a band).

## 1. Measured state today: nothing measured yet

- **0 BREACH rows for B049–B056** in `plans/knowledge/BREACHES.md` (generated 2026-12-12
  18:50 EST): `grep -n "B049|…|B056"` = 0 hits. That is absence of measurement, not a pass.
- Beat files `plans/context/B049.md`…`B056.md` each carry only `## STANDARDS TARGETS`
  (B049:507, B050:431, B051:230, B052:231, B053:301, B054:198, B055:206, B056:322);
  `grep "^## STANDARDS$"` over all eight = 0 hits — no measured `## STANDARDS` section.
  New beats B049a/B052a/B053a have no beat file at all.
- Pending Learning ATOM rows covering B049–B056 (front matter only, family ATOM):
  **none pending**. The only ATOM row in range is 6228 ATOM-B049-RAY-WIDTH (withdrawn).
  So no breach here has a builder row yet; the flags below are the input for creating them
  once the unit is built/measured on staging.

## 2. v8 transcript measured (script, this run)

Method: words/chars counted on the spoken line (B055's parenthetical picture note excluded);
syllables = vowel-group count per word, silent-e dropped (estimate, ±5%); speech seconds =
syllables ÷ 4.8–5.4 syl/s (house pace band, PACING.md); CPS = chars ÷ speech seconds at
5.1 syl/s if one caption card held the full line over speech only; sentences = [.?!] count.
CPS caveat: a card held over the whole beat (speech + pauses, §3 min beat) reads lower —
last column. Splitting a line into cards does **not** lower CPS; only holding cards longer
(into the pauses) or fewer chars does.

| Beat | words | chars | syl | speech s @4.8–5.4 (mid @5.1) | CPS speech-only | CPS over min beat | sentences | min beat s (speech/0.75) |
|---|---|---|---|---|---|---|---|---|
| B049 | 24 | 137 | 35 | 6.5–7.3 (6.9) | 20.0 | 14.9 | 3 | 9.2 |
| B049a | 8 | 43 | 10 | 1.9–2.1 (2.0) | 21.9 | 16.1 | 1 | 2.6 |
| B050 | 21 | 111 | 28 | 5.2–5.8 (5.5) | 20.2 | 15.1 | 2 | 7.3 |
| B051 | 27 | 137 | 32 | 5.9–6.7 (6.3) | 21.8 | 16.3 | 3 | 8.4 |
| B052 | 26 | 143 | 34 | 6.3–7.1 (6.7) | 21.4 | 16.0 | 4 | 8.9 |
| B052a | 22 | 121 | 28 | 5.2–5.8 (5.5) | 22.0 | 16.5 | 3 | 7.3 |
| B053 | 22 | 113 | 25 | 4.6–5.2 (4.9) | 23.1 | 17.3 | 2 | 6.5 |
| B053a | 51 | 266 | 69 | 12.8–14.4 (13.5) | 19.7 | 14.8 | 5 | 18.0 |
| B054 | 26 | 136 | 31 | 5.7–6.5 (6.1) | 22.4 | 16.7 | 3 | 8.1 |
| B055 | 70 | 370 | 88 | 16.3–18.3 (17.3) | 21.4 | 16.0 | 9 | 23.0 |
| B056 | 25 | 139 | 36 | 6.7–7.5 (7.1) | 19.7 | 14.7 | 2 | 9.4 |

Unit total: 322 words, ~82.9 s speech at 5.1 syl/s; min film time at ≤75% density ≈110 s
plus between-beat gaps.

### HARD flags (caps: caption ≤7 s/card, CPS ≤20 cap / ≤17 target LEGIBILITY.md L3–L4;
1–2 sentences/beat, flag ≥4 ATTENTION.md; new term + ≥0.6 s pause NARRATION.md)

- **Caption time >7 s if one card/beat:** B053a 13.5 s and B055 17.3 s (mid) — certain;
  B049 (6.9), B052 (6.7), B056 (7.1) — borderline, breach at slow end of pace band.
- **B055 split quantified:** 370 chars / 17.3 s speech → **≥3 cards** by the 7 s cap
  (⌈17.3/7⌉), **≥5 cards** by 84 chars/card (2 lines × 42, Netflix TTSG via LEGIBILITY.md).
  Split at sentence boundaries, ~2 sentences/card; the "boatness" card must not share with
  the dictionary sentences (new-term pause, below).
- **B053a split quantified:** 266 chars / 13.5 s → **≥2 cards** by 7 s cap, **≥4 cards**
  by 84 chars/card. Natural split: distant-origin sentence / local-map sentences / tips line.
- **CPS >20 cap (speech-only, one card):** B049a 21.9, B050 20.2, B051 21.8, B052 21.4,
  B052a 22.0, B053 23.1, B054 22.4, B055 21.4; B049 at cap 20.0. All fall to ≤17.3 if cards
  are held over the §3 min beat — so the fix is card hold into pauses, never faster voice
  or cut words. B053 (17.3 over min beat) stays just over the 17 target: hold its card
  ≥6.6 s or accept WARN.
- **>2 sentences:** B049 3, B051 3, B052 4, B052a 3, B053a 5, B054 3, **B055 9**. B052/B053a/
  B055 are ≥4 = attention flag. This is a build instruction (internal visual change / card
  split per sentence group), **not** a wording-cut order — B055's 9 sentences are Hadi's
  boatness setup (21:31–21:56) and stay.
- **New-term ≥0.6 s pause required:** B052 "perpendicular" (also key-idea hold after
  "In here, there is."), B052a "origin … much, much farther away" (reveal hold ~1.2 s),
  B053a "distant origin" / "local origin" (first naming of each), B055 "boatness"
  (≥0.6 s before and after the naming sentence; the merged setup follows straight on per
  Hadi 21:56, so the pause is placement, not a beat split).

## 3. Targets the PDF/builders must carry

- **13 arrows, 5–8 labels** (later-unit band, SPACE3D.md; early units label all 13):
  every local-space view in B049–B056 shows 13 arrows; label only the 5–8 the line names.
  0 labelled tips occluded; grouped fan = one chunk only if it arrives/named as one set.
- **Entry sync:** every visual entry/move starts **≥0.2 s before** the word that names it
  and settles before it is spoken (SYNC.md); pulse peak −40..0 ms vs stressed syllable.
- **Density ≤75%:** beat duration ≥ speech/0.75 — per-beat minimums in the table's last
  column (B055 ≥23.0 s, B053a ≥18.0 s, B049a ≥2.6 s …). Fix density with pauses/placement,
  never by slowing the voice out of 4.8–5.4 syl/s or time-stretching.
- **Gaps 0.6–1.2 s** between lines (target 0.8–1.0 s; PACING.md); ~1.2 s key-idea hold
  after B051's question, B052a's reveal, B055's naming. Untagged gap >1.2 s = defect.
- **Captions:** ≤17 CPS target / 20 hard cap, ≤7 s and ≥0.83 s per card, ≤42 chars/line,
  2 lines; card counts per §2 (B055 ≥5, B053a ≥4, others ≥2 by chars except B049a 1).
- **Labels:** ≤3 words / ≤20 chars, ≥0.83 s persistence (B055's proposed handwritten
  "made-up word" side note = 2 words, inside; it is a label, not a caption card).
- **Beat length:** 2–10 s flag (TRANSITIONS.md) — B053a (~18 s min) and B055 (~23 s min)
  exceed it by design (Hadi's reveal + setup); each needs internal visual changes at least
  every ~7 s (card splits above double as those changes), tagged deliberate in JSON `why`.

## Exemptions (Hadi wins)

Boatness setup richness and local/distant-origin naming are Hadi decisions (21:31–22:01);
no number above proposes cutting, shortening or re-splitting them. Where a cap and his
wording conflict, the build absorbs it (card splits, holds, placement) and the doc number
is what gets revisited.
