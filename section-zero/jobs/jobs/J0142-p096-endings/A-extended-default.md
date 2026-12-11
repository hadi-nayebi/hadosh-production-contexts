# P096 Ending A — Extended default: bank first, then attention unpacked

Status: PLAN only (2026-12-11, America/New_York). No build/render. Feeds P095 alternates player + P085/P089 ending build.

## Verdict
RECOMMENDED DEFAULT. Only variant with honest margin over 15:00 on the script clock, and the only one that unpacks attention (question/label/contribution = query/key/value in plain words) instead of naming it. Length is earned by teaching, not padding: every added beat carries a new idea (average → split → look-back → match → normalise → mix → many heads/layers → prediction → step out).

## Runtime math (script clock, shown honestly)

- Script total now: 850.56s (14:10.6); B105–B109 now: 36.8s; prefix before B105: 813.76s.
- This alternate: **115.9s** → total **929.7s = 15:29.7** (OVER 900s by 29.7s).
- Method: speech = words ÷ 3.1 w/s (script syl rate ≈5.0 syl/s; 3.1 w/s is deliberately slower than B109's implied ~3.9 w/s so estimates do not inflate runtime), plus stated gap/hold per beat (STANDARDS: sentence gaps 0.6–1.2s, 1.5–2s at transitions). Replace with measured Ravi-TTS/Hadi takes once placed; re-sum before claiming >15:00.
- ⚠️ Placed clock runs earlier than script clock at B046–B050 (~15–19s/beat, no single offset, P071 OBSERVE). Script-clock margin is therefore NOT proof of placed >15:00. Margin here is a buffer, not a guarantee; final claim needs placed total.

## Lines, visual story, timing

| Beat | Line (narration) | Visual story | Words | Speech s | Gap/hold s | Beat s |
|---|---|---|---:|---:|---:|---:|
| B105a | Hear the same word twice. If the words around it change, could its direction change too? | Concept map from B102 holds; two identical BANK chips enter left/right, arrows initially coincident. Slow push ≤4%/s; chips settle ≥0.83s before pulse. | 16 | 5.2 | 1.2 | 6.4 |
| B105b | So far, each word has mostly carried its own direction, the average of everywhere we have seen it used. | One BANK arrow at the average position between money/river clusters; faint ghost arrows for past uses converge into it. No new label except BANK plaque. | 19 | 6.1 | 1.0 | 7.1 |
| B106 | Take the word bank. On its own, you might picture a place where you keep your money. | Left context builds: coins/vault glyphs are JSON shapes, not a baked plate; arrow eases toward MONEY cluster. Label MONEY, cap ≥34px. | 17 | 5.5 | 1.0 | 6.5 |
| B107 | Now hear it here: meet me at the bank. If that sentence is spoken beside a river, where would you go? | Right context: low-poly riverbank (rough JSON shapes until asset exists), canoe rhyme; second BANK arrow eases toward RIVER cluster. Camera pans, never cuts. | 21 | 6.8 | 1.5 | 8.3 |
| B107a | The spelling did not change. The neighbours did the work, pulling one starting direction toward two different meanings. | Split-screen resolves to one map; both arrows shown from a shared origin, diverging eased paths traced. Labels MONEY / RIVER stay attached to tips. | 18 | 5.8 | 1.2 | 7.0 |
| B108a | How does the model know which neighbours matter? Each new word looks back at the words before it and asks, in effect: what do I need from you? | Sentence ribbon MEET ME AT THE BANK; BANK emits a soft query ring backward only (causal: no threads to future words). One primary event at a time. | 28 | 9.0 | 1.2 | 10.2 |
| B108b | Every earlier word answers with a label of what it offers. Where the question and the label match well, the connection grows strong; where they match poorly, it stays faint. | Threads BANK→MEET / AT / THE with thickness ∝ match; introduce small plaques QUESTION / LABEL only if Ravi approves jargon (query/key in plan notes, not necessarily on screen). | 30 | 9.7 | 1.0 | 10.7 |
| B108c | Those strengths are then shared out, so they add up to one whole. In this made-up example, the river words might carry most of the weight, and the money meaning only a little. | Thread weights normalise visibly; illustrative shares (e.g. 0.6/0.3/0.1) labelled EXAMPLE, cap ≥34px, never presented as measured model values. BANK arrow moves as weights settle. | 33 | 10.6 | 1.2 | 11.8 |
| B108d | What actually travels along each thread is a contribution from that earlier word. Bank keeps its own starting direction, then mixes in those contributions, and lands somewhere new: bank, here, by the river. | Value packets travel threads (eased, staggered 67ms); arrow tip migrates from average to river-bank position, origin ghost remains. This is the weighted-sum picture, stated as mixing, not replacement. | 33 | 10.6 | 1.5 | 12.1 |
| B108e | And the model does this many times over, with many different questions at once: who is acting, what is near what, what is likely to come next. That whole learned way of looking back is called attention. | Thread set multiplies into 3 colour-separated patterns over same sentence, one pattern highlighted at a time; ATTENTION plaque lands after the word is spoken, pulse on plaque. | 37 | 11.9 | 1.5 | 13.4 |
| B109a | It learned those questions, labels, and contributions the same way it learned everything else: by getting a little better, again and again, at predicting the next word. | Prediction loop: next-word slot after BANK fills, small error glow shrinks over 3 eased cycles (no still >3s, no stop-start). | 27 | 8.7 | 1.0 | 9.7 |
| B109b | Words became numbers. Numbers became directions. And now context can bend a direction toward the meaning it needs. To see how the prediction itself is learned, let's step back out of the computer. | Reverse rhyme of B048 CRT push: pull back through screen to workshop plate, arrows shrink to map on desk; 1.5–2s music-carried settle, end pose documented for next section. | 33 | 10.6 | 2.0 | 12.6 |
| **Total** | | | **312** | **100.6** | **15.3** | **115.9** |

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
- P095 interface: `alternates: {section:'ending', default:'A', variants:{A:{duration:115.9},B:{...},C:{...}}}` + `?alt=ending:A` selector; validator checks every variant; identity B001–B035 unchanged.
- Voice placement owner: QUESTION for Ravi — P068-style placement by ending-build owner (P085/P089) vs P096 feeding placed clips. Do not move any already-placed B105–B107 voice without Ravi.
- UNVERIFIED (GitHub 429 in OBSERVE, not re-hammered in PLAN): root `playUntil`/duration, b102-107 beats/voice contents, player `alternates`/thread support. Paused verification item in P096-job.md; EXECUTE step 1 re-checks after limit clears.

## Pulses / labels / standards

Pulses (JSON-P/PULSE-ADD): one per spoken mention, peak −40..0ms before stressed syllable on placed clip waveform, ≥0.5s apart, none on moving/entering objects, object at rest ≥0.83s first. Pulse targets: B105a 'bank (second)', B105b 'average', B106 'money', B107 'river', B107a 'neighbours', B108a 'looks back', B108b 'match', B108c 'shared out', B108d 'mixes', B108e 'attention', B109a 'predicting', B109b 'step back out'.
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

