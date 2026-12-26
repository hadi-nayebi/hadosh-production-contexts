# Review of script v8 (transcript team, independent reviewer)

Reviewer did not write the script. Checked against his published narration (qa/voice-clips.json L01-L25), script v7, plan/facts.md, his verbatim notes (prior/r2-hadi-verbatim.md, plan/TRANSCRIPT-r16.md quote of Dec 20), the standing review gate, and Google's own I/O 2026 keynote post (fetched today).

## Verdict

**LOCK the script words as written (all 40 lines, 402 words).** No rule is broken and no fact is wrong.

The voice plan needs **two required changes** before recording (section 4). Neither one changes a word of the script.

## 1. Measures (re-measured independently)

Method: lower-case word tokens, punctuation dropped; the narration column of the v8 table (the Plain text block gives the same tokens). Longest in-order match is difflib SequenceMatcher with autojunk off. Any-order is a multiset overlap. Own script: /tmp/rv/m.py.

| | Words | Growth vs his 345 | His words kept in order | His words present (any order) | His share of the script (in order / any order) |
|---|---|---|---|---|---|
| His published L01-L25 | 345 | - | 345 | 345 | 100% |
| v7 | 390 | +13.0% | 344 | 344 | 88.2% / 88.2% |
| **v8** | **402** | **+16.5%** | **336 (97.4%)** | **344 (99.7%)** | **83.6% / 85.6%** |

These match the writer's numbers exactly. Limits: his share about 80% (83.6% on the strict measure), growth at most +20% (+16.5%). Pass.
- The only published word not heard is "industrialization". It is replaced by "the industrial revolution", his own recorded wording (TRANSCRIPT-r16 correction).
- The in-order drop from v7 comes only from his L13 moving up two lines inside Act 2. That edit is inside a chapter, which his Dec 13 allowance permits ("full editorial pass inside each chapter; chapters stay").
- His named phrases are all heard: electron stream, token stream, cognitive revolution (restored in line 25, as he asked on Dec 20: "...the electron stream and the token stream, the cognitive revolution"), every token of it goes to work, the same words passing through again and again, holy grail, Attention Is All You Need, agentic systems doing jobs, how to live through it.
- Story structure is kept: fact (Act 1), now and what it could mean (Act 2), how it started in 2017 (Act 3), invitation to the next chapter (Act 4).
- The boat example is out. No side notes. The closing question shows no numbers and gives no answer: it names "numbers" only as the premise and leaves the "how" open.

## 2. Facts (every number)

| Line | Claim | Check | Result |
|---|---|---|---|
| 2 | 3.2 quadrillion tokens a month | Google I/O 2026 keynote post (blog.google, "I/O 2026: Welcome to the agentic Gemini era"): "that number jumped 7x to over 3.2 quadrillion per month". Nothing newer at whole-Google scale: the Q3 2026 earnings remarks give only the first-party API rate (about 32 billion tokens a minute), a different measure. | correct ("over"; the script's figure is a safe floor) |
| 4 | Google alone, by Google's own count | The same post: Google's CEO reporting Google's own figure, "across our surfaces" | correct |
| 5 | more than 300 times in two years | The same post: "Two years ago, we were processing 9.7 trillion tokens a month". 3.2e15 / 9.7e12 ≈ 330 | correct |
| 7 | usable public text ≈ 300 trillion tokens, said as an estimate | Epoch AI (Villalobos et al.), facts.md | correct |
| 8, 10 | about a tenth; more than ten times | 300T / 3.2Q ≈ 0.094; 10.7× | correct |
| 11 | the same words pass through again and again | facts.md (Gemini context-caching docs); no figure is claimed | supported |
| 19 | millions of hours of speech become text | No facts.md row. Writer's support (YouTube uploads about 500 h a minute, auto-captioned) holds at "millions" | supported; facts.md row to add |
| 20 | billions of searches answered in written words | The I/O 2026 post: "AI Overviews now has over 2.5 billion monthly active users" | supported; facts.md row to add |
| 27-28 | 2017 paper, Attention Is All You Need | Vaswani et al. 2017 | correct |
| 31 | a team at Google | Google Brain and Google Research (plus one co-author from the University of Toronto) | correct |
| 34 | the T in ChatGPT is the Transformer | GPT = Generative Pre-trained Transformer | correct |

## 3. Line-by-line findings on the script words

- **Transitions.** Every join connects. Line 4 "that number" fixes a real broken reference that v7 had: after the token definition, "that" pointed at the definition. Line 18 "And it all adds up:" turns the single jobs into their scale. Line 21 "One stream does all of this." leads into "stream" in line 22. Line 34 is the bridge from 2017 to today, just before "In this series". Act 2 no longer reads as a list: the jobs come first, then their scale, then one stream.
- **One hearing.** The longest new sentence is line 25 (24 words). It is parallel to its own first half ("the industrial revolution ... physical power" / "a cognitive revolution ... cognitive power"), so it follows on one hearing. Splitting the v7 line 33 into lines 33 and 34 removes a parse trap: in v7, "the T in ChatGPT: a model of language" made the letter T sound like the model.
- **Spoken form.** Numbers are written as spoken words: "three point two quadrillion", "three hundred trillion", "twenty seventeen". "read" and "ChatGPT" are mapped in the voice settings. No other heteronym is at risk in new words. "live" (line 38) and "AI" (line 29) are reused audio: see the listen checks in section 4.
- **Beats.** Each line's beat is one visual idea, tied to its words. Lines 35-36 and 37-38 each split one sentence at a colon, and their beats continue one idea across the split, which is correct for a colon join.

## 4. Voice plan

Facts about the v7 take (from Quadrillion-v7-take01-words.json): synthesis was "natural-speed sentence spans" with one seed per sentence span, and every inside pause was replaced by an authored hold (0.59 s at every comma, 0.65 s at colons, 0.50 s between sentences). So each v7 sentence, all its clauses included, came from one generation, and every cut point the plan names does fall in silence. Measured: each reused span begins and ends at the stated hold (gaps of 0.50, 0.59, 0.65 or 0.70 s), and no cut lands inside a word.

### Required

**V1. Lines 4 and 25: use the whole-line takes as the primary audio, not clause joins.**
- Change in voice-plan.md section B: make "And that number is Google alone, by Google's own count." and "If the industrial revolution multiplied humanity's physical power, this could be the start of a cognitive revolution, an era that multiplies humanity's cognitive power." the takes that are used. Drop the clause joins for these two lines, and keep the clause joins only as the fallback.
- Reason: the plan splices a newly generated clause onto a v7 clause inside one sentence. A new generation has its own seed and its own pitch onset and level, so the join brings a pitch and energy reset mid-sentence, behind a comma that the listener hears as continuing. That is the unnatural narration join his gate fails ("unnatural pauses in animation and narration"; Dec 14 note on the "sped/slowed takes"). The plan already orders both whole lines, so this costs nothing.
- Line 33 is different: both halves come from the same v7 sentence generation, and "born," was already said with a continuing intonation. The join is safe. Keep it, with the whole-line take as fallback, as the plan says.
- Lines 18 and 34 are whole new sentences, joined at sentence or colon holds. Those joins are safe.

**V2. Line 34: fix how the letter "T" is spoken, and add an acceptance test.**
- Change in voice-plan.md section B, item 4. Synthesis text: `Today, it is the tee in Chat G P T.` (the display and subtitle text stays "Today, it is the T in ChatGPT.").
- Acceptance test: after forced alignment, "T" lasts at least 0.15 s, and the gap between "T" and "in" is at most 0.15 s. Otherwise regenerate.
- Reason: the same words failed in the v7 take. "T" aligned at 108.78-108.80 s (0.02 s, so the letter was nearly swallowed), and a 0.40 s stall follows before "in" (108.80 → 109.20). The plan asks for "no stall" but gives no way to get it or check it. "The T" is the whole point of the line, so it has to be heard clearly.

### Listen checks on reused audio (verify; no change unless it fails)
- Line 29 "AI": it aligns at only 0.18 s (89.05-89.23), short for two letters. Confirm it is heard as "A I". If it is not, regenerate line 29 with "AI" → "A I".
- Line 38 "live": confirm it is said /lɪv/ ("give"), not /laɪv/. Its 0.16 s length suggests it is right.
- Line 17 "read": confirm it is said "red" (mapped in the v7 take).

## 5. Optional (taste; not required)

1. Line 4: "And that number is Google alone" puts "Google" where a description of the number is expected. It is his own elliptical form ("that is Google alone") and clear in speech. "And that number is for Google alone, by Google's own count." would read more cleanly, for +1 word (403, +16.8%). Not required.
2. Line 3: "A token is a word, or a piece of one" defines text tokens. Google counts tokens "across our surfaces", which may include image, audio and video tokens. This is the standard simplification, and the comparison it feeds is his. Boards should not show the whole month as written words beyond what lines 7-11 already claim.
3. Line 18: "adds up" can also mean "makes sense". The colon and the scale lines that follow make the meaning clear, so leave it unless a listener stumbles.
4. For the fact owner: facts.md should add rows for lines 19 and 20, and its line-2 quote should read as the post does: "jumped 7x to over 3.2 quadrillion per month". The source to cite for 3.2 quadrillion, 9.7 trillion and 2.5 billion AI Overviews users is the I/O 2026 keynote post.
