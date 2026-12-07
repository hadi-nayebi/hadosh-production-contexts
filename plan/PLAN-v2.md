# 3.2 Quadrillion — Claude 3D cut, v2 plan

v1 review (Hadi, 25/100): the narration slows down unnaturally; the timing is off; the visuals have no clear style
and the quality is poor. v2 may expand the transcript inside the fixed structure:
**1 hook (3.2 quadrillion) → 2 a new era → 3 the origin story → 4 the invitation to the series**, for a general,
non-technical audience.

## 1. Transcript

`plan/script-v2.json`: 4 radio lines (unchanged) and 35 narration lines (about 520 words, about 3:40 with the radio
opening). New material, all of it explaining rather than padding:

| Unit | Added | Why |
|---|---|---|
| 1 | what a token is; "more than a billion tokens every second"; the three kinds of public text | the hook needs one plain definition and one human-scale number |
| 1→2 | "This isn't just a big number. It's the sign of a new era." | names the turn between units 1 and 2 |
| 2 | whole tasks, with a callback to the radio voices; electricity "powered whatever we plugged in" | makes "general form of intelligence" concrete |
| 3 | the phone keyboard; "I tied my boat at the…" (boat → dock, horse → post); the translation records | next-word prediction and attention in everyday terms |
| 3→4 | "The T in ChatGPT stands for Transformer." | ties 2017 to what viewers already know |
| 4 | "Let's start at the beginning." | the invitation ends on an action |

## 2. Voice and pace

New takes for every narration line (requested from Codex, HQ `s-claude-3d-002`) at an even 160–170 wpm, with word
timings. On arrival every line is measured, and any line more than 5% off 165 wpm is time-stretched (rubberband,
pitch kept) to 165. Pauses are fixed, not left to the takes: 0.35 s between lines, 0.6 s after a question or a
"think about it" beat, and 0.9 s at a unit boundary. No gap over 1.0 s.

## 3. Style: "the model-maker's table"

One clear, repeatable look, held for the whole film:

- **One world.** The whole film plays on a long model-maker's workbench at golden hour. Each unit is a handmade
  miniature on that bench, with a real place in each: a data-centre hall, a city at night, a desk globe, and a
  scholar's desk. The camera never cuts between units. It glides along the bench from one miniature to the next.
- **The lens.** A macro, tilt-shift look: narrow field of view (24–32°), a sharp band where the subject is,
  graduated blur above and below it, and slow dolly moves.
- **Materials.** Matte painted wood, card and clay for every set piece. The only glossy material in the film is
  the **token**: an amber resin tile with the word engraved on it.
- **Palette.** Sand and cream (the bench and card), slate teal (the buildings and racks), amber (the tokens), and
  charcoal for ink. Nothing else is saturated.
- **Light.** One warm key light from the bench window (5600→3200 K over the film), a cool bounce fill, soft
  contact shadows, and brightness at mid-key, not night-dark.
- **Words in the world.** Every label is a printed card on a little stand or a paper flag, set in Inter Display,
  charcoal on cream, with a line height of at least 7% of frame height.
- **Motion.** One signature ease (inOutSine for the camera, outBack for tokens landing). Durations are 0.4 s,
  0.8 s and 1.6 s. Tokens always travel on arcs.

## 4. Units on the bench (left → right)

1. **Hook: the data-centre miniature.** Rack rows and yellow fibre trays, with a token stream on every tray. The
   radio rows ride the stream, and each tuning sweep is a whip along the trays.
   - The streams lift and build "3.2 QUADRILLION" over the hall.
   - A card defines a token.
   - A counter card reads "> 1,000,000,000 / second".
   - A 1-cube vs 300-cube tower shows ×300.
   - A bookcase block shows the 300 trillion (books, articles, websites).
   - Then 1/10 and ×10, and the loop.
2. **New era: the city miniature at dusk, then the desk globe.**
   - Three lit windows do the jobs.
   - A notice tile flips into Spanish.
   - Task cards reprise the radio voices.
   - A model power line runs beside a fibre (energy / intelligence).
   - Electricity powers a lamp, a motor and a radio on the bench. Then the token stream powers a screen of words.
   - The camera rises to the desk globe at the end of the bench, with grid arcs and token arcs.
3. **Origin: the scholar's desk miniature under a lamp.**
   - The 2017 paper.
   - A phone shows keyboard suggestions.
   - Next-word candidates.
   - The boat/horse sentence with attention arcs.
   - The translation scoreboard card.
   - The Transformer stack fed by the bookshelf.
4. **Invitation: pull back along the bench.**
   - The ChatGPT card is set beside the stack.
   - The ability chain and the 2017 → today timeline are laid out on the bench edge.
   - The bench continues into empty plinths for the episodes to come.
   - "Let's start at the beginning" lands on the first plinth as its light comes on.

## 5. Timing rules

- Every visual event is keyed to a measured word onset (from the delivered word timings), never to estimates.
- A camera move lands at least 0.3 s before the word it presents.
- Text appears on its word and stays at least 2 s.
- No hold of more than 2.5 s without a primary action.
