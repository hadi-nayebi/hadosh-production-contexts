# Section Zero · Units 7–14 narration: combined takes, word timing, split

Prepared 2026-12-23 ~18:10 EST (research + code worker). **Nothing was
generated and nothing was spent on fal.** This follows Hadi's direction of
2026-12-23 17:43: combine the lines into one audio per request, find each
word's timing (ElevenLabs-style forced alignment or any working tool),
split per beat, and make sure the fal inputs are objectively right by best
practice, using separate requests only where a part needs different
settings. Fal generation still waits for the Units 1–6 lock and Hadi's go.

Files made here (all under `narration-find/batch/`):

- `split.py` — aligned words → per-beat WAVs + word-for-word check.
- `batch_plan.py` → `batch-plan.json` — the request grouping below.
- `beats.json` — the 118 locked beats parsed from `GENERATION-PLAN.md`.
- `test_split.py`, `test/` — the free local test (§3).

---

## 1. What actually controls delivery in fal's Chatterbox

### 1.1 The inputs (all of them)

Fal's own schema for `fal-ai/chatterbox/text-to-speech` has exactly these
inputs: `text`, `audio_url`, `exaggeration`, `cfg`, `temperature`, `seed`,
`enable_safety_checker`
([fal OpenAPI schema](https://fal.ai/api/openapi/queue/openapi.json?endpoint_id=fal-ai/chatterbox/text-to-speech),
read 2026-12-23).

| Input | Range / default on fal | What it does (source) |
|---|---|---|
| `text` | ≤5,000 chars | The words, and **its punctuation is the only per-sentence prosody control**. Optional emotive tags (`<laugh>`, `<sigh>` …) exist; never used here (word-for-word narration). |
| `audio_url` | default demo voice | Voice reference. Upstream code uses only the **first 10 s** of it for the voice decoder and the **first 6 s** as the speech prompt ([tts.py](https://github.com/resemble-ai/chatterbox/blob/master/src/chatterbox/tts.py): `DEC_COND_LEN = 10 * S3GEN_SR`, `ENC_COND_LEN = 6 * S3_SR`). Ours is the approved 15.6 s clip; its first 10 s are what shape the voice. Never swapped. |
| `exaggeration` | 0–1, default 0.25 | Emotion/intensity conditioning for the **whole request** (`emotion_adv = exaggeration`, tts.py). Higher = more expressive and **faster** ([Resemble README tips](https://huggingface.co/ResembleAI/chatterbox-turbo/blob/main/README.md)). |
| `cfg` | 0.1–1, default 0.5 | Classifier-free guidance weight on the text, whole request. Resemble's tips use it as the **pace** control: lower (~0.3) = slower, more deliberate; pairs with higher exaggeration. |
| `temperature` | 0.05–2, default 0.7 | Sampling randomness, whole request. Lower = steadier, less varied. |
| `seed` | integer | Same seed gives the same audio **only if every other input is identical** (fal schema). Changing the text of a request (e.g. one beat re-taken alone) gives different audio even with the same seed. |

**There is no style prompt, instruction prompt or per-sentence setting.**
Everything except the text applies to the whole request. Not exposed on
fal: `repetition_penalty`, `min_p`, `top_p`, and the generation-length cap
(upstream `generate()` signature, tts.py).

### 1.2 The house recipe checked against the sources

| Setting | Ours | Source guidance | Verdict and reason |
|---|---|---|---|
| exaggeration | **0.62** | Upstream default 0.5 "works well for most prompts"; for expressive or dramatic speech "increase exaggeration to around 0.7 or higher" ([README](https://huggingface.co/ResembleAI/chatterbox-turbo/blob/main/README.md)) | **Correct.** An engaged explainer narrator sits between neutral (0.5) and dramatic (0.7). Fal's 0.25 default would be flatter than Hadi's approved voice. |
| cfg | **0.30** | "Try lower cfg_weight values (e.g. ~0.3)" with higher exaggeration; "Higher exaggeration tends to speed up speech; reducing cfg_weight helps compensate with slower, more deliberate pacing" (same README) | **Correct, and exactly the documented pairing.** 0.30 offsets the speed-up from 0.62 exaggeration, which is why approved takes land at 4.8–5.4 syllables/s. |
| temperature | **0.70** | Fal default 0.7 (schema); upstream default 0.8 (tts.py) | **Correct.** Slightly steadier than upstream; candidates vary by seed, not by randomness. |
| seed | fixed, one per candidate, recorded | Reproducibility needs identical inputs (fal schema) | **Correct.** The manifest stores seed **and** the exact request text, because both are needed to remake a take. |
| reference | approved-unit-one-voice, 15.6 s | Clean reference; only first 10 s / 6 s used (tts.py) | **Correct.** Nothing to change. |

So the recipe that made Units 1–6 is also what Resemble's own tips
prescribe for expressive narration. It stays as it is. (For the record,
fal history shows the 698 earlier requests used several nearby variants,
most often exaggeration 0.62 / cfg 0.35 / temperature 0.68 for 208
requests, and 0.62 / 0.30 / 0.70 for 97. The plan's recipe is the one in
the Units 1–6 manifest.)

### 1.3 What the model does to the text before speaking

Upstream `punc_norm()` (tts.py, read 2026-12-23) rewrites the text before
it is tokenised. Fal does not publish its wrapper code; it runs Resemble's
model, so these rules are treated as true until a take shows otherwise.

- First letter capitalised; **all runs of spaces and line breaks become one
  space** → paragraphing does nothing. Beats are separated only by their
  own sentence-final punctuation and one space.
- `...` and `…` → `, ` (an ellipsis is just a comma).
- `:` → `,` and `;` → `, ` and ` - ` → `, ` (colons and semicolons get comma-length pauses).
- `—` and `–` → `-`. Curly quotes → straight quotes.
- If the text does not end in `. ! ? - ,`, a full stop is added.

### 1.4 Rules for intonation **inside** one combined request

1. **Send the locked words exactly, in play order, one space between beats.**
   Each beat already ends with its own `.` or `?`; that full stop is what
   makes the model close one beat and start the next as a new sentence.
2. **`?` is the question control.** Keep every question mark exactly as
   locked; it gives the rising/question contour. Do not add or remove any.
3. **Commas and colons are short pauses** (colon becomes a comma). If a
   take runs a colon clause together, the fix is a request-text change for
   that beat's re-take only — a full stop in place of the colon — with the
   spoken words unchanged and the change written in the manifest.
4. **No paragraphs, ellipses, dashes, CAPS or quotes for effect.** They are
   normalised away (or untested for CAPS). Quotes are dropped (B100.3).
5. **Numbers as spoken words** ("twenty seventeen"); `punc_norm` does no
   number expansion.
6. **The film's pauses are never decided by the take.** The model's own
   gaps between sentences are only cut points; after splitting, every
   beat's pause is placed by moving whole beats (sentence 0.70–0.95 s,
   idea shift 1.1–1.5 s, rhetorical question ~1.6 s), exactly as in
   Units 1–6. Music is untouched.

### 1.5 When a passage gets its own request

A passage gets its own request only for one of these objective reasons:

1. **Length.** Upstream `generate()` stops at 1,000 speech tokens (25 per
   second = **40 s**) and returns the shortened audio with no error
   (tts.py: `max_new_tokens = 1000`). Fal accepts 5,000 characters but does
   not document any chunking, and in 698 earlier requests the longest
   output was **33 s** (328 characters). So a combined request is capped
   at **~30 s of estimated speech and ≤480 characters**, which keeps a
   slow seed under 40 s. A take that ends before its last word fails.
2. **It needs different whole-request settings.** Exaggeration, cfg and
   temperature cover the whole request, so a passage that needs a
   different energy goes alone. In Units 7–14 no beat needs that up
   front: all are the same narrator register, and questions get their
   contour from `?`.
3. **Its text would change its neighbours.** **B103** ("…flooded the…")
   trails off on purpose: sent with no full stop it would run straight
   into the next beat. It is the one planned solo request.
4. **Held text.** **B078** waits for Hadi's "home"/"floor area" answer; its
   neighbour **B072** rides with it so it isn't stranded as a 2.6 s solo line.
5. **Failure (only after a take fails).** If a beat fails in all three
   candidates (mispronounced coinage or foreign word, wrong question
   contour, dropped word), that beat alone is re-taken: same settings, new
   seed; then a respelling in the request text, or exaggeration −0.05, per
   the existing plan. Each solo re-take is one $0.025 request. Foreign
   words (barco, bateau, Boot, fune, ghayegh) go through the English model
   as locked; the multilingual endpoint only with Hadi's ear-check.

---

## 2. Batch design (from `batch_plan.py`)

Rules: consecutive beats in locked play order, never across units, ≤30 s
estimated speech (beat targets + 0.5 s per join) and ≤480 characters, one
settings profile, plus the solo/held exceptions above. Each request is
generated as **3 candidates** (3 seeds = 3 calls). Every call is ≤1,000
characters, so it bills one unit, $0.025.

### Unit 7 first (the paid pilot)

| Request | Beats | Est. speech | Chars | Kind |
|---|---|---:|---:|---|
| U07-R01 | B066 B067 B068 B068.1 | 25.2 s | 445 | combined (includes the question B067) |
| U07-R02 | B071 B076 B073 B075.1 | 25.0 s | 459 | combined |
| U07-R03 | B072 B078 | 6.1 s | 119 | **held** until B078 is answered |
| U07-R04 | B081 B082 B079 | 16.9 s | 307 | combined |

B067's old A/B split with a repeated lead-in sentence is no longer needed:
the question now sits in its natural context.

### Every unit

| Unit | Requests | Calls (×3) | Cost | Longest request | Notes |
|---|---:|---:|---:|---|---|
| 7 | 4 (1 held) | 12 | $0.30 | 25.2 s / 459 ch | R03 waits for B078 |
| 8 | 3 | 9 | $0.23 | 26.2 s / 441 ch | |
| 9 | 3 | 9 | $0.23 | 23.1 s / 407 ch | foreign words (B084, B086) inside R01 |
| 10 | 4 | 12 | $0.30 | 28.1 s / 473 ch | coinage-heavy |
| 11 | 3 | 9 | $0.23 | 26.9 s / 477 ch | |
| 12 | 4 | 12 | $0.30 | 26.5 s / 458 ch | |
| 13 | 5 | 15 | $0.38 | 25.0 s / 438 ch | R01 = B103 solo |
| 14 | 3 | 9 | $0.23 | 25.7 s / 469 ch | |
| **All** | **29** | **87** | **$2.18** | | |

Full request texts and beat lists: `batch-plan.json`.

**Re-take allowance:** if ~15% of beats (about 18) need two solo re-takes,
that adds ~36 calls ≈ $0.90. **Whole tail ≈ $3.10**, against a $10.93
balance, compared with ~$8.58 for the solo-take Option A in
`GENERATION-PLAN-COST.md`.

**Risks, and how they are caught:**

- **Drift over a 25–30 s take** (pace, timbre). It is not yet measured on
  our recipe beyond the 33 s maximum seen in history. Check: per-beat pace
  and median pitch of the first and last beat in each take must agree
  (pace within ±10%, pitch within ±1 semitone).
- **Correlated failure.** One stumble weakens that whole candidate, but
  each beat still has 3 independent seeds, and a lone failure costs one
  solo re-take.
- **Mixing candidates.** Picking beat 2 from seed A and beat 3 from seed B
  mixes two deliveries side by side. Prefer the candidate where every beat
  passes; mix only after the neighbour check (loudness, pace, pitch).

---

## 3. Word timing and the split

### 3.1 Options compared

| Tool | Cost | Word timing | Also checks the words? | Status here |
|---|---|---|---|---|
| **faster-whisper `base.en`, word timestamps (local CPU)** | **free** | ASR word edges, refined by energy to the quietest 20 ms in each gap | **Yes**: it is a recogniser, so a dropped, added or wrong word shows up as a diff | Installed already (`narration-find/venv`, model cached); tested below |
| fal ElevenLabs forced alignment | **$0.22 per request**: priced per hour of audio, rounded up to a whole hour ([fal model page](https://fal.ai/models/fal-ai/elevenlabs/forced-alignment/api)). Hadi's earlier 15 requests = $3.30 (fal usage records) | True forced alignment on the known text: precise word edges | **No**: it fits the given text even if a word is wrong, so a separate ASR check is still needed | Not run (paid) |
| torchaudio MMS_FA (local forced aligner) | free | true forced alignment | No | **Install failed**: network timeout at download-r2.pytorch.org (2026-12-23 ~17:50). Not retried. |

At one ElevenLabs request per take, 87 takes would cost ~$19, more than
the balance. Concatenating all of a unit's candidates into one file
(under an hour) would bring it to 8–9 requests ≈ $2, but it still needs
the ASR word check.

### 3.2 Free local test on our own Hadi-clone takes

Run 2026-12-23 ~18:15 EST on this VM's CPU, sharing it with the renders
(1–2 threads, $0). Evidence: `batch/test/results.json` plus a
`*-split.json` for every take; the first run, before the fixes below, is
in `batch/test-run1/`.

- **Test R, real combined takes:** 6 raw, unedited multi-sentence
  Chatterbox takes from fal (Dec 2026, house voice, known request text),
  split at every sentence. **9 of 9 cuts landed inside the silence**, at
  −63 to −74 dB. The model's own gaps between sentences measured 0.19 to
  0.91 s of silence (median 0.41 s), so even the tightest gap leaves room
  above the 120 ms flag line.
- **Test S, known truth:** approved Unit 4 beat WAVs (B037–B048) joined in
  play order into two takes of 22 s and 20 s; the true boundary is the
  file join. **10 of 10 cuts landed inside the silent stretch around the
  join.** Distance from the true join: median 11.5 ms, worst 153 ms, and
  the worst still sat inside a 300 ms silence. Word edges are therefore
  accurate to about one film frame in typical cases, and every cut stays
  in silence.
- **Word-for-word:** **27 of 27 beats PASS** after two fixes found in the
  first run:
  1. Whisper invents words on trailing silence: a "you"/"take a seat"
     after the last word, and "stay safe" on the approved B048 tail. These
     were the first run's false FAILs. Fix: words whose own span is below
     −50 dBFS are dropped and listed in the JSON; and any beat whose
     first-pass words differ is re-transcribed alone at beam 5, and only
     that independent pass decides.
  2. "its" and "it's" sound the same, so apostrophes are ignored.
- **What the check does not prove:** it is an ASR screen. A real wrong
  word that both passes mishear the same way could slip through, so Ravi
  still listens to every chosen beat, as in Units 1–6. One first-pass diff
  ("the" heard as "a") was cleared by the independent pass; that beat is
  the kind to listen to first.
- **Speed:** with the renders taking the CPU, about 10–15× slower than
  real time. One unit's 3 candidates (~3 × 70 s) take ~30–50 min while
  renders run, and far less when the CPU is free.

**Recommendation: local faster-whisper (free) for both timing and the
word check.** Its cuts already land in the silence every time, and the
split needs nothing more precise than that. ElevenLabs forced alignment
gives tighter word edges, but it costs $0.22 a request and still needs the
ASR check, so it stays a paid fallback: one request per unit with all
candidates concatenated (~$0.22 per unit), used only if a take's cut
flags and its words can't be resolved locally.

### 3.3 `split.py` (what it does)

`split.py REQUEST.json TAKE.wav OUTDIR [--recheck]`

1. Transcribe the take with word timestamps: faster-whisper `base.en`, CPU,
   2 threads, int8, offline. No initial prompt, because a prompt biases the
   recogniser toward the expected words and would hide a wrong word.
2. Map recognised words onto the locked words (difflib). Every beat
   boundary needs beat *i*'s last word and beat *i+1*'s first word to be
   found, or the take **fails**. Nothing is guessed.
3. **Cut point** = the quietest 20 ms window (10 ms hops; among windows
   within 3 dB of the floor, the one nearest the gap centre) between those
   two words. That is the middle of the real silence, so each beat keeps
   its own room tone on both sides. Gap under 120 ms = **FLAG**: the
   sentences ran together, and that beat gets a solo re-take.
4. Write `<beat>.wav` at the source rate, 16-bit, with no fades, no
   resampling and no stretch, plus `<request>-split.json` (cuts, gaps,
   floors, per-beat results).
5. **Word-for-word check per beat**: the words heard inside each cut
   (case, punctuation and apostrophes ignored; words on silence below
   −50 dBFS dropped as recogniser inventions), diffed against the locked
   text. If they differ, or with `--recheck`, the cut is re-transcribed
   alone at beam 5, and that independent pass must match. PASS only if
   identical.

Exit code 0 means every beat passed.

---

## 4. The first paid step, once the lock lands and Hadi says go

**Unit 7 only.**

1. **Free check first:** fal's pricing-estimate API (not billed) on one
   ~450-character Chatterbox input. It must come back $0.025. If it comes
   back higher, stop and re-plan.
2. **Generate** U07-R01, R02 and R04, 3 candidates each = **9 calls,
   $0.225**, house recipe, recorded seeds, queue API, the request id stored
   for each call. U07-R03 (B072 + B078) follows when B078 is answered:
   3 calls, $0.075. **Unit 7 total $0.30**, plus up to ~$0.15 of solo
   re-takes.
3. **A take passes when all of these hold:**
   - Output length under 38 s, and it ends with the request's last word
     (no truncation).
   - `split.py` exit 0: every cut OK (gap ≥120 ms, at the silence floor)
     and every beat word-for-word PASS; `--recheck` also run on the chosen
     candidate.
   - Per-beat pace 4.8–5.4 syllables/s; first and last beat in the take
     agree (pace ±10%, median pitch ±1 semitone).
   - Questions (B067) rise; Ravi listens to every chosen beat; loudness
     matches Units 1–6.
   - Hadi picks among the passing candidates, as before.
4. **If Unit 7 passes**, Units 8–14 run the same way, one unit at a time
   ($2.18 total for first takes). If combined takes drift or fail
   repeatedly, fall back to solo takes for the affected beats (Option A
   pricing) and report.

## 5. Pipeline, command by command (DRY-RUN DESCRIPTION — nothing here has been executed)

Added Dec 23, 2026 22:40 EST. Tools exist and are tested offline; the only billed
step is 2. Rule 0 holds: step 2 runs only after Hadi locks Units 1–6 and says go;
U07-R03 also waits for his B078 answer.

`F=~/workspace/custom-connectors/custom.fal/bin/fal_submit.py`, `B=narration-find/batch`

| # | Step | Command | Cost | Pass / stop |
|---|---|---|---|---|
| 0 | Plan (dry run) | `python3 $F plan U07-R01 U07-R02 U07-R04` | free | joined text = plan chars, ≤480; total 9 calls, $0.225 |
| 1 | Free estimate | `python3 $F estimate U07-R01` | free | fal estimate equals computed ($0.075 for 3 items) else exit 2, stop |
| 2 | **Submit (billed)** | `python3 $F submit U07-R01 U07-R02 U07-R04 --live --confirm-cost 0.225` | $0.225 | each call logged in `hidden_files/narration/fal-submits/<time>.jsonl` (private) |
| 3 | Fetch (free GETs) | `python3 $F fetch latest` | free | every take lands as `$B/takes/<req>/take-<n>.wav` with sha256/duration/rate in `takes.jsonl`; exit 1 = some not finished within `--max-wait` (300 s) → rerun later, fetched takes are skipped, never overwritten |
| 4 | Length check | part of step 7 (`scorecard.py` R1) | free | duration < 38 s, ends on the locked last word, no mid-sound ending; else that take fails (40 s cutoff truncation) |
| 5 | Split + word check | `python3 $B/split.py $B/takes/<req>/request.json $B/takes/<req>/take-<n>.wav $B/takes/<req>/split-<n>` | free (local faster-whisper) | exit 0 = every cut in silence (gap ≥120 ms) and every beat word-for-word PASS; exit 1 = that take fails or a beat needs a solo take |
| 6 | Recheck chosen | same with `--recheck` on the best candidate | free | still exit 0 |
| 7 | Scorecard: length, pace, drift, pitch, question, gaps | `~/workspace/tools/audioenv/bin/python $B/scorecard.py $B/takes/<req> --json $B/takes/<req>/scorecard.json` | free (local) | ranked table, PASS/FAIL/FLAG per rule (§5.1); a take with any FAIL is out; FLAGs go to Ravi's listen |
| 8 | Listen + pick | Ravi listens to every passing beat; Hadi picks among passing candidates | free | Hadi's pick recorded per beat |
| 9 | Solo redo (only if needed) | `submit` a one-beat request for a failed beat, `--confirm-cost 0.025` per call | $0.025/call | back to step 3 |

`scorecard.py` (added Dec 23, 22:55) runs steps 4 and 7; `split.py` covers 5–6. `request.json` (split's input) is
written by `fetch` from `batch-plan.json`, so the locked text comes from one source.

### 5.1 `scorecard.py` — rules and where the numbers come from

Reads `takes.jsonl` + `request.json` (from `fetch`) and `split-<n>/<req>-split.json` (from `split.py`)
per take. Free, local; pitch by librosa pYIN in `~/workspace/tools/audioenv`. Prints a ranked table
(fewest FAILs, then FLAGs, then closest to 5.1 syll/s and to the reference pitch) and writes JSON.
Exit 0 = at least one take has no FAIL.

**The plan's blanket numbers failed Hadi's own approved narration, so the bands are calibrated.**
`calibrate.py` measured the 72 approved Units 1–6 beats with the scorecard's own methods
(`calibration.json`). Findings:
- Pace measured as syllables ÷ whole beat span runs 4.28–5.05 per unit, so it can't be the source of
  "4.8–5.4". Articulation rate (internal pauses ≥ 0.25 s removed) gives units 5.09–5.64, beats
  4.25–6.44, 10–30 s runs 4.38–6.10 (median 5.28). The scorecard uses articulation rate.
- Only 6 of 19 approved questions rise ≥ 1 semitone at the end; 5 fall below −1 st (wh-questions fall
  in natural English). "Questions rise" as an automatic FAIL would reject approved takes.
- Approved adjacent beats differ in pitch by up to 2.4 st (95th pct), so "first vs last ±1 st" as a FAIL
  is too tight.

| Rule | PASS | FLAG | FAIL |
|---|---|---|---|
| R0 split | split.py ok | — | any cut/word failure or no split output |
| R1 length | < 38 s, ends on locked last word, tail < −45 dBFS | — | otherwise |
| R2 pace (take) | 4.8–5.4 syll/s (plan target) | 4.38–6.10 (approved range) | outside approved range |
| R2 pace (beat) | 4.60–6.28 (approved 5–95 pct) | outside that, or any beat < 1.5 s speech | long beat outside 4.15–6.55 (approved min/max ±0.1) |
| R3 drift (first vs last beat) | pace ≤ 10 %, pitch ≤ 1 st | pace > 10 % or pitch 1–2.4 st | pitch > 2.4 st |
| R4 pitch vs reference clip | take median F0 within ±1 st | — | outside ±1 st |
| R5 question end | rise ≥ −1 st | falls below −1 st (Ravi listens) | — |
| R6 gaps | all cuts ≥ 120 ms | run-together cut → solo take | — |

**Test** (`test_scorecard.py`, outputs in `batch/test-scorecard/`, Dec 23 22:55):
- Approved Unit 4 locked beats joined into 27.8 s and 20.6 s strips: **no FAIL** (FLAGs only: one
  falling question B041 −1.9 st, a 5.79 syll/s stretch, a 1.29 st drift — all already approved by Hadi).
- Known-bad 1.15× tempo copy (pitch kept): **R2 FAIL** at 6.43 syll/s, as required.
- The 6 raw pre-lock Chatterbox takes (not known-good or known-bad): 1 PASS, 3 FLAG, 2 FAIL
  (first-to-last pitch drift 2.6 / 2.5 st; one also +1.1 st above the reference).
- Reference median F0 135.5 Hz. Syllables are counted by a vowel-group heuristic on the locked text,
  so absolute pace can be off by a few percent; the same counter made the bands, so comparisons hold.
