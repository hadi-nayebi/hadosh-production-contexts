# CTX-AUD-B036-ONS — B036 audio onsets (SPLIT part 1: measure only)

Job: CTX-AUD-B036-ONS, row 1541. Start 13:17:41, end 13:19:40 EST (~1.9 min, inside the 3-min cap). OBSERVE only. json_writes=0. B036.md NOT edited (## AUDIO table is the follow-up job).

## Method
- Live onsets REUSED from the interrupted R2 run: `plans/jobs/CTX-AUD-B036-R2-words1.json` == `words2.json` (identical 22 words) — faster-whisper base.en, +0.10 s already applied, 16 kHz Ravi file `CTX-AUD-B036-R2-ravi16k.wav`. No fresh whisper run: two identical R2 runs already exist, and re-running would have blown the 3-min cap. A reviewer can re-run one fresh pass to confirm.
- Cut onsets from `plans/jobs/CLK-ALL/words.json` (same +0.10 s rule) — the cut's OWN word times, per the 12:56 playbook rule, never live-relative offsets.
- Pulses/signals/music from live fragment `b036-040.json` (local copy `plans/jobs/CTX-AUD-B036/b036-040.live.json`).
- Raw numbers: `plans/jobs/CTX-AUD-B036-ONS/words.json` (22 words) + `pulses.json`.

## Word onsets — live (film, voice start 250.733) vs cut (own onsets)

| word | live rel | live film | cut onset | stressed syllable |
|---|---|---|---|---|
| You | 0.00 | 250.733 | 238.38 | — |
| guessed | 0.18 | 250.913 | 238.66 | GUESSED |
| it | 0.34 | 251.073 | 238.82 | — |
| again. | 0.52 | 251.253 | — (not in cut) | a-GAIN |
| We | 1.24 | 251.973 | 239.44 | — |
| need | 1.24 | 251.973 | 239.64 | NEED |
| a | 1.42 | 252.153 | 239.76 | — |
| third | 1.72 | 252.453 | 239.86 | THIRD |
| number | 1.98 | 252.713 | 240.10 | NUM-ber |
| and | 2.34 | 253.073 | 240.48 | — |
| its | 2.82 | 253.553 | 241.14 | — |
| direction | 3.14 | 253.873 | 241.30 | di-REC-tion |
| straight | 3.44 | 254.173 | 241.66 | STRAIGHT |
| up | 4.26 | 254.993 | 242.28 | UP |
| from | 4.50 | 255.233 | 242.52 | — |
| the | 4.70 | 255.433 | 242.68 | — |
| tray, | 4.80 | 255.533 | 242.82 | TRAY |
| perpendicular | 5.54 | 256.273 | — (not in cut) | per-pen-DIC-u-lar |
| to | 5.80 | 256.533 | — | — |
| the | 6.40 | 257.133 | — | — |
| last | 6.50 | 257.233 | — | — |
| two. | 6.70 | 257.433 | — | TWO |

## Findings
1. **Live line is 2.3 s longer than the cut line**: live voice 250.733–257.922 (7.19 s, words span 0.00–7.00 rel); cut voice 238.48–243.16 (4.68 s, words 238.38–243.06). The added words are "again" (live rel 0.52) and "perpendicular to the last two" (5.54–7.00) — the cut line ends at "tray." Our narration adds a clause; under NEW LINE = NEW BEAT, whether that clause needs its own beat (B036a) is already flagged raw in B036.md PROPOSED `narration`.
2. **"We" onset is an ASR artifact**: words1/words2 both give "We" [1.24, 1.24] — zero duration, same start as "need". Treat 1.24 as the "We/need" phrase onset, not two separate onsets. A fresh whisper run may separate them.
3. **NO B036 pulses in live**: `b036-040.json` signals{} has only pulse-speed-b038 (cue say-speed-b038 film 265.7419), pulse-axis-b038 (267.7019), pulse-directions-b038 (269.6019). No cue or signal falls inside B036 film 250.733–257.922. So there is nothing to check against the stressed syllables above — B036 has no live pulse at any word onset (target peak = onset −20 ms). The follow-up ## AUDIO table must record "no pulses in B036" explicitly, not leave the column blank.
4. **No music join/duck inside B036**: the fragment has no tracks/music keys; the score is the single continuous workshop-score.mp3 (gain 0.060, auto-duck −6 dB, whole mix −13.7 LUFS, per MEMORY.md). No bar-line join falls inside film 250.733–257.922 per the fragment. The follow-up table should cite the root score asset, not invent a join.
5. **Voice**: voice-b036, asset ravi-b036 (`assets/audio/voice/placeholder-ravi/B036_ravi.wav`, Ravi TTS placeholder, not Hadi's clone), film 250.733–257.922, gain 0.891 (−1 dB rule). Clone take pending final wording.

STATS new_items=22 sourced_items=22 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no

CLAIMS:
1. Live B036 word onsets are the 22 words in jobs/CTX-AUD-B036-ONS/words.json, take-relative 0.00–7.00, live film 250.733–257.433 — src: jobs/CTX-AUD-B036-R2-words1.json == words2.json (faster-whisper base.en +0.10 s).
2. Cut B036 word onsets are 238.38–243.06 (16 words, "You"→"tray.") — src: jobs/CLK-ALL/words.json.
3. Live line is 7.19 s vs cut 4.68 s; the extra words are "again" (live rel 0.52) and "perpendicular to the last two" (5.54–7.00) — src: words.json + CLK-ALL words.json; B036.md PROPOSED `narration` (spec.json beat 36).
4. No B036 pulse/signal exists in live: b036-040.json signals{} has only the three B038 pulses, cues 265.7419/267.7019/269.6019, none inside film 250.733–257.922 — src: jobs/CTX-AUD-B036/b036-040.live.json signals/cues.
5. Voice-b036 is Ravi placeholder ravi-b036, film 250.733–257.922, gain 0.891; score is one continuous workshop-score.mp3, gain 0.060, auto-duck −6 dB, no join inside B036 — src: b036-040.live.json audio_runs.audio-8[voice-b036]; MEMORY.md (music).
