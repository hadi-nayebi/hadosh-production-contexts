# Script v8 against his original and against v7

## 1. Measured against his 345 published words

Method: lower-case word tokens (punctuation dropped), his published narration = `qa/voice-clips.json` L01-L25 (345 words). "Kept in order" is the longest in-order match (difflib SequenceMatcher, no autojunk). "His share" = his words kept in order ÷ words in the script. Script: `/home/claude/tools-v8/v8.py` (outside the project; re-run gives the same numbers).

| Script | Words | Growth | His words kept in order | His words present (any order) | His share of the script |
|---|---|---|---|---|---|
| Original (published L01-L25) | 345 | - | 345 (100%) | 345 | 100% |
| v7 (current take) | 390 | +13.0% | 344 (99.7%) | 344 | 88.2% |
| **v8** | **402** | **+16.5%** | **336 (97.4%)** | **344** | **83.6%** |

Inside his limits: about 80% his (83.6%), at most +20% growth (+16.5%), his chapters and their order unchanged.
- The one published word not heard is "industrialization". He says "the industrial revolution" in his own recorded narration (Nov 28 radio cut; see plan/TRANSCRIPT-r16.md, correction of Dec 20), so v8 keeps his spoken wording, as v6 and v7 did.
- The in-order figure drops from 99.7% to 97.4% only because his L13 (9 words) moves up two lines inside Act 2. Every one of those words is still his and still heard.

His named phrases, all heard in v8: "Did you know", "Let me say that again", "the same words, passing through again and again", "every token of it goes to work", "electron stream", "token stream", "a general form of intelligence", "Think about it", "the industrial revolution", "cognitive revolution" (now spoken; see line 25), "cognitive power", "holy grail", "patterns of language", "Attention Is All You Need", "agentic systems doing jobs", "from twenty seventeen to today", "an intuitive understanding", "how to live through it".

## 2. Line by line against v7

Keep = same words as v7 (the v7 audio can be reused). Every verdict is tied to his rules: his wording, connected lines, soft and clear for a general audience, facts right, no boat example, no side notes, an ending that does not give the answer.

| v7 line | Verdict | v8 | Reason |
|---|---|---|---|
| Did you know? | keep | 1 | His opener, which he asked for (Nov 28). |
| Three point two quadrillion tokens are processed every month. | keep | 2 | His words. The figure is Google's I/O 2026 number (facts.md; Google's I/O 2026 keynote post confirms 3.2 quadrillion a month). |
| A token is a word, or a piece of one. | keep | 3 | A general viewer cannot follow "tokens" without it. It matches facts.md (a short word or part of a longer one). |
| And that is Google alone, by Google's own count. | **change** → "And that number is Google alone, by Google's own count." | 4 | **Broken reference.** Once the token definition sits between the number and this line, "that" points at the definition ("a token is a word... and that is Google alone"). One word, "number", points it back at 3.2 quadrillion. |
| Its monthly processing grew by more than three hundred times in two years. | keep | 5 | His words. 9.7T (May 2024) to 3.2Q (May 2026) is about 330×, so "more than three hundred times" is right (facts.md). |
| To understand the scale, consider this: | keep | 6 | His words. |
| the usable public text written by people is estimated at three hundred trillion tokens. | keep | 7 | His words; Epoch AI estimate, said as an estimate (facts.md). |
| That's about a tenth of Google's monthly volume. | keep | 8 | His words; 300T ÷ 3.2Q ≈ 0.094 (facts.md). |
| Let me say that again. | keep | 9 | His emphasis beat. |
| Every month, Google alone processes more than ten times the estimated usable public text written by people. | keep | 10 | His words; 10.7× (facts.md). |
| The same words, passing through again and again. | keep | 11 | His words; supported without a figure (facts.md). |
| And here is what it does: | keep | 12 | His turn from how much to what for. |
| every token of it goes to work. | keep | 13 | His words. |
| A search comes back as a written answer. | keep | 14 | His words. |
| A voice becomes text; | keep | 15 | His words. |
| a long document, a summary. | keep | 16 | His words. |
| Millions of hours of speech become text. | **change**: same words, now led in by the new line 18 and placed after his translation line | 19 | **Listed prose.** In v7 the three single jobs are interrupted: two lines repeat the first two jobs at scale with nothing linking them, then a single job (translation) follows as if the list restarted. This is the middle-of-the-film listing he flagged on Dec 21. v8 keeps all his words and orders them as examples, then their scale, then one stream (line 21). |
| Billions of searches are answered in written words. | keep (same words, follows line 19 as before) | 20 | His words. See the facts note below. |
| Words written in one language are read in another. | **move** up, after "a long document, a summary." | 17 | Puts the four single jobs together, so the scale lines and "One stream does all of this" close the list instead of breaking it. Same words, same audio. |
| (none) | **add** "And it all adds up:" | 18 | The missing link from one job of each kind to their scale (millions, billions). Five words, no new claim. |
| One stream does all of this. | keep | 21 | v7's link into his electron/token comparison. It does its job. |
| If the electron stream was a general form of energy, the token stream is a general form of intelligence. | keep | 22 | His thesis, word for word. |
| And so humanity, with its machines, is now processing language at this scale. | keep | 23 | His line; v7's "And" ties it to the thesis. |
| Think about it. | keep | 24 | His beat, which he praised (Nov 28). |
| If the industrial revolution multiplied humanity's physical power, this could be the start of an era that multiplies humanity's cognitive power. | **change** → "...this could be the start of a cognitive revolution, an era that multiplies humanity's cognitive power." | 25 | **His named phrase was never spoken.** On Dec 20 he listed "the cognitive revolution" among his wording that must stay, and on Nov 28 he asked for its picture. No version so far says it. Three words make it heard, in parallel with "the industrial revolution" in the same sentence. "could be" keeps the claim soft. |
| What set this in motion? | keep | 26 | His words; Act 3 opener. |
| The trail leads back to a paper from twenty seventeen: | keep | 27 | His words. |
| Attention Is All You Need. | keep | 28 | His words; Vaswani et al. 2017 (facts.md). |
| By then, building AI models that could understand and translate language had long been a holy grail. | keep | 29 | His words. |
| And learning to predict the next word offered a way into the patterns of language. | keep | 30 | His line; v7's "And" joins the hope to the way in. |
| So a team at Google built a new architecture around attention. | keep | 31 | His words; Google Brain and Google Research (facts.md). |
| It could learn which earlier words mattered, and pay more attention to them when predicting the next word. | keep | 32 | His words; they carry what attention does now that the boat example is gone (and it stays gone). |
| The Transformer was born, the T in ChatGPT: a model of language that could learn from vast collections of text. | **change** → "The Transformer was born: a model of language that could learn from vast collections of text." + "Today, it is the T in ChatGPT." | 33, 34 | **Unclear for a general audience.** Wedging "the T in ChatGPT" into his sentence breaks it in two. Heard aloud, "the T in ChatGPT: a model of language" makes the letter T sound like the model, and the v7 take also has a 0.4 s stall inside "the T / in". v8 restores his sentence whole. The ChatGPT fact then lands last, as the bridge from 2017 to today, just before "In this series" (the T stands for Transformer, facts.md). |
| In this series, we will learn how one ability grew into another: | keep | 35 | His words. |
| how predicting the next word became agentic systems doing jobs. | keep | 36 | His words. |
| We will trace how it matured from twenty seventeen to today, and build an intuitive understanding of it: | keep | 37 | His words. |
| how to use it, and how to live through it. | keep | 38 | His words. |
| And we'll begin with a simple question: | keep | 39 | Hands the viewer to the next film. |
| how could a computer turn a word into numbers, and still keep its meaning? | keep | 40 | The next film's own opening question. It asks; it gives no answer and names no numbers. |

Summary: 34 v7 lines kept word for word (one of them moved). 3 lines changed (v8 lines 4, 25 and 33). 2 lines added (18, 34), each under ten words. Nothing cut except the four-word phrase "the T in ChatGPT", which is moved, not dropped.

## 3. Checked and left alone (no rule is broken, so no change for taste)

- "grew by more than three hundred times" is loose grammar, but it is his phrase and its meaning is clear.
- "And so humanity..." follows his thesis line with a mild leap ("so"), but it is his own turn from fact to meaning, and it reads as a natural spoken step.
- "every month" is said twice in Act 1. That is his repetition, and it carries "Let me say that again".
- No side notes, no stickers, no boat example, no numbers in the closing question.

## 4. Facts note for the fact table (plan/facts.md is not changed here)

Every number in v8 matches facts.md. Lines 19-20 make two scale claims that facts.md has no row for. Both are safe, and checked today:
- "Millions of hours of speech become text": about 500 hours of video are uploaded to YouTube every minute, which is roughly 21 million hours a month (Statista, "Hours of video uploaded to YouTube every minute"), and YouTube auto-captions it (YouTube blog, "One billion captioned videos"; Google Research, "Automatic captioning in YouTube").
- "Billions of searches are answered in written words": Google's AI Overviews had over 2 billion monthly users by July 2025 (TechCrunch, 2025-07-23), reported as 2.5 billion in June 2026 (Dataconomy, 2026-06-12). That is billions of written-answer searches a month at the least.

Suggested facts.md rows for the fact owner: the two above, plus the I/O 2026 keynote post (blog.google, "I/O 2026: Welcome to the agentic Gemini era") as the source for 3.2 quadrillion.
