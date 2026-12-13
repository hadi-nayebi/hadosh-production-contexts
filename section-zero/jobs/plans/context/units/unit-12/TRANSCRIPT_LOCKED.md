# Unit 12 — TRANSCRIPT LOCKED (v6), locked by Hadi 2026-12-13 06:58 EST
Hadi 06:58: "twelve and fourteens are good so let's lock all of our transcripts now at this stage we may have other adjustments later … when we are improving the visual layer … for the ones that we don't have visuals their transcripts are prone to be adjusted to fit with the visual". Units without visuals may be adjusted in the visual pass.

## BEAT IDS RECONCILED at lock (UNIT12-LOCK row 12800, 2026-12-13 07:04 EST)
Narration unchanged (asserted by units/unit-12/lock_u12_u14.py). v6 draft letter B101.0a broke BEAT_IDS.md (letters = versions), so the insert after original B101 is a point number: B101.0a→B101.1, B101.1→B101.2 (same class as the Unit 13 lock, row 12550). Draft files v1–v6 keep their old ids (history only). Closes row 12780 CTX-B101-RENUMBER.

# Unit 12 — Attention — transcript v6 (Ravi, 2026-12-13 06:47 EST; v5 + context-window link per Hadi 06:44)
Rebuilt on Hadi's lens 05:55 (v3/merged plan rejected: "very bad", Unit 13 ~20 s, prediction used up in Unit 12).
Flow: Unit 11 catch → language is tricky: same spelling, different meaning (bank) → on its own bank's direction can't decide → we understand words in context → previous words must change the meaning, and all they have is their direction → each word borrows direction from every word before it → still adding, but no longer one simple sum (visual carries the complexity: arrows from every earlier word) → not equal amounts, and again pass after pass → attention + 2017 paper → new knobs → translation got directions close but can't set the knobs → a different kind of equation: next-word guessing, free in all text → hinge to Unit 13 (prediction itself is Unit 13).
Rules: deciding words before "bank" (look back only); no coefficient/weight/layer; no made-up terms; narration never describes the picture.

| Beat | Narration | Visual (not spoken) |
|---|---|---|
| B099 | Language is tricky. Some words are spelled the same, but mean different things. Take bank. | token space left; "bank" appears right, its arrow sitting between the money family and the river family, both faintly lit |
| B099.1 | The river rose over its bank. She paid the cash into the bank. | the two sentences build one above the other, each word with its own arrow |
| B099.2 | On its own, bank brings the same direction to both. Add it the way we have so far, and the two sentences can't tell their banks apart. | plain tip-to-tail sums; both "bank" arrows identical; river total tilts toward money and wobbles |
| B099.3 | We never mix these up, because we read every word in its context. | hold; the river sentence glows as a whole |
| B100 | So the words before bank have to change what it means. And the only thing they have is their direction. | earlier words' arrows brighten; nothing connects yet |
| B100.1 | Bank borrows some of theirs. River pulls it toward water. Cash pulls it toward money. | threads run back from "bank" to every earlier word; each bank arrow turns into its own family |
| B100.2 | It's still adding, but not one simple sum anymore. Every word takes a little from every word before it, and its direction keeps turning. | threads from every word to every earlier word; whole sentence re-points at once |
| B100.3 | Not every word lends the same amount. River lends a lot. "The" lends almost nothing. | thread thickness shows how much is borrowed, never labelled |
| B100.4 | And they don't look back just once. Again and again, each word looks back, and its meaning gets deeper. | stacked copies of the sentence, threads redrawn on each; bank's arrow settles further into the river family |
| B101 | This looking back is called attention. Google's 2017 paper put it right in the title: Attention Is All You Need. | ATTENTION lettered once; paper title card + link card to "3.2 Quadrillion Tokens" (callback on screen, not spoken) |
| B101.1 | Remember the context window, everything the model is reading right now? That's how far a word can look back. Every word in your prompt borrows from every word before it. | pull back: the river sentence sits inside the context window from Unit 11, among many lines; threads reach back across all of it |
| B101.2 | But how much should each word lend, and to which? That's a whole new set of knobs to set. | threads flicker, unsure |
| B102 | Translations helped set the first ones. But there are only so many translations, and there are a lot of knobs. We need far more equations. | language space glimpse (Unit 9), then back to the sentence |
| B102.1 | Luckily, there's one kind we have plenty of, and it's simple. Hide the next word, and guess it. | sentence with a blank at the end |
| B102.2 | Every page ever written already holds the answers. Each word is the answer for the words before it. | text streams past, each next word lighting as its own answer |
| B102.3 | And to guess the next word well, a model has to know how every word before it shapes the meaning. | the blank waits; threads from every word lean toward it → Unit 13 |

## v4 → v5 changes (Hadi score 90)
- B099.2 objective fix: v4 claimed the river sentence drifts toward money; nothing makes money win. Now: simple adding can't tell the two banks apart (true, and it is the problem).
- B100.1 drop repeated "So" (B100 already opens with it).
- B102 objective fix: v4 said translation couldn't set the knobs, but the 2017 model learned attention on translation (Unit 9 B086.5 says so). Now: translations helped set the first ones, but they are limited; the knobs need far more equations.
- B102.1 "there's plenty of it" had no clear "it"; now "one kind we have plenty of".

## v5 → v6 (Hadi 06:44: connect attention's context to the LLM context window)
- NEW B101.0a right after attention is named: recalls Unit 11 B098's exact phrase ("context window, everything the model is reading right now"), says that's how far a word can look back, and that every word in your prompt borrows from every word before it. Placed in Unit 12 because Unit 11 (locked) introduced the window and Unit 12 is where context and attention live; Unit 13 locked untouched.
