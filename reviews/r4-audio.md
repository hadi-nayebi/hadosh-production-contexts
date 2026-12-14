# Round 4 · measured mix (`renders/mix.report.json`, made by `engine/audio.js` from `video.json` `audio`)

| Check | Measured | Limit | Result |
|---|---|---|---|
| Integrated loudness (ITU-R BS.1770) | -14.2 LUFS | −14 LUFS | pass |
| True peak | -1.19 dBTP | ≤ −1 dBTP | pass |
| Voice minus music, every line (mean over voiced frames) | lowest 22 dB | ≥ 20 dB (target 22) | pass |
| Effects within 0.3 s of speech | none (the one effect starts 0.32 s after the nearest word and ends 0.33 s before the next) | none louder than −20 dB | pass |
| Gap effect level | 12 dB under the voice reference | ≥ 10 dB under | pass |
| Continuous noise bed | none (voice, score stems, one effect made from the score) | none | pass |
| Human listen (phone speaker, headphones) | pending: no human listener in this session | | pending |

Music level is set by the compiler: it trims the score so that the line with the least separation sits at
22 dB (trim -15.3 dB), ducks 8 dB under the voice (attack 50 ms, release 700 ms).

## Per line
p10 is the 10th percentile of the per-frame (400 ms) separation. Its low values come from the softest word
endings at the −40 dBFS gate, not from music swells: the means are all above 20 dB.

| Line | Voice (dBFS, short-term) | Voice − music (mean, dB) | p10 (dB) | Voice − effects | Result |
|---|---|---|---|---|---|
| L01 | -16.8 | 27.1 | 20.8 | none | pass |
| N02 | -16.8 | 27.9 | 22.1 | none | pass |
| N03 | -16.3 | 26.1 | 22.9 | none | pass |
| L03 | -16.7 | 27 | 20.2 | none | pass |
| L04 | -16.7 | 25.1 | 20.5 | none | pass |
| L05 | -16.3 | 26.4 | 22.4 | none | pass |
| L06 | -16.7 | 30.2 | 23.5 | none | pass |
| N10 | -16.2 | 24.3 | 19.6 | none | pass |
| L08 | -17.3 | 22 | 15.3 | none | pass |
| L09 | -17 | 22.9 | 16 | none | pass |
| L12 | -16.4 | 24.3 | 20.6 | none | pass |
| L10 | -17.6 | 23 | 15.5 | none | pass |
| L13 | -16.2 | 25.8 | 20.7 | none | pass |
| L14 | -16.2 | 24 | 18.9 | none | pass |
| L15 | -16.7 | 24 | 19.9 | none | pass |
| L16 | -19 | 90 | 67.7 | none | pass |
| L17 | -16.1 | 25.9 | 20.8 | none | pass |
| L18 | -17.7 | 24.1 | 16.3 | none | pass |
| L19 | -16.6 | 24.9 | 16 | none | pass |
| L20 | -16.5 | 24.1 | 19.7 | none | pass |
| L21 | -16.1 | 24.1 | 18.6 | none | pass |
| L22 | -16.5 | 24.8 | 19.3 | none | pass |
| N29 | -16.4 | 25.2 | 20.4 | none | pass |
| N30 | -16.1 | 23.6 | 20 | none | pass |
| L23 | -16.6 | 24.1 | 18.3 | none | pass |
| N32 | -16.7 | 24.1 | 18.8 | none | pass |
| L24 | -16.3 | 23.9 | 20.5 | none | pass |
| L25 | -17.4 | 23.8 | 18.3 | none | pass |

L16 ("Think about it") plays over silence: the score is pulled out completely before it and returns after it
(`video.json` `audio` automation), the one designed silence in the film.

## Designed sound moments (`video.json` `audio`)
- **Rewind:** "Let me say that again" is preceded by the score itself playing backwards for under a second, in the gap.
- **Silence before "Think about it":** music and effects out, back only after the line lands.
- **Lift into the series:** after "stands for Transformer" the score rises 2 dB under the opening of chapter four, then settles, and fades over the end titles.
