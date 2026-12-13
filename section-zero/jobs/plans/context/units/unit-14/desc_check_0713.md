# Unit 14 — desc/anchor check 2026-12-13 07:13–07:20 EST (UPDFCTX-U14-0713, row 12958)

Snapshot: TRANSCRIPT_LOCKED.md (v4, Hadi locked 06:58), unit-14.json
(container 07:04, 11 beats B106–B107.4), STANDARDS.md (v4 numbers),
PROMPTS.md (07:13, row 12850 builder active in v1work/ at check time).
No desc_v*.json, consolidation*.json, panels, appendix or PDF existed
in units/unit-14/ at check time — builder defects below are owed
items, not faults in a landed desc.

## Gates run (exact output)

- `consolidation_check.py units/unit-14` → exit 1, 1 defect:
  "no consolidation*.json in units/unit-14 (no score to quote)".
- `transcript_check.py units/unit-14` → exit 1:
  "missing desc in units/unit-14" (no desc_v*.json to check yet).
- `consolidation_check.py units/unit-11` → exit 1, 2 defects:
  (1) "STALE: keepout: desc_v1.json 17/17 panels missing keepout
  (balloon placement unmeasured)"; (2) "consolidation_v1.json:
  internal version v0 != filename v1 (copied-forward consolidation,
  score is not this version's)" — consolidation_v1.json carries no
  internal "version" field, so no v1 score may be quoted from it.
- `transcript_check.py units/unit-11` → exit 0:
  "27 sentences, 17 panels desc_v1.json, 0 defects
  (TRANSCRIPT_LOCKED.md)".

## Unit 14 anchor table — 11/11 beats, 15/15 sentences verbatim

Every locked sentence appears verbatim in its beat file, in the
sourced unit-14 anchor row citing TRANSCRIPT_LOCKED.md by line
(anchor rows landed by UNIT14-LOCK row 12830; re-measured here by
exact string match, no drift found, no beat file missing):

| Beat | Locked line | Sentences verbatim in beat file |
|---|---|---|
| B106 | TRANSCRIPT_LOCKED.md:9 | 2/2 |
| B106.1 | TRANSCRIPT_LOCKED.md:10 | 1/1 |
| B106.2 | TRANSCRIPT_LOCKED.md:11 | 2/2 |
| B106.3 | TRANSCRIPT_LOCKED.md:12 | 1/1 |
| B106.4 | TRANSCRIPT_LOCKED.md:13 | 2/2 |
| B106.5 | TRANSCRIPT_LOCKED.md:14 | 1/1 |
| B107 | TRANSCRIPT_LOCKED.md:15 | 1/1 |
| B107.1 | TRANSCRIPT_LOCKED.md:16 | 1/1 |
| B107.2 | TRANSCRIPT_LOCKED.md:17 | 1/1 |
| B107.3 | TRANSCRIPT_LOCKED.md:18 | 2/2 |
| B107.4 | TRANSCRIPT_LOCKED.md:19 | 1/1 |

Total: 11/11 beats, 15/15 sentences. Container agrees:
unit-14.json beat_count 11 = 11 beats, same ids/order as the locked
table. STANDARDS.md totals agree (11 beats, 15 sentences).

## Unit 11 spot-check (desc_v1.json 06:53, panels_v1.json 07:07,
## fresh_check_v1.md 07:13)

- desc_v1.json: 16 beats, 17 panels, total_s 73.4. Every beat's
  desc text is byte-exact to TRANSCRIPT_LOCKED.md (16/16, incl.
  B095 "(silent, ~4 s)") and each desc "line" equals its locked
  table line (10–25). Beat files hold 27/27 locked sentences
  verbatim. transcript_check: 27 sentences / 17 panels / 0 defects.
- Defects owed by the Unit 11 builder (from the gates above):
  keepout missing on 17/17 desc panels (panels_v1.json has
  balloon_boxes, desc_v1.json panels carry no keepout — copy/measure
  it into the desc); consolidation_v1.json needs its internal
  "version": "v1" before any score is quoted. fresh_check_v1.md
  tally CONFIRMED 4 / OFF 13 / MISSING 0 stands as the panel verdict
  the consolidation must price in.

## Defects / owed for the Unit 14 desc builder (row 12850)

1. desc_v1.json owed: transcript_check cannot pass until it exists;
   balloons must join to the 15 locked sentences exactly (11 beats).
   PROMPTS.md plans 12 panels (P1–P12) for 11 beats — B106.3 gets
   P4+P5, B106.4 P6 (Blender); note P5/P6 are listed after P12 in
   the PROMPTS table, sort by panel number when building the desc.
2. keepout owed on every panel from the first desc (Unit 11's
   17/17-missing keepout is the defect to not repeat): balloon
   placement measured against the picture, ≤2 balloons/panel,
   never covering the tray/arrows/props.
3. consolidation_v1.json owed with internal "version": "v1"
   (Unit 11 defect 2 above); cap 79 — all 12 panels NEW VISUAL,
   nothing in the film yet (unit-14.json visual_gate).
4. fresh independent panel check owed after panels land (checker
   who did not build them; CONFIRMED/OFF/MISSING per panel).
5. Clock is estimated only (STANDARDS.md: ~64.8 s budget, speech
   43.7–49.2 s, 17 caption cards min; B106.1/B107.2 CPS >17 even
   over min beat — cards hold through the gap). No audio yet
   (TX row 12840); desc times must be labelled estimates.
6. Lettering discipline: "transformers" lettered once (B107),
   "CHAPTER ONE" + "SUBSCRIBE" (B107.3), ChatGPT window unlettered
   or it becomes the one lit name on B107.1 (STANDARDS.md §2);
   never "Section One" (Hadi 06:44).

## Stale-wording sweep (old ending)

- STANDARDS.md: clean — v4 numbers throughout; every superseded
  v1–v3 line ("Section One", "words around it", "gave meaning more
  room", old B107.1/B107.2 ending) is named only inside its
  "Stale in v1/v2/v3 … do not build from them" block.
- B106.md/B107.md: old ChatGPT bank rows remain as history under
  the new unit-14 anchor rows; unit-14.json id_note already flags
  B107-ALT-a/B107-ALT-b as stale pre-lock versions of the old B107
  wording, not versions of the locked line. No fix needed.
- B108.md/B109.md: STALE AS CURRENT until this run — both still
  presented the pre-Unit-12/13/14 ending ("attention space",
  "predicting the next word… step back out of the computer") with
  no superseded stamp, status done-unreviewed, gaps_open 0. Fixed
  this run: superseded-ending stamp added at the top of both files
  citing units/unit-14/TRANSCRIPT_LOCKED.md:9; citegate then refused
  the commit on 8 pre-existing invented src-prefix cites in those
  two files (B108 lines 155/214, B109 lines 185/189/255-257/259) —
  repaired to real files (context/B108.md, context/B109.md,
  context/CLOCK.md, context/HADI_ARC_20261211-1635.md), gate exit 0.
  Film now ends
  B107.4; attention/prediction live in Units 12/13). Rows kept as
  history, never build from them.
- No B108/B109 beat is in any locked unit container checked here
  (unit-14.json beats end at B107.4).

## Curiosity

Weakest landing: B107.4's tray alone may read as a logo, not a
payoff. PROPOSED row added to context/B107.4.md (echo the B001
workshop framing, WORDS/NUMBERS props dim as the tray glows) —
source units/unit-14/TRANSCRIPT_LOCKED.md:19, ARC-22.
Question for Noema/main: in P12, does the tray sit where the
WORDS/NUMBERS props sat in B001, so the last frame rhymes with
the first — or is the rhyme only in the words?
