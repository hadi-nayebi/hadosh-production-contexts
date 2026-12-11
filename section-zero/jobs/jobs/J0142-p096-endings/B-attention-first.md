# P096 Ending B — Attention first: watch the threads, then name them

Status: PLAN only (2026-12-11, America/New_York). No build/render. Feeds P095 alternates player + P085/P089 ending build.

## Verdict
Distinct alternate, runtime-positive on script clock by only 4.9s — fragile, likely under 900s on the placed clock; treat as alternate, not as the >15:00 guarantee. Stronger cold open (mystery: why is bank displaced?), weaker first explanation because mechanism arrives after two context swaps. Good A/B test against A in P095 selector; do not make default until Hadi/Ravi compare.

## Runtime math (script clock, shown honestly)

- Script total now: 850.56s (14:10.6); B105–B109 now: 36.8s; prefix before B105: 813.76s.
- This alternate: **91.2s** → total **904.9s = 15:04.9** (OVER 900s by 4.9s).
- Method: speech = words ÷ 3.1 w/s (script syl rate ≈5.0 syl/s; 3.1 w/s is deliberately slower than B109's implied ~3.9 w/s so estimates do not inflate runtime), plus stated gap/hold per beat (STANDARDS: sentence gaps 0.6–1.2s, 1.5–2s at transitions). Replace with measured Ravi-TTS/Hadi takes once placed; re-sum before claiming >15:00.
- ⚠️ Placed clock runs earlier than script clock at B046–B050 (~15–19s/beat, no single offset, P071 OBSERVE). Script-clock margin is therefore NOT proof of placed >15:00. Margin here is a buffer, not a guarantee; final claim needs placed total.

## Lines, visual story, timing

| Beat | Line (narration) | Visual story | Words | Speech s | Gap/hold s | Beat s |
|---|---|---|---:|---:|---:|---:|
| B105a | Before we name it, watch what the words are already doing to each other. | Cold open inside concept space: sentence ribbon MEET ME AT THE BANK BY THE RIVER, threads already alive, BANK arrow off-average. No labels yet except BANK. | 14 | 4.5 | 1.2 | 5.7 |
| B105b | The word bank is not sitting where bank usually sits. Something in this sentence has pulled it sideways, toward the river. | Ghost average BANK arrow vs actual pulled arrow; river cluster glows by proximity, not pulse. Camera eases along the displacement. | 21 | 6.8 | 1.0 | 7.8 |
| B106 | On its own, bank might mean the place where you keep your money. Put money words around it, and its direction stays near them. | Context words swap to DEPOSIT / COINS / ACCOUNT (JSON chips); threads re-weight, arrow migrates back toward MONEY. Same mechanism, opposite result. | 24 | 7.7 | 1.2 | 8.9 |
| B107 | Put river words around it instead, and the very same spelling lands somewhere else. The word did not change. Its company did. | Chips swap back to RIVER / BOAT / SHORE; arrow re-migrates. Hold both end positions as ghosts for comparison. | 22 | 7.1 | 1.5 | 8.6 |
| B108a | So each word is doing two jobs at once: it carries a meaning of its own, and it listens to the words that came before it. | Two-layer picture: solid arrow = own direction; threads = listening. Future words shown greyed with no threads (causal mask made visible). | 26 | 8.4 | 1.0 | 9.4 |
| B108b | It listens unevenly. A word asks a learned question; earlier words offer learned labels; the best matches get the strongest connections, and the strengths are shared out to make one whole. | Query ring, label chips, thread thickness + normalisation in one continuous move; illustrative shares labelled EXAMPLE. | 31 | 10.0 | 1.2 | 11.2 |
| B108c | Then a contribution travels down each connection, and the word's direction becomes a mixture: part itself, part everything it chose to listen to. | Packets travel, arrow tip settles at mixture point between origin and contributors; mixture bar (SELF / CONTEXT) fills proportionally, labelled. | 23 | 7.4 | 1.2 | 8.6 |
| B108d | Many such listenings run side by side, asking different questions, layer after layer. Together, they are attention: the model's learned way of deciding what context to carry. | Patterns stack in depth (3 layers, eased parallax); ATTENTION plaque. Avoid implying one thread set is the whole mechanism. | 27 | 8.7 | 1.5 | 10.2 |
| B109a | None of those questions was written by hand. They were learned, a little better each time, by predicting the next word and correcting the miss. | Next-word slot + shrinking error glow, 3 cycles; threads visibly re-tune slightly each cycle. | 25 | 8.1 | 1.0 | 9.1 |
| B109b | That is how a direction can hold a word, a sentence, and soon a whole story. Now let's step back out of the computer, and watch the prediction being learned. | Pull-back through CRT to workshop (B048 rhyme); sentence ribbon becomes line on desk map; music settle 2s. | 30 | 9.7 | 2.0 | 11.7 |
| **Total** | | | **243** | **78.4** | **12.8** | **91.2** |

## Scientific correctness (attention model)

- Causal: threads only to earlier words (decoder self-attention); future words never contribute. Picture must never show backward-in-time information flow.
- Three roles kept distinct in A/B: question (query), label (key), contribution (value). Weights come from question–label match, are shared out to sum to one whole (softmax normalisation, said plainly), and what mixes is contributions (weighted sum of values), added to the word's own direction (residual) — 'keeps its own starting direction, then mixes in'.
- 'Attention space' (current B108 wording) is dropped: attention is a learned weighting mechanism, not another space alongside concept space; keeping the phrase would teach a wrong model. Push-back for Ravi/Hadi, evidence above.
- Illustrative weights are labelled EXAMPLE on screen; never present invented numbers as a real model's measured weights.
- Many questions/layers: heads + stacked layers stated without claiming one thread diagram is the whole transformer; no claim that attention weights are a complete explanation of meaning.

## Assets: existing vs needed

- Existing (per briefs): concept map + inset panels (B100–B105, JSON), workshop/CRT plates for step-out rhyme with B048, arrow/label JSON system, boat/river motifs.
- Needed / not evidenced: low-poly river/room has no Muse-side model (MATERIAL_PROGRESSION B106–B107) — rough JSON riverbank shapes first, asset-ahead (P097) or BL-S model later, never a baked plate; BANK/MONEY/RIVER/ATTENTION/EXAMPLE plaques (IMG-T, cap ≥34px, contrast ≥7:1 target on solid plaque); thread/packet rendering in generic player (JSON lines with thickness/opacity — player support UNVERIFIED, see below); music extension to ending (MUSIC-EXT not landed at P071 plan time — known-blocked, must not end in accidental silence).
- Voice: Ravi TTS placeholders first (AUD-V); only Ravi requests Hadi takes for approved final text. New sub-beat IDs (B105a etc.) need script/final_script rows owned by Ravi/script lock, not invented in fragment alone.

## Fragment / player plan

- Current state (OBSERVE): B105–B107 inside b102-107 (13,070B, voice-shell pattern, contents unverified); **no b108-109 fragment exists**; B108/B109 script-only, no starts.
- Recommended: Ravi/P085 splits b102-107 → b102-104 stays, new **b105-109** fragment owns the whole alternate range so P095 `alternates` declares one duration per variant and later beats (none — this is the end) need no shifting. Root include-slot edit is additive only and Ravi-approved; Noema does not edit root unilaterally.
- Fallback if split refused: alternates node-group inside b102-107 for B105–B107 + new b108-109 tail; uglier, duration bookkeeping split across two fragments — not recommended.
- P095 interface: `alternates: {section:'ending', default:'A', variants:{A:{duration:91.2},B:{...},C:{...}}}` + `?alt=ending:A` selector; validator checks every variant; identity B001–B035 unchanged.
- Voice placement owner: QUESTION for Ravi — P068-style placement by ending-build owner (P085/P089) vs P096 feeding placed clips. Do not move any already-placed B105–B107 voice without Ravi.
- UNVERIFIED (GitHub 429 in OBSERVE, not re-hammered in PLAN): root `playUntil`/duration, b102-107 beats/voice contents, player `alternates`/thread support. Paused verification item in P096-job.md; EXECUTE step 1 re-checks after limit clears.

## Pulses / labels / standards

Pulses (JSON-P/PULSE-ADD): one per spoken mention, peak −40..0ms before stressed syllable on placed clip waveform, ≥0.5s apart, none on moving/entering objects, object at rest ≥0.83s first. Pulse targets: B105a 'watch', B105b 'pulled', B106 'money', B107 'company', B108a 'listens', B108b 'unevenly', B108c 'mixture', B108d 'attention', B109a 'learned', B109b 'step back out'.
Labels: ≤3 words, cap ≥34px at 720p (floor 27px FAIL below), contrast ≥4.5:1 floor / ≥7:1 target on solid plaques, attached to object, hold ≥ max(0.83s, chars/17). No still >3s; eased meaningful motion; one primary event at a time; entries start ≥0.2s before naming word; camera push ≤4%/s, ≥1s settle after moves. Music ducked 10–14 LU under voice.

## Execution checklist (next worker, after Ravi/default choice)

1. Re-verify live head SHA, root playUntil/duration, b095-099 + b102-107 contents, player alternates/thread support (paused item); record times America/New_York. [OBSERVE]
2. Ravi confirms default variant + b102-107 split + voice-placement owner + script rows for sub-beats; append claim/question in HQ if blocked >10min.
3. Ravi TTS placeholder takes for all lines; measure durations, re-sum runtime math, adjust gaps (never pad stills) if total ≤900s placed. [AUD-V]
4. Plaques BANK/MONEY/RIVER/ATTENTION/EXAMPLE (+QUESTION/LABEL if approved) at cap ≥34px. [IMG-T]
5. Rough JSON riverbank + concept-map arrows + threads/packets in b105-109 alternate node group; fragment-only, own branch muse/sz-noema-b105-109, never push muse/section-zero-polish, never force-push. [JSON-M/JSON-1]
6. P095 alternates wiring with declared durations + ?alt=ending:<name>; validator per variant. [JSON-M, TOOL lane]
7. Pulses from placed-clip onsets. [PULSE-ADD/JSON-P]
8. Music extension or known-blocked card; ducking check. [AUD-M]
9. Contact sheets 1280×720 + 412×915 phone frames to Drive review-clips; HQ report branch+commit, validator, JSON-first checks, times, open issues. [RND-R/PUSH-INTEGRATE — Ravi integrates]

## Verification checklist (different worker)

- [ ] Validator 0/0/0 for EVERY alternate variant, not only default; declared durations = measured beat sums.
- [ ] Placed total runtime recomputed from placed clips (not script clock); >900s claim only if placed sum >900.
- [ ] No still >3s, no pops/stop-start, eased motion sampled on contact sheets + clip at phone size 412×915.
- [ ] Labels cap ≥34px, contrast ≥4.5:1 (target 7:1), EXAMPLE label present wherever illustrative weights show.
- [ ] Attention correctness: causal threads only, query/key/value roles distinct (A/B), weights sum to one whole, residual mixing shown, no 'attention space' wording.
- [ ] Pulses −40..0ms, ≥0.5s apart, none on moving objects; voice clips unmoved except Ravi-approved placements.
- [ ] Identity outside ending unchanged; diff confined to ending fragment(s) + own assets/job docs; root edit additive + reported.
- [ ] Music present or known-blocked explicitly; no accidental silence at step-out.

## Risks
- Placed clock shorter than script clock may erase margin (mitigation: A margin + earlier transcript growth, see P096-job.md PLAN).
- Player may not support threads/alternates yet (P095 is a forward plan) — EXECUTE may block on TOOL lane; pause-and-release, do not bake plates as workaround.
- Low-poly river asset missing; rough shapes must still pass objective bar or be carded rough.
- Jargon creep (query/key/value on screen) vs starving audience; A/B use plain words on screen, jargon in plan only, Ravi/Hadi decide.
- Sub-beat IDs/script rows and b102-107 split are Ravi-owned locks; building without them creates merge debt.

