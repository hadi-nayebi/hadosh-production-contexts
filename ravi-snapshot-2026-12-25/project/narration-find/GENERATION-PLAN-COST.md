# Section Zero · Narration generation, re-planned for fal's real billing

Prepared 2026-12-23 (research worker, plan only). **Nothing was generated
and nothing was spent.** This file replaces the cost line in
`GENERATION-PLAN.md` §7. Everything else in that plan stands: 118 locked
beats, per-unit batches, Unit 7 first, B078 held, house recipe
(exaggeration 0.62, cfg 0.30, temperature 0.70, fixed seed per candidate),
word-for-word ASR check, no time-stretch.

## 1. The billing fact, verified from the account records

- Chatterbox on fal (`fal-ai/chatterbox/text-to-speech`) is priced
  **$0.025 per 1,000 characters**, and **every request bills at least one
  full 1,000-character unit**, however short the text.
- Evidence (`fal-billing/daily.json`, `fal-billing/summary.json`, saved
  2026-12-23): Dec 1–22 billed quantity is exactly **698 units for the 698
  requests** in the history check = **$17.45**, not the ~$1.88 the
  character count suggested. Including Nov 27–28, the endpoint total is
  730 units = $18.25. The median locked beat is 86 characters, so under
  the old plan each take paid for ~12× the text it used.
- Balance: **$10.93**, which buys **437 requests** at $0.025.
- The old plan (462 candidate takes) costs **$11.55** — more than the
  balance, before any reject re-runs. It cannot run as written.

## 2. Can several beats share one request?

Yes, mechanically. The endpoint accepts up to 5,000 characters
(`custom.fal/RESOURCES.md`), and a request of up to 1,000 characters
costs the same $0.025 as a 12-character line. The locked tail is 10,925
characters in 118 beats, so in pure billing terms one full set of takes
could fit in about 12–17 requests. The question is quality, not price.

**What stays intact**

- Word-for-word checking: the whole batch is transcribed and diffed
  against the concatenated locked text; each beat's slice is then diffed
  again after splitting. A hallucinated or dropped word still fails.
- The house recipe: same reference, same settings, one seed per batch
  candidate. Splitting at sentence silences is the same operation the
  plan already uses to join A/B parts, run in reverse; cuts go in the
  silence between sentences, so no join clicks inside a word, and the
  50–150 ms head/tail silence per beat is re-applied after the cut.
- Pause placement: pauses between beats are still placed afterwards by
  moving whole takes. Nothing is baked in.

**What gets riskier**

- **Pace and voice drift across a long take.** The house rule (1–2
  sentences, ≤250 characters per request) exists because short takes
  hold pace (4.8–5.4 syllables/s) and timbre steady. A 600–950 character
  batch is 45–75 seconds of speech; Chatterbox can drift in pace,
  flatten, or shift timbre over that span, and the drift lands inside
  beats that then have to match neighbours recorded in other batches.
  This is unmeasured for our reference and settings.
- **One bad sentence poisons the batch candidate.** With 3 batch
  candidates, each beat still has 3 chances, but the chances are
  correlated: if the model stumbles on a name in sentence 2, that whole
  candidate is weakened, and picking beat-by-beat from different batch
  candidates mixes deliveries across neighbouring beats — the exact
  thing the neighbour check tries to avoid. A beat that fails in all
  batch candidates needs a solo re-take anyway ($0.025).
- **Prosody context.** Consecutive beats in one request get natural
  transitions, which is good; but a beat's opening intonation then
  depends on the previous beat, and the film places a researched pause
  (0.7–1.6 s) between them, so a "continuing" delivery can sound wrong
  after the pause. Solo takes start clean, as Units 1–6 did.
- **Hard beats must stay solo regardless.** Questions (intonation),
  coinages (`boatness`, `houseness`, `ness`), foreign words (barco,
  bateau, Boot, fune, ghayegh), `hypersphere`, and short thesis lines
  are exactly the beats that need many independent candidates and
  per-line respelling if mispronounced. Batching them removes that
  control. B103's deliberate trail-off ("flooded the…") also stays
  solo. That leaves the 92 ordinary beats (93 minus held B078) as
  batchable in principle: same unit, consecutive, plain declarative
  sentences.

**Batch arithmetic (measured on the locked texts, consecutive beats,
same unit, hard beats break the run):**

| Batch cap | Batches for 92 safe beats | Avg beats/batch | Avg chars/batch |
|---|---:|---:|---:|
| ≤950 chars | 22 | 4.2 | 398 |
| ≤600 chars, ≤5 beats | 29 | 3.2 | 302 |
| ≤400 chars, ≤3 beats | 41 | 2.2 | 213 |

Batches stay under 1,000 characters so each bills one unit whether the
rule is a minimum or rounding up (see §4). Note the average batch is
only ~300–400 characters because hard beats interrupt the runs; the
saving over solo takes is real but smaller than the headline suggests.

## 3. Options for Hadi

All options: Unit 7 first (12 ready beats, B078 held until he answers),
per-unit batches after that, same recipe and checks. "Requests" counts
every candidate take as one request. Re-run allowance assumes ~15% of
beats need one extra solo candidate; failed server errors are not billed
(§4), so re-runs are only for quality rejects.

| Option | Requests | Cost | With re-run allowance | Fits $10.93? | Quality risk | Ravi time |
|---|---:|---:|---:|---|---|---:|
| **A. Solo takes, 3 candidates for the 25 hard beats, 2 for the rest** | 298 | **$7.45** | ~343 req, ~$8.58 | Yes, ~$2.35 spare | Low. Hard beats keep 3 independent chances; ordinary beats drop from 3 to 2, so a beat where both takes fail needs a re-run (already allowed for). Same method as Units 1–6. | ~10–13 h |
| **B. Solo takes, 2 candidates everywhere** | 268 | **$6.70** | ~308 req, ~$7.70 | Yes, ~$3.23 spare | Medium. Saves only $0.75 over A but cuts the hard beats — questions, coinages, foreign words — to 2 chances, where a mispronunciation in both is most likely. | ~9–12 h |
| **C. Batched safe beats (≤600 chars) × 3 candidates + hard beats solo × 3** | 179 | **$4.48** | ~197 req, ~$4.93 | Yes, ~$6.00 spare | Medium-high, unmeasured. Pace/timbre drift over 45 s+ takes, correlated failures, mixed deliveries between neighbours. Needs a Unit 7 test before it can be trusted (§5). | ~12–15 h (splitting and per-beat QA remain; batch failures add handling) |
| **D. Top up credit, keep the old plan (5 hard / 3 rest)** | 462 | **$11.55** | ~507 req, ~$12.68 | No — top up at least ~$2, practically $5 | Lowest. Exactly the plan as written; most choice per beat. | ~14–17 h |

Unit 7 alone (12 beats, B078 excluded): A = 34 requests, $0.85;
B = 30, $0.75; C = 24, $0.60; D = 53, $1.33. B078 adds 2–3 requests
($0.05–$0.08) whenever Hadi answers.

Ravi time is listening QA, not generation; it scales with candidate
takes heard (one full set is ~10 minutes of speech) plus fixed per-unit
work (request table, timings, lock). Batching does not reduce listening;
it adds splitting, so C is not faster than A despite fewer requests.

## 4. What fal's docs say (checked 2026-12-23)

- **Failed requests:** fal's pricing documentation
  (https://fal.ai/docs/documentation/model-apis/pricing) states "You pay
  only for successful outputs, and you are never charged for server
  errors or time spent waiting in the queue"; a request failing with
  HTTP 500 or higher incurs no charge. It does not promise the same for
  invalid-input (4xx) failures, so inputs are validated before sending.
  Quality rejects — a successful take we don't like — are billed, as
  assumed above.
- **The 1,000-character minimum:** not stated on the Chatterbox model
  pricing or fal's TTS pricing guides, which quote only "$0.025 / 1K
  chars" (one guide even says "no minimums", meaning no subscription
  minimum). The pricing doc notes some endpoints have a minimum price
  per request and that the unit-price API does not show it. So the
  minimum is **real in the billing records but undocumented in the
  public pricing text**. Whether billing is "minimum 1,000" or "rounded
  up to the next 1,000" cannot be told from history (every past request
  was under 1,000 characters); keeping batches ≤950 characters makes
  the distinction irrelevant.
- Before the first batch, run fal's free estimate API on a ~100-character
  and a ~950-character Chatterbox input (the pricing doc confirms
  estimates are not billed and do not run the model). That confirms the
  per-request price on the account before any spend.

## 5. Recommendation

**Option A, with one cheap experiment inside Unit 7.**

- A fits the balance with re-run headroom, keeps 3 candidates where
  failure is likeliest, and changes nothing about the method that made
  Units 1–6. The $0.75 saved by B is not worth halving the chances on
  coinages and foreign words. D buys back the 5th/3rd candidates for
  ~$4 more than A; that is Hadi's call if he wants maximum choice, but
  it is not needed to finish.
- Inside Unit 7's batch, add **one batched test request** (3 candidates,
  $0.075): B068 + B068.1 + B071 + B076 consecutive, ~430 characters.
  Split it, run the same ASR/pace/neighbour checks against the solo
  takes of the same beats, and measure drift. If batched takes pass at
  solo quality, Units 8–14 can switch the safe beats to C and save a
  further ~$3; if they drift, A continues and the test cost 7.5 cents.
- Either way the whole tail lands between ~$4.93 and ~$8.58 — inside
  the $10.93 balance, no top-up, and Unit 7 proves the route first.
