# Section Zero: story

Author: Hadi Nayebi. This file explains the story behind [TRANSCRIPT_LOCKED_ALL.md](TRANSCRIPT_LOCKED_ALL.md). If the two ever disagree, the transcript wins.

## Objective

Answer the question the video opens with (B001): *how does a language model turn words into numbers without losing their meaning?*

The viewer builds the answer themselves, one step at a time. Each unit stops where the current idea runs into trouble (B005) and invites the viewer to find the next move (B006). The answer comes in Unit 14: a single number can't hold a word's meaning, but a direction can. More numbers give directions more ways to differ, and inside a language model the words before a word adjust its direction. The video ends by naming that design as the birth of transformers and inviting the viewer to Chapter One.

## The arc

The story moves from a workshop table into the computer, then back to the workshop:

1. **Opening** (workshop): the question, the task, the promise to stop where an idea fails.
2. **One number** (a line): a number can name a word, but its arithmetic is false. Size works, but era has nowhere to go.
3. **Two numbers** (a plane): a position becomes a direction, and words can be alike in more than one way.
4. **Three numbers** (3D): speed gets its own axis. The houseboat and the cutter still look alike, but purpose has no room left. We step inside the computer.
5. **Inside the computer**: the arrows' origin is far away. Up close the tips look different, but they point the same way all along. Their average is "boatness", a made-up word that is planted here on purpose.
6. **Three at a time**: there are many possible properties, and we pick three. Choosing differently sorts things by purpose.
7. **Houses**: the boat journey repeats with houses (floor area, age, then material). Stepping back, the small steps become directions of their own (wood, brick, stone, patrol, sport, transport), and the directions form a concept space.
8. **Concept sphere**: add every concept and you get a hypersphere of about twelve thousand dimensions, almost all perpendicular. Neighbourhoods have shared steps, like gender and plurality. What they all share is English.
9. **Language space**: boat is carried into other languages. Translation pairs work like equations that training solves. Languages cluster by family.
10. **Follow boat home**: boat plus ness equals boatness. Tokens. Boat's families lead to inventions, then ideas, then "ness" itself, the quality of being. Stepping back reveals the token space: one straight direction in twelve thousand dimensions. Phantom origins let the picture show more than three dimensions at once, so the path may look bent where it passes them, but the direction itself stays straight (see VISUAL_REQUIREMENTS.md).
11. **Words add up**: phrases, dictionary definitions, sentences, paragraphs and books all have directions. A prompt is a direction, and the context window is everything the model is reading right now. Then the catch: the same word doesn't always point the same way.
12. **Attention**: "bank" has two meanings. Plain adding can't tell them apart. Each word borrows direction from every word before it, in varying amounts and over several passes. This is attention, from the 2017 paper. The knobs need far more equations than translation can give, and next-word guessing supplies them.
13. **Prediction**: "The river rose over its bank, and flooded the…" The blank is left open for the viewer. Candidates are weighed by closeness, and learned associations add a bias (town over village). Guessing again and again sets every knob, so everything the model knows comes from what people wrote.
14. **The answer and the invitation** (back at the workshop): the opening question is answered, the birth of transformers is named, the next episodes are previewed (from that paper to ChatGPT in under ten years), and the viewer is invited to Chapter One and to subscribe or follow.

## Unit map

| Unit | Beats | Purpose |
|---|---|---|
| 1 Opening and the task | B001–B008, B009 s1 | The question, the task, the contract: find the next move |
| 2 One number for every word | B009 s2–B020, B021 s1 | A number is a name tag but carries false arithmetic. Size works, era has nowhere to go |
| 3 Plane, direction, speed | B021 s2–B035, B035.1, B036 s1 | Two numbers give a point on a plane, a position becomes a direction, alike in more than one way. Speed needs a third direction |
| 4 Third number, purpose, into the computer | B036 s2–B048 | Speed axis, the picture is kept, houseboat ≈ cutter, purpose has no fourth direction in the room |
| 5 Inside the computer | B049–B056 (+B049.1, B052.1, B053.1) | Recap, room for one more direction, distant origin, local origin, same way all along, boatness |
| 6 Three at a time | B057–B065 (+B059.1) | Many properties, choose three, land on purpose |
| 7 Houses, then concept space | B066 … B079 (13 beats, flipped order) | House map mirrors the boats. Material splits look-alikes. Steps become directions. Concept space |
| 8 Concept sphere | B079.1–B082.8 | Hypersphere, about 12,000 numbers per word, surface only, gender and plurality steps, shared direction = English |
| 9 Language space | B083–B086.6 | Translation, language families, equations solved by training, the 2017 paper was tested on translation |
| 10 Follow boat home | B087–B094.1 (25 beats) | Tokens, the ness ride, the token-space reveal |
| 11 Words add up | B095–B098.3 | Phrases, definitions, books, prompt, context window, the catch |
| 12 Attention | B099–B102.3 | Bank, borrowing from earlier words, knobs, next-word equations |
| 13 Prediction | B103–B104.6 | The blank, closeness, bias, guessing sets the knobs |
| 14 The answer and the invitation | B106–B107.4 | Answer, birth of transformers, next episodes, Chapter One |

## Story rules (about meaning and wording, not about style)

- **Thirteen arrows.** Every local space is shown as one object with exactly 13 arrows. The step from a local view up to the next dimension also uses 13. Labels can vary (all 13 early on, 5–8 later), but the arrow count does not. The particular 13 can differ from view to view. The local 2D-to-3D build happens twice: once for boats, once for houses. **Never say "thirteen" in the narration.**
- **"Language models", not "transformers".** "Transformers" is said once only, near the end: "the birth of transformers".
- **"Direction"**, never "road", for an arrow's meaning.
- **"Chapter One"** is the name of the next part, not "Section One".
- **Boatness payoff.** Boatness is a made-up word, planted in Unit 5 and paid off in Unit 10 (boat + ness, then houseness, then inventions, then ideas, then ness as "the quality of being").
- **Things the narration points at must exist on screen**: the pictures kept in Units 3–4 (B033, B040) come back as "this photograph" in Unit 5 (B049). The workshop and tray from Unit 1 come back in Unit 14.
- **Recall lines echo earlier exact wording** (for example Unit 8's ending echoes Unit 5's "pointing the same way all along", and Unit 14's last line echoes B008's "the picture you develop here").

## Correctness constraints (true in every version)

- A language model only looks back: the words *before* a word adjust it, never the words after.
- Plain adding cannot tell the two meanings of "bank" apart. Never say the river sentence's meaning drifts toward money.
- Translation did help train the first attention knobs (the 2017 model learned attention on translation). It is just limited, so never say translation could not teach attention.
- No "coefficient", "weight" or "layer" in narration. The learned amounts are "knobs", first named in Unit 12.
- Prediction stays inside the computer. Unit 13 recalls Unit 8's surface ("about twelve thousand").
- Writing is about five thousand years old. B104.5: "Five thousand years of writing. Twelve thousand dimensions leave room for all of it."
- Language models existed before 2017. Transformers are one kind of language model, the kind behind today's chatbots.
- The 2017 paper led to ChatGPT in less than ten years.
