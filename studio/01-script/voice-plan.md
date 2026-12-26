# Voice plan for script v8

Base take: `wt/assets/voice/Quadrillion-v7-take01.flac`, with word timings in `Quadrillion-v7-take01-words.json`.
- Settings: ChatterboxTTS 0.1.2, reference approved-unit-one-voice.mp3, exaggeration 0.25, cfg 0.5, temperature 0.65.
- Pronunciations: "read in another" → "red", "ChatGPT" → "Chat G P T".
- Times below are seconds in that take. The v7 take puts an authored silent hold at every comma, colon and full stop: 0.59 s at commas, 0.65 s at colons, 0.50 s between sentences, 0.70-0.80 s at act breaks. So every cut point named here falls inside a silence, and no cut lands inside a word.

## A. Reused from the v7 take (same words, audio and word timings kept)

| v8 | Words | v7 take span (s) |
|---|---|---|
| 1 | Did you know? | 0.12-0.85 |
| 2 | Three point two quadrillion tokens are processed every month. | 1.35-4.53 |
| 3 | A token is a word, or a piece of one. | 5.03-7.27 |
| 5 | Its monthly processing grew by more than three hundred times in two years. | 11.32-15.05 |
| 6 | To understand the scale, consider this: | 15.55-17.85 |
| 7 | the usable public text written by people is estimated at three hundred trillion tokens. | 18.50-22.93 |
| 8 | That's about a tenth of Google's monthly volume. | 23.43-25.53 |
| 9 | Let me say that again. | 26.03-27.02 |
| 10 | Every month, Google alone processes more than ten times the estimated usable public text written by people. | 27.72-34.27 |
| 11 | The same words, passing through again and again. | 34.77-37.47 |
| 12 | And here is what it does: | 38.27-39.25 |
| 13 | every token of it goes to work. | 39.90-41.35 |
| 14 | A search comes back as a written answer. | 41.85-43.77 |
| 15 | A voice becomes text; | 44.27-45.41 |
| 16 | a long document, a summary. | 46.06-47.90 |
| 17 | Words written in one language are read in another. (moved: plays after line 16) | 54.13-56.89 |
| 19 | millions of hours of speech become text. | 48.40-50.60 |
| 20 | Billions of searches are answered in written words. | 51.10-53.63 |
| 21 | One stream does all of this. | 57.39-58.76 |
| 22 | If the electron stream was a general form of energy, the token stream is a general form of intelligence. | 59.26-64.99 |
| 23 | And so humanity, with its machines, is now processing language at this scale. | 65.49-70.68 |
| 24 | Think about it. | 71.18-71.83 |
| 26 | What set this in motion? | 80.90-82.11 |
| 27 | The trail leads back to a paper from twenty seventeen: | 82.61-85.10 |
| 28 | Attention Is All You Need. | 85.75-87.14 |
| 29 | By then, building AI models that could understand and translate language had long been a holy grail. | 87.64-93.05 |
| 30 | And learning to predict the next word offered a way into the patterns of language. | 93.55-97.40 |
| 31 | So a team at Google built a new architecture around attention. | 97.90-100.92 |
| 32 | It could learn which earlier words mattered, and pay more attention to them when predicting the next word. | 101.42-106.27 |
| 35 | In this series, we will learn how one ability grew into another: | 114.83-118.64 |
| 36 | how predicting the next word became agentic systems doing jobs. | 119.29-122.74 |
| 37 | We will trace how it matured from twenty seventeen to today, and build an intuitive understanding of it: | 123.24-128.74 |
| 38 | how to use it, and how to live through it. | 129.39-131.62 |
| 39 | And we'll begin with a simple question: | 132.12-133.86 |
| 40 | how could a computer turn a word into numbers, and still keep its meaning? | 134.56-138.56 |

Clauses reused inside changed lines (each one is cut at an authored hold):

| v8 | Reused words | v7 take span (s) |
|---|---|---|
| 4 | by Google's own count. | 9.69-10.82 |
| 25 | If the industrial revolution multiplied humanity's physical power, | 72.53-75.78 |
| 33 | The Transformer was born | 106.77-108.01 (spoken with a continuing comma; v8 has a continuing colon) |
| 33 | a model of language that could learn from vast collections of text. | 111.08-114.03 |

## B. New take: four short spans, 34 words in all

Record each span with the v7 settings and pronunciations, as its own sentence span. Exact words:

1. **v8 line 4, first clause:** `And that number is Google alone,`
2. **v8 line 18:** `And it all adds up:`
3. **v8 line 25, second clause:** `this could be the start of a cognitive revolution, an era that multiplies humanity's cognitive power.`
4. **v8 line 34:** `Today, it is the T in ChatGPT.` ("ChatGPT" said "Chat G P T", with no stall between "T" and "in")

Fallback, so the voice agent needs only one round trip: also record the three changed lines whole, in case a clause join sounds wrong when it is listened to.
- `And that number is Google alone, by Google's own count.`
- `If the industrial revolution multiplied humanity's physical power, this could be the start of a cognitive revolution, an era that multiplies humanity's cognitive power.`
- `The Transformer was born: a model of language that could learn from vast collections of text.`

The fallback matters most for line 33. The reused "The Transformer was born" was spoken before a comma; if it does not sit naturally before the colon hold, use the whole-line take.

## C. Assembly order and holds (same hold values as v7)

The order runs 1 … 16, then 17 (the moved translation line), 18, 19, 20, 21 … 40.
- Before line 12, 26 and 35 (act breaks): 0.80 s.
- At colons: 0.65 s, after lines 6, 12, 18, 27, 33 (inside the line), 35, 37 and 39.
- At commas inside lines: 0.59 s.
- Between sentences: 0.50 s.
- Before "Think about it." and after it: keep the v7 holds (0.50 before, 0.70 after).

Expected narration length: v7 is 138.8 s. v8 adds "number", "And it all adds up:" and "a cognitive revolution,", and it trades "the T in ChatGPT:" for "Today, it is the T in ChatGPT.". That is about +4 s, so roughly 2:23 of narration and a film of about 2:28, well inside his 3-minute limit.

After assembly, re-run forced alignment on the joined file to get v8 word timings (`01-script/voice/` per the studio plan). The boards and animatic are timed to that file, not to the v7 timings.
