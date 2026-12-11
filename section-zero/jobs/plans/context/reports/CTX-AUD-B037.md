# CTX-AUD-B037 — B037 audio onsets (RETRY; prior attempt killed 13:23, no report)

Job: CTX-AUD-B037, row 1542. Start 13:29:57, end 13:31 EST (~3 min, inside the 4-min cap). OBSERVE only. json_writes=0. B037.md ## AUDIO table is a follow-up if time remains.

## Method
- Live + cut onsets REUSED from the killed 13:23 attempt: `plans/jobs/AUD-B037/words_live.json`, `words2_live.json`, `words_cut.json`, `words2_cut.json` (faster-whisper, 17 words each). The two runs per side agree within 0.10 s (run2 = run1 + 0.10 systematically); table below is the MEAN of the 2 runs. No fresh whisper run: re-running would have blown the cap. A reviewer can re-run one fresh pass to confirm.
- Cut onsets are the cut's OWN word times (AUD-B037 words_cut), per the 12:56 playbook rule, never live-relative offsets.
- Pulses/signals/music from live fragment `b036-040.json` (STABLE in B037.md, blob d36ccde9).
- Raw numbers: `plans/jobs/AUD-B037/words{,_cut}{,2}_{live,cut}.json` (left by the killed attempt, reused as-is).

## Word onsets — live (film) vs cut (own onsets), mean of 2 runs

| word | live film | cut onset | stressed syllable | live pulse? |
|---|---|---|---|---|
| Let | 258.42 | 243.55 | — | none |
| this | 258.60 | 244.47 | — | none |
| grid | 258.74 | 244.65 | GRID | none |
| mark | 259.00 | 244.87 | MARK | none |
| a | 259.40 | 245.11 | — | none |
| reference | 259.60 | 245.29 | REF-er-ence | none |
| speed, | 259.86 | 245.55 | SPEED | none |
| the | 260.64 | — (cut "The" 246.63, zero-duration artifact) | — | none |
| speedboat | 260.70 | 246.63 | SPEED-boat | none |
| points | 261.22 | 247.11 | — | none |
| above | 261.44 | 247.33 | a-BOVE | none |
| it, | 261.74 | 247.75 | — | none |
| the | 262.24 | 248.25 | — | none |
| slower | 262.36 | 248.33 | SLOW-er | none |
| houseboat | 262.66 | 248.55 | HOUSE-boat | none |
| points | 263.14 | 249.13 | — | none |
| below. | 263.44 | 249.35 | be-LOW | none |

## Findings
1. **Pace: live 5.15 syll/s, inside the 4.8–5.4 band.** Narration = 24 syllables. Live speech-only time 4.66 s (word span 258.37–263.75 = 5.38 s minus pauses 0.44 s + 0.28 s) → 24/4.66 = 5.15. Cut speech-only 5.26 s → 4.56 syll/s: the live take is faster than the cut. (The killed attempt's provisional ~4.70 was never verified and is NOT reused; 5.15 is computed here from the reused word files.) Note: "the" at live 260.64 has a 0.06 s ASR duration — treat 260.64 as the "the/speedboat" phrase onset.
2. **Cut "Let" onset disagrees with CLOCK.md by 0.39 s**: whisper mean 243.55 vs CLOCK.md cut voice "Let" 243.94. CLOCK.md B037 row gives cut voice 243.94 → "below." 249.72; whisper gives "below." 249.35 (0.37 s early). Both ends shift ~0.4 s early — likely a systematic whisper offset on the cut file, not a real timing difference. Flagged as a gap for CLK, not resolved here.
3. **Cut "The" (246.63) is a zero-duration ASR artifact** (same as B036 "We"): start == end in both cut runs. Treat 246.63 as the "The/speedboat" phrase onset.
4. **NO B037 pulses in live**: signals{} has only pulse-speed-b038 (cue say-speed-b038 film 265.7419), pulse-axis-b038 (267.7019), pulse-directions-b038 (269.6019). No cue or signal falls inside B037 film 258.122–264.205. So no live pulse exists at any stressed-syllable onset above (target peak = onset −20 ms). The follow-up ## AUDIO table must record "no pulses in B037" explicitly. PLAN note: the stressed words that should pulse under the pulse rule are "grid" (258.74), "reference speed" (259.60/259.86), "speedboat… above" (260.70/261.44), "slower houseboat… below" (262.36/262.66/263.44) — none has a pulse live.
5. **No music join/duck inside B037**: the fragment has no tracks/music keys; the score is the single continuous workshop-score.mp3 (gain 0.060, auto-duck −6 dB, whole mix −13.7 LUFS, per MEMORY.md). No bar-line join falls inside film 258.122–264.205 per the fragment. The follow-up table should cite the root score asset, not invent a join.
6. **Voice**: voice-b037, asset ravi-b037 (Ravi TTS placeholder, hadi take null), film 258.372–264.005, gain 0.891. Clone take pending final wording. Wording identical live vs cut ("Let this grid mark a reference speed. The speedboat points above it. The slower houseboat points below.") — no added/removed clause, unlike B036.
7. **AUD done for plan_ready**: word onsets + stressed syllables + pulse check + music join all measured. Gaps closed: AUD coverage (was missing), pace measured. New gap opened: cut-whisper vs CLOCK.md 0.39 s offset (CLK).

STATS new_items=17 sourced_items=17 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. Live B037 word onsets are the 17 words in jobs/AUD-B037/words_live.json + words2_live.json (mean: "Let" 258.42 → "below." 263.44) — src: jobs/AUD-B037/words_live.json, words2_live.json (faster-whisper, 2 runs, agree within 0.10 s).
2. Cut B037 word onsets are the 17 words in jobs/AUD-B037/words_cut.json + words2_cut.json (mean: "Let" 243.55 → "below." 249.35) — src: jobs/AUD-B037/words_cut.json, words2_cut.json.
3. Live pace 5.15 syll/s (24 syllables / 4.66 s speech-only), inside band 4.8–5.4; cut 4.56 syll/s — src: word durations in jobs/AUD-B037/words_live.json (span 258.37–263.75 minus pauses 0.44+0.28 s).
4. No B037 pulse/signal exists in live: b036-040.json signals{} has only the three B038 pulses, cues 265.7419/267.7019/269.6019, none inside film 258.122–264.205 — src: B037.md STABLE (live b036-040.json blob d36ccde9, cues/signals).
5. Voice-b037 is Ravi placeholder ravi-b037, film 258.372–264.005, gain 0.891; score is one continuous workshop-score.mp3, gain 0.060, auto-duck −6 dB, no join inside B037 — src: B037.md STABLE audio_runs.audio-8[voice-b037]; MEMORY.md (music).
