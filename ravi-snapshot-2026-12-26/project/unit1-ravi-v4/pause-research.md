# Pause research — Unit 1 · Ravi v4

Short version: researchers measure pauses in good read-aloud speech by **type**. These are the values I used.

| Pause type | Research value | Target I used |
|---|---|---|
| Inside a phrase (breath, no punctuation) | under 0.2 s ("brief") | leave as is |
| Comma / clause boundary | about 0.26–0.39 s | 0.25–0.40 s |
| Sentence boundary, same idea | about 0.72–0.87 s | 0.70–0.95 s |
| Paragraph / idea shift | about 1.1–1.5 s | 1.1–1.5 s |
| After a question the viewer should answer ("wait time") | 3 s or more; effect starts at 2.7 s | about 2.9 s |
| Lead-in / lead-out of a unit | music bed, not speech research | keep the film's |

## Sources

1. **Campione & Véronis (2002)**, *A Large-Scale Multilingual Study of Silent Pause Duration*, Speech Prosody 2002, pp. 199–202. About 6,000 pauses in 5.5 h, five languages. Pauses fall into three groups: brief (< 200 ms), medium (200–1000 ms), long (> 1000 ms). Long pauses appeared only in spontaneous speech. http://sprosig.org/sp2002/pdf/campione-veronis.pdf
2. **Doukhan et al. (2012)**, Interspeech, read tales. Median pauses: ~261 ms inside a clause-like unit, ~386 ms at a clause boundary, ~720 ms at a sentence boundary, ~1127 ms at a paragraph boundary. https://www.isca-archive.org/interspeech_2012/doukhan12_interspeech.pdf
3. **Bailly & Gouvernayre (2012)**, Interspeech, audiobook narration. Syntactic pauses ~366 ms, sentence-internal ~692 ms, between sentences ~874 ms, between paragraphs ~1426 ms. https://www.isca-archive.org/interspeech_2012/bailly12_interspeech.pdf
4. **Fant, Kruckenberg & Nord (1989)**, STL-QPSR. In prose reading, pauses between sentences are typically 1–1.5 s. https://www.speech.kth.se/qpsr/1989/1989_30_1_007-012.pdf
5. **Gustafson-Čapková & Megyesi (2001)**, Eurospeech. Mean pause 271 ms for professional readers vs 561 ms for non-professionals; pauses grow at theme shifts. https://www.isca-archive.org/eurospeech_2001/gustafsoncapkova01_eurospeech.pdf
6. **Rowe (1986)**, *Wait Time: Slowing Down May Be a Way of Speeding Up!*, Journal of Teacher Education 37(1), 43–50. Teachers usually wait 1 s or less after a question. At 3 s or more, answers get longer and better; there is a threshold at about 2.7 s. https://www.teachertoolkit.co.uk/wp-content/uploads/2021/09/Budd-Rowe-1.pdf
7. **Gilden & Mezaraups (2022)**, *Laws for pauses* (APA PsycNet). Boundary pauses mostly fall between about 250 and 1000 ms. https://psycnet.apa.org/record/2022-36703-002

Honest limits:
- These values come from studies of reading aloud, audiobooks and classrooms. There is no single "official" number for explainer films. I picked the middle of the measured ranges.
- Rowe's wait time is about live classrooms. A film viewer can't answer out loud, so I used the low end of her range (about 2.9 s) after the one real question in the unit.

## How Unit 1's pauses were measured

- Speech edges came from the 9 original voice takes (extracted from the packed master `Direction-01-R3.blend`) with an RMS gate at -45 dB below peak, 10 ms windows. Pauses inside a take came from `ffmpeg silencedetect` (-42 dB, ≥ 0.12 s).
- Silences were changed **only between takes**. No word was cut, moved inside a take, re-ordered or re-synthesized. Every voice sample is identical; takes only start later.
- The music gets whole repeated beats (the score is 136 bpm, beat 0.441 s, found from its rhythm). That way the music stays on the beat. Total added: 8 beats = 3.53 s = 106 frames.

## Every pause in Unit 1

| # | Where (words) | Type | Before | Target | After | Action |
|---|---|---|---|---|---|---|
| 1 | Film start → "Have" | Lead-in (music) | 0.90 s | keep | 0.90 s | keep |
| 2 | inside B001 | brief breath | 0.17 s | < 0.2 s | 0.17 s | keep |
| 3 | "…meaning?" → "Suppose" | Idea shift (hook question → set-up) | 1.48 s | 1.1–1.5 s | 1.48 s | keep (in range) |
| 4 | "English," → "and asked" | Comma | 0.30 s | 0.25–0.40 s | 0.30 s | keep |
| 5 | "…one thing." → "Turn each word" | Sentence, same idea (works like a colon) | 0.64 s | 0.70–0.95 s | 0.64 s | keep: 0.06 s short, and the next line *is* "the one thing", so a longer gap would split them |
| 6 | inside B003 | clause | 0.27 s | 0.25–0.40 s | 0.27 s | keep |
| 7 | "…what they mean." → "Where would you begin?" | Sentence before the key question | 0.49 s | 0.70–0.95 s | **0.93 s** | **+1 beat (0.44 s)** |
| 8 | "begin?" → "At a few points" | After a question to the viewer (wait time) | 1.14 s | about 2.9 s | **2.91 s** | **+4 beats (1.77 s)** |
| 9 | "…runs into trouble." → "Before the answer" | Sentence, same idea | 0.60 s | 0.70–0.95 s | 0.60 s | keep: same instruction, 0.1 s short. Flag for Hadi |
| 10 | "appears," → "try" | Comma | 0.36 s | 0.25–0.40 s | 0.36 s | keep |
| 11 | "…the next move." → "Starting with" | Idea shift + think prompt | 0.57 s | 1.1–1.5 s | **1.47 s** | **+2 beats (0.88 s)** |
| 12 | 3 pauses inside B007 | clause / phrase | 0.12, 0.30, 0.21 s | ≤ 0.40 s | same | keep |
| 13 | "…Google built." → "And the picture" | Idea shift | 1.45 s | 1.1–1.5 s | 1.45 s | keep |
| 14 | 2 pauses inside B008 | clause | 0.24, 0.22 s | 0.25–0.40 s | same | keep |
| 15 | "…rest of the series." → "Let's try" | Section shift (into the first step) | 0.82 s | 1.1–1.5 s | **1.26 s** | **+1 beat (0.44 s)** |
| 16 | "thing." → end of unit | Lead-out into Unit 2 | 0.77 s | keep | 0.77 s | keep |

**Result:** Unit 1 goes from **43.000 s (1290 frames)** to **46.533 s (1396 frames)**, which is +3.533 s.
If adopted, Units 2–6 would each start 106 frames later in the full film. I did not touch them.
