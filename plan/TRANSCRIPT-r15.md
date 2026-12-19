# Transcript, round 15: what the v4 rewrite improved, what it weakened, and v5

Hadi, Dec 19: "The transcript upgrade has been better at some parts, but not good at other parts. You have to understand which part of it made better and which part of it still is weak."

## The measurement that explains most of it

Measured word by word (difflib, in order) against the published narration (qa/voice-clips.json L01-L25, 345 words):

| Script | Words | Growth | His words, in order, as a share of the script | Published words kept |
|---|---|---|---|---|
| v4 (rounds 11-14) | 400 | +15.9% | 40.8% | 47.2% |
| v5 (this round) | 405 | +17.4% | 81.2% | 95.4% |

The rule is 80% his, 20% room to grow. v4 stayed under +20% in length but rewrote more than half of his sentences in other words, so it was only 41% his. That is the main reason the "upgrade" felt weak in places: it swapped his voice and his claims for paraphrase. v5 goes back to his wording and keeps only the additions that earned their place.

## Line by line

Helped (kept in v5):

- **"Did you know?" opener (N01).** The film used to start mid-thought on a number. The question gives the viewer a way in.
- **Token definition (N02): "A token is a small piece of text: a short word, or part of a longer one."** A general audience can't follow "quadrillion tokens" without it.
- **The boat / dock / horse / post example (N-lines).** It lets the viewer feel attention working in their own head. It is the clearest new idea in the film.
- **"Tested on translation, it set new records."** A short, factual payoff for the 2017 paper.
- **"The T in ChatGPT stands for Transformer."** Connects the paper to the thing the viewer already knows.
- **The closing question: "how could a computer turn a word into numbers, and still keep its meaning?"** Leads straight into Chapter 1 (Section Zero opens on that question).

Weakened (reverted to his words in v5):

- **L06/L07 "Let me say that again. ... The same words, passing through again and again."** v4 dropped the repetition device and wrote "Much of it is the same text", which changes the meaning (it reads as "mostly duplicates"). His version is the emphasis beat of Act 1. Restored.
- **L14 "the token stream is a general form of intelligence".** v4 replaced his thesis with "one stream, many kinds of work", which loses the claim the whole film turns on. Restored, with one word softened: "is" became "may be", because it is a claim, not a measured fact, and the film is for a general audience (soft, not sharp).
- **L17 "an era that multiplies humanity's cognitive power".** v4's "the reach of our minds" diluted it. Restored, with "Think about it." before it.
- **L20 "a way into the patterns of language".** v4's "One way in was simple" lost what the way in leads to. Restored.
- **L19 "had long been a holy grail".** Restored. v4 dropped it to sound softer, but it is his phrase and it carries how long people tried.
- **L03/L04 scale lines ("To understand the scale, consider this ... That's about a tenth of Google's monthly volume").** v4's "How much is that?" was friendlier, but the rewrite blurred the comparison. His two-step version is clearer, so it is back.
- **Act 2 opener "And here is what it does: every token of it goes to work."** Restored in place of v4's "So where does it all go?", which asked a question the next lines don't answer as a place.
- **Act 4 series lines (L24/L25).** v4's list ("to writing, to conversation, to using tools...") promised a chapter list the series hasn't fixed. His two sentences are back.

Not restored, on purpose:

- **"Millions of hours of speech become text. Billions of searches are answered in written words."** They repeat the two job lines just before them ("A voice becomes text", "A search comes back as a written answer"). Dropping them keeps Act 2 inside its time and the growth budget.

## v5 script

See plan/script-v5.txt (405 words, +17.4%, 81.2% his).

## Voice

The cut keeps the v4 take until a v5 take arrives, because the film's timing is built on the recorded word onsets. A new continuous take of v5 is requested through HQ (s-claude-q4-006), delivered to the shared Drive folder as before.
