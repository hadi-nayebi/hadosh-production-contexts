# Section Zero — Ending options A / B / C (B087 → river, then Attention → Prediction)

OBSERVE job, f9184ea9, 2026-12-10. This is a planning proposal for Hadi. Nothing here is approved. Times are scene-clock targets, not measurements.

## Current state
- **Beats:** U07 text calculator (B087–B099) and U08 map → river (B100–B107) run 565.98–738.18 s (2:52) in the scene JSON. Narration is in the scene JSON beats.
- **Status:** Hadi is not yet convinced the text calculator lands. Two Doc comments are deferred: #33 (B088 "a vessel made to travel on water" is confusing) and #21 (don't start with "Imagine", B105).
- **ChatGPT decisions kept in every option:**
  - one boat target throughout, with the king/queen analogy removed (story-review N04–N05);
  - the term "text calculator" named once, right after its first test (N37);
  - the container counterexample ("store water");
  - cl100k_base pieces `boat` + `ness` (ids 15688, 2136, purpose-and-text README);
  - 12,288 = largest GPT-3 width (Brown et al. 2020, Table 2.1);
  - the bank question asked before the camera exits to the river;
  - both bank sentences kept for Attention and "muddy…" kept for Prediction (text-calculator-plan, next-session);
  - arrows labelled as teaching symbols, not measured embeddings.
- **Covered headword:** story-review N08–N10 already chose to cover the dictionary headword so the viewer retrieves the word. That directly answers comment #33, so A, B and C all open with it.

## The three options
| | A — Sharpen the crossing | B — Name tags come home | C — The keeper's journey |
|---|---|---|---|
| Idea | Keep ChatGPT's restored order and fix the flagged lines | Token ID = name tag (pays off B011); the calculator is the tray again | The keeper's crossing is the visual spine; the camera ends where the keeper lands |
| Scale ladder | sentence → paragraph → chapter → book | sentence → paragraph, with the book as one line | sentence → lantern → journey map |
| Bridge to Attention | the word "borrow" from the houseboat/wood beat, then bank → river | all the calculator's weight dials are set equal: "should every word get an equal say?" | the river is where the story ended |
| Target length | ≈ 2:50 | ≈ 2:20 | ≈ 2:40 |
| New voice lines | ~2 (B105 rewording) | ~5 | ~4 |
| Main risk | still long and list-like; stays abstract | token ids must stay a side detail; loses the chapter/book payoff | primes bank toward the river; drops "borrow" |

**Infographics** (1080 wide, tall phone pages):
- [ending_option_A.png](sandbox://workspace/your_files/section-zero/ending/ending_option_A.png)
- [ending_option_B.png](sandbox://workspace/your_files/section-zero/ending/ending_option_B.png)
- [ending_option_C.png](sandbox://workspace/your_files/section-zero/ending/ending_option_C.png)

## Shared bridge (all options), from ChatGPT's Words-as-Directions draft
- **Attention = borrowing directions.**
  - "After paddling for an hour, I pulled my canoe onto the bank." Later: "With a check to deposit, I walked to the bank."
  - Bank keeps the same starting arrow. Earlier words lend it unequal amounts, and choosing those weights is attention.
- **Prediction = predicting a direction.**
  - "…onto the muddy…": bank? shore?
  - The direction at "muddy" is compared with each candidate next word, and the scores become probabilities. Both options stay visible.
- **Science caveat:** keep Attention (context in a forward pass) separate from training (next-token prediction and weight updates).

## Recommendation: B, with two things kept from A
1. **Why B:**
   - It ties the calculator back to the opening, where a number is only a name tag and the direction carries the meaning. That makes the concept feel discovered rather than added, which goes straight at Hadi's "not convinced".
   - It also makes the hand-off to Attention a question the viewer feels: why should every word count the same?
   - It is the shortest option.
2. **Keep from A:** the houseboat/wooden-boat "borrow" line, as one beat before 12,288, so that "borrowing" is already familiar when Attention defines it.
3. **Keep from C:** if the book line goes, keep the lantern sentence so "finding the way home" still pays off.

Cost: about 5 new cloned-voice lines (via ChatGPT / HQ.json) and a calculator visual built in the tray's style. I don't have an estimate for building that visual yet: there are no measured STATS rows for a new device of this kind.

## Open questions for Hadi
1. Which option, or which mix?
2. Should token id numbers appear on screen at all, or only the idea of a name tag?
3. Keep all four scale steps (sentence → paragraph → chapter → book), or stop at the paragraph?
4. Is the river still the exit, with Attention opening there? ChatGPT marked the river transition as "still open".
5. Where do Attention and Prediction live: as U09/U10 in this video, or as the next videos? The JSON placeholders say "placement unknown".

## Sources
- **GitHub `section-zero/opening-1d`:**
  - text-calculator-plan.md
  - text-calculator-finished.md
  - ending-revision.md
  - refinement/story/story-review.md
  - next-session.md
  - void/purpose-and-text/README.md
- **Local:**
  - plans/CONTEXT.md (Words-as-Directions draft summary, Doc comments)
  - scene JSON beats B078–B107 and units U07–U10
