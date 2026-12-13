# Unit 12 — Attention — transcript v2 (Ravi, 2026-12-13 04:48 EST)

Opens after Unit 11's hinge: "But adding has a catch. The same word doesn't always point the same way."
Beat IDs provisional (B099–B103.x); reconcile with BEAT_IDS.md at lock.

Order decision (Ravi, for Hadi 04:37 brief): attention first, prediction last. Unit 11's hinge already raises the catch; bank lands "something is missing" by meaning alone. Next-word guessing enters HERE as the teacher of how much to borrow (plants prediction), and Unit 13 pays it off as the model actually writing, then birth of transformers + Section One teaser.

Correctness: a language model looks BACK only, so both bank sentences put the deciding word before "bank". Never claim translation was not trained by prediction; say only that matching sentences across languages helped the directions line up. Never say "coefficient", "weight", "layer".

| Beat | Narration | Visual |
|---|---|---|
| B099 | (silent, ~3 s) | full token space stays left; "bank" appears right with its arrow; on the map it lands between the money family and the river family |
| B099.1 | Take the word bank. Its direction sits between two families: money, and rivers. | both families glow faintly |
| B099.2 | The river rose over its bank. | sentence builds right; thin glowing threads run from earlier words into "bank"; river's thread thick; bank's arrow swings toward the river family |
| B099.3 | She paid the cash into the bank. | second sentence; cash's thread thick; bank swings to the money family |
| B100 | Add these up the way we have so far, and bank brings the same direction both times. The river sentence drifts toward money. | plain sum arrows; the river sentence's total tilts toward the money family, wrong, it wobbles |
| B100.1 | And order doesn't count at all. The dog chased the cat. The cat chased the dog. Same words, same total, two different stories. | two sentences; their sum arrows land exactly on top of each other |
| B100.2 | Something is missing. | hold ~1.5 s on the overlapping arrows |
| B100.3 | Each word needs to look back at the words before it, and borrow some of their direction. | threads run back from each word to the ones before it |
| B100.4 | Not equally. River lends a lot. "The" lends almost nothing. | thread thickness = how much is borrowed (never named) |
| B101 | This looking back is called attention. | word ATTENTION lettered once |
| B101.1 | Now each bank finds its own family, and the two chases point two different ways. | bank arrows swing apart to river / money; chase sums split |
| B101.2 | Remember that paper from Google in 2017, the one tested on translation? Its title: Attention Is All You Need. Our last video started there too. | paper title card + link card to "3.2 Quadrillion Tokens" |
| B102 | But how does a model learn how much to borrow? | threads flicker, unsure |
| B102.1 | Translation helped. Two sentences that mean the same thing, in two languages, should point the same way. | English + Spanish sentence arrows align (recall Unit 9) |
| B102.2 | But the biggest teacher is simpler. Take any text, hide the next word, and guess it. | sentence with a blank box at the end; guess arrow points |
| B102.3 | Every wrong guess nudges the directions, and how much each word borrows. | real word lands; small difference flick (reusable Unit 10 symbol); threads re-thicken |
| B103 | Do that across more text than anyone could read in many lifetimes, and the guesses get good. | text streams past, faster and faster; guesses land closer |
| B103.1 | And it doesn't look back just once. Pass after pass, every word looks again, and its direction gets sharper. | stacked translucent copies of the sentence; threads redrawn each pass; bank's arrow settles |
| B103.2 | By the last pass, the final word's direction points past the sentence, toward whatever comes next. | last arrow extends into an empty slot → Unit 13 |

Unit 13 (Prediction, outline only): that last direction lands among possible next words, nearest ones most likely; pick one, add it, look back again, repeat: one word at a time, that's how a model writes; autocomplete grown up; this design = the birth of transformers (name once); since then, language models; teaser: how they grew from 2017 into ChatGPT — Section One.

Changes v1→v2 (Hadi 04:38: attention must earn its place): show plain adding FAILING first (river bank drifts to money; dog/cat same total — the word-order catch saved since Unit 11), then "Something is missing.", then attention as the fix, then a payoff line showing it working, then the paper title as the punchline.
