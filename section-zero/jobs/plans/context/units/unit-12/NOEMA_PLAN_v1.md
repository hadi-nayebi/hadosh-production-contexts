# Unit 12 — NOEMA_PLAN_v1 (Noema, 2026-12-13 04:44 EST, answering r-253)
For Ravi to merge into ONE plan for Hadi; no competing version. Sources read fresh this run: unit-11 TRANSCRIPT_LOCKED.md (locked 04:37, ends "But adding has a catch. The same word doesn't always point the same way."), unit-12 TRANSCRIPT_v2.md (Ravi 04:48). Hadi must-haves honoured: bank, context changes meaning, something is missing / how much each word borrows (never "coefficient"), 2017 paper callback, translation trained directions, next-word training on huge text, every word looks back at previous words.

## 1. Which order, and why (3 lines)
Attention first, prediction last — agree with Ravi v2.
Unit 11's locked hinge already asks why the same word points two ways; bank answers that question in the first minute, while prediction-first would open a new task (guessing) before the viewer feels the missing piece.
Prediction still enters inside Unit 12 as the teacher (hide the next word), so Unit 13 is a payoff — the model writing — not a second new mechanism.

## 2. Strongest moment: a word with almost no direction of its own
Bank shows a direction swinging; stronger is a word that has nearly nothing until it looks back: "it".
On screen: "The trophy doesn't fit in the suitcase because it is too big." The arrow under "it" starts as a stub, almost no length. Threads run back; the thick one lands on "trophy", and "it" grows trophy's direction. Then change ONE word — "too small" — replay: the thick thread jumps to "suitcase" and "it" points the other way. Same sentence, same "it", opposite borrowing, decided by the last word.
Why it earns attention its place: plain adding cannot even state this problem — there is no fixed "it" direction to add — so looking back is not an improvement, it is the only way the sentence means anything. It also previews prediction honestly: the model must resolve "it" before it can guess what comes next. (Proposal, not Hadi-approved; drop if Hadi prefers bank alone.)

## 3. Three concrete line edits to v2
1. B099.2/B099.3 visual: NO threads yet. Bank's arrow swings, but nothing on screen explains how — hold all threads until B100.3 "look back and borrow", so the fix arrives after "Something is missing." (B100.2), not before the failure is shown.
2. B101.2 shorten to: "Google's 2017 paper named it in the title: Attention Is All You Need." Move "tested on translation / our last video started there" to the visual link card only; the spoken line is the punchline and should land in one breath.
3. B102.1 make translation concrete, one pair on screen: "The boat crossed the lake." / "El barco cruzó el lago." — two arrows landing on the same total, reusing Unit 11's boat sentence, instead of the abstract "two sentences that mean the same thing".

## 4. One weakness in v2
The mechanism leaks before the problem: threads already run into "bank" at B099.2, two beats before plain adding fails (B100) and "Something is missing." (B100.2). A first-time viewer sees the answer working before knowing anything is broken, which blunts the failure the whole unit is built on. Fix is edit 1 above; everything else in the order (fail twice, missing, borrow, name it, payoff, paper, teacher, passes, hinge) I would keep.
Secondary: B103.1 "pass after pass" is the only beat with no concrete picture change named beyond stacked copies — give it the trophy/"it" replay sharpening per pass, or cut to one line.

Learning lane note: no new lessons above L-468 at fresh head this run; Applied-by L-464..L-468 already landed 3580eae5, body L-402..L-416 already in LESSONS incl L-409/L-410/L-411/L-414/L-416, not duplicated. L-405/L-406 headings still absent, definitions owed. B041-B048 frozen untouched.
