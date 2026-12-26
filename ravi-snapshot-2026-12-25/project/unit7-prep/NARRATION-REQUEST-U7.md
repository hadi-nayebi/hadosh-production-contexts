> **SUPERSEDED by narration-find/BATCH-PIPELINE.md — do not run.** (Marked Dec 23, 2026 ~22:40 EST. Unit 7 now goes as 4 combined requests × 3 seeds = 12 calls, $0.30, via `custom.fal/bin/fal_submit.py`; see unit7-prep/READINESS.md §2. Kept for history.)

# Section Zero · Unit 7 — narration request table (draft, no audio generated)

Prepared 2026-12-23 (research worker, read-only). Sources: `unit7-prep/PLAN.md`
(locked lines, verbatim from `TRANSCRIPT_LOCKED.md`, locked by Hadi
2026-12-13) and `unit7-prep/NARRATION-PIPELINE.md` (house recipe). This table
is ready to hand to whoever runs the clone the moment Hadi answers Q1 there
(give Ravi fal access + reference / Codex batches as Units 1–6 / Hadi
records). **No audio has been generated.** Rule 0 applies: fal only for
final, approved exact text.

## How to run this table

- **Endpoint / reference:** `fal-ai/chatterbox/text-to-speech` with the one
  approved Hadi reference (`approved-unit-one-voice.mp3`, held by Codex,
  private — never copy its URL into shared docs or this table).
- **Settings, every row:** exaggeration **0.62**, cfg **0.30**, temperature
  **0.70**. No speed parameter; never time-stretch a take.
- **Seed policy:** one fixed seed per candidate, distinct per candidate,
  recorded with the settings in the delivery note for every file. A reject
  is replaced with a **new seed** (or exaggeration −0.05 if takes run long),
  never by stretching, denoising or limiting. Seeds are chosen by whoever
  generates and reported back; they are not pre-assigned here.
- **Candidates:** 3 per request; **5** where the row says so (question,
  short thesis/landing lines).
- **Request text rules (already applied below):** 1–2 sentences per request,
  ≤250 characters (longest here 157), numbers spelled as spoken (only
  "third", already a word), single standard punctuation, no CAPS, no
  respellings up front — respell in the request text only if a candidate
  mispronounces (watch words noted per row), never in the transcript.
  Beats with 3–4 sentences are split into two requests (A/B) at sentence
  boundaries; deliver one WAV per beat, joined at the boundary with the
  sentence gap in band, or deliver A/B WAVs and Ravi joins them.
- **Target seconds:** syllables ÷ 5.0 + 0.5 s per internal sentence break.
  Acceptable range = speech at 4.8–5.4 syllables/s plus 0.4–0.7 s per
  internal sentence gap. Fail pace above 5.5 syl/s. Exact pauses between
  beats are placed afterwards by moving whole takes (researched table:
  sentence 0.70–0.95 s, idea shift 1.1–1.5 s, question ~1.6 s) — do not
  bake them into the takes.
- **Delivery:** one WAV per beat, `<beat>_voice.wav`, mono 48 kHz 24-bit,
  head/tail silence 50–150 ms, SHA-256 + duration + seed + settings per
  file in a delivery note. Per-take loudness by gain recorded in JSON (not
  baked): target −23.0 LUFS, true-peak cap −1.0 dBTP.
- **Selection order:** transcript exact · no ghost syllable / breath click /
  clipped onset / tail mumble · stress on the noted word · speech ≤ target ·
  pace in band · matches neighbours (one sitting).
- **Totals:** 13 beats, 311 syllables, ≈68.7 s of speech at target; with
  researched pauses the unit lands ≈72–78 s (PLAN estimate).

## Request table

| Beat | Exact locked text | Request text (send this) | Stress / intent note | Syll. | Target (acceptable) | Settings exag/cfg/temp | Cand. | Status |
|---|---|---|---|---|---|---|---|---|
| B066 | At the tip of the house arrow, we have a local map again. Just like the boats, homes spread out by floor area and age. | Same as locked. | Callback calm; land "local map again", then "floor area" and "age" as separate, even beats (axis titles land on them). | 30 | 6.5 s (6.0–7.0) | 0.62 / 0.30 / 0.70 | 3 | READY |
| B067 | A timber cabin and a stone cottage land close together. Same size, same age. What would tell them apart? | A: "A timber cabin and a stone cottage land close together. Same size, same age." B: "Same size, same age. What would tell them apart?" (cut the lead-in sentence, keep the question) | "close together" is the picture landing; "Same size, same age" flat and even; question rises and hangs on "apart?" — a real question, ~1.6 s pause follows in the edit. | 25 | 6.0 s (5.4–6.6) | 0.62 / 0.30 / 0.70 | 5 (question) | READY |
| B068 | Give each home a third number: what it's built from. Wood, brick, or stone changes its price and how long it lasts. | Same as locked. | Stress "third number"; short beat at the colon, not a full stop. "Wood, brick, or stone" — three distinct, evenly spaced names (labels land one per word). | 24 | 5.3 s (4.8–5.7) | 0.62 / 0.30 / 0.70 | 3 | READY |
| B068.1 | Now the cabin and the cottage pull apart. And homes built from the same material start to point together. | Same as locked. | Mirror of B067: stress "pull apart", then "same material" and "point together". Watch "material" (4 syllables, not slurred). | 27 | 5.9 s (5.4–6.3) | 0.62 / 0.30 / 0.70 | 3 | READY |
| B071 | Pulling back from the house local space, the arrows draw together into the shared direction for house. | Same as locked. | One long pull-back sentence, no internal stop; land "shared direction" and final "house" (tip label lands there). | 25 | 5.0 s (4.6–5.2) | 0.62 / 0.30 / 0.70 | 3 | READY |
| B076 | But the differences we saw up close don't vanish. Each material leaves a small step of its own: a direction for wood, for brick, for stone. | Same as locked. | "don't vanish" is the turn. List "for wood, for brick, for stone" evenly spaced, each name clear (steps branch one per word). Watch "differences", "material". | 34 | 7.3 s (6.7–7.8) | 0.62 / 0.30 / 0.70 | 3 | READY |
| B073 | The boat map left steps too. The houseboat's step pointed toward house. The cutter's points toward patrol, and the others toward sport and transport. | A: "The boat map left steps too. The houseboat's step pointed toward house." B: "The cutter's points toward patrol, and the others toward sport and transport." | Parallel structure: land "house", "patrol", "sport", "transport" (one step per word). "toward" pronounced the same way all three times. | 33 | 7.6 s (6.9–8.3) | 0.62 / 0.30 / 0.70 | 3 per request | READY |
| B075.1 | So inside one category, smaller directions sort things into kinds. | Same as locked. | Thesis line, held picture: stress "smaller directions" and land "kinds". Watch "category" (4 syllables). | 18 | 3.6 s (3.3–3.8) | 0.62 / 0.30 / 0.70 | 5 (short thesis) | READY |
| B072 | From here, boats and houses trace back to one origin. | Same as locked. | Land "one origin" (origin brightens on it); unhurried, it is the only sentence. | 13 | 2.6 s (2.4–2.7) | 0.62 / 0.30 / 0.70 | 5 (short line) | READY |
| B078 | Size, age, and speed join them, each with a direction of its own. | Same as locked. | "Size, age, and speed" three even names (each arrives on its word); land "direction of its own". | 15 | 3.0 s (2.8–3.1) | 0.62 / 0.30 / 0.70 | 3 | **HOLD** — see below |
| B081 | Now the directions regroup. Wood and stone come from nature. Boats, houses, and bricks are things people make. Size, age, and speed are how we describe them. | A: "Now the directions regroup. Wood and stone come from nature." B: "Boats, houses, and bricks are things people make. Size, age, and speed are how we describe them." | Three family landings in order: "nature", "things people make", "how we describe them"; groups settle one at a time, so keep the sentence gaps clean. Watch "regroup". | 34 | 8.3 s (7.5–9.2) | 0.62 / 0.30 / 0.70 | 3 per request | READY |
| B082 | Patrol, sport, and transport gather too. They're things people do. | Same as locked. | Echo B081: land "things people do" parallel to "things people make". | 14 | 3.3 s (3.0–3.6) | 0.62 / 0.30 / 0.70 | 3 | READY |
| B079 | Together, these directions make our concept space. And there's room for many more. | Same as locked. | Payoff: land "concept space"; ending lifts on "many more" — open, not final (Unit 8 continues from this frame). | 19 | 4.3 s (3.9–4.7) | 0.62 / 0.30 / 0.70 | 3 | READY |

## HOLD flag

- **B078 — HOLD until Hadi answers PLAN Q3** ("home" and "floor area"
  labels). The storyboard labels 13 directions including "home" and
  "floor area", but the locked narration never names them; B078 is the
  line that would change if Hadi wants them spoken ("Size, age, and speed
  join them…" would gain names). Generating it now risks re-spending the
  take, which Rule 0 exists to prevent. The other 12 beats can generate
  immediately; B078 is one short line and can follow in minutes once Q3
  is answered. (If Hadi picks Q3 (a) or (b) — labels only, words
  unchanged — B078 generates exactly as tabled.)
- General caveat, all rows: the Dec 13 lock allows wording to adjust in
  the visual pass with Hadi's explicit approval. No other Unit 7 line is
  flagged in PLAN as likely to move, so no other row is held; any reword
  after generation is a re-spend of that one beat only.

## After delivery (Ravi side, per NARRATION-PIPELINE §3)

Selection + receiving QA (ASR diff exact, pace, gaps, pitch range ≥7.5 st,
listen for onset/tail faults and stress), word timings checked against the
waveform, `approved.json` verbatim lock for Unit 7, pause list from the
researched table by moving whole takes, Hadi ear-check in the real unit
video with music — not as a separate audio clip.
