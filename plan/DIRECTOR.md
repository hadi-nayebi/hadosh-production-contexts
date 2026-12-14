# Director's plan, round 3: one stream, one city, one journey

This plan is written before any production. Every shot, motion and word in the film is decided here first, then written into the JSON (`video.json` → `grammar`, and the unit files). Anything the build does that this plan doesn't decide is a gap to fix in the plan, not a choice to make while building. The round 2 plan is kept as `DIRECTOR-r2.md` for the record.

## 1. What went wrong in round 2 (what I saw frame by frame)

I made a 1 frame per second contact sheet of the 2:57 cut and looked at every frame. Hadi's notes are right, and the sheet shows why:

- **No place.** The film is a dark void with a dotted floor. A laptop, a clipboard, a station board, a city grid, a desk, a building facade and a timeline each float in it, one after another. Nothing connects them, so every line of narration feels like a new slide.
- **No character.** A token is an amber box at 0 s, a cube of tiles at 15 s, word chips at 6 s, an orb ring at 40 s, a stream of dots at 44 s, white flecks entering a shelf at 140 s. The viewer can't follow one thing.
- **No motion grammar.** The same amber dots move as a ring, a ribbon, a spray and a slab with no rule. The "swarms" are positions interpolated between shapes: every dot moves on its own straight easing path, so the mass moves like a machine, never like a flock. Streams have no source and no destination.
- **Too many labels.** Footnotes such as "line thickness: how much attention (illustrative)" sit under a picture that should explain itself.
- **Camera.** The camera wanders, then cuts or whips to an unrelated layout. There's no journey.
- **Sound.** Narration jumps between the published master (some lines at 2.6 words per second) and cloned lines (one at 4.5). That is the "sped up and slowed down" Hadi hears.

## 2. The film in one sentence

An invisible current of words already runs through our cities, bigger every month than everything people have ever written; we measure it, follow it into the windows where it does work, trace it upstream to one desk in 2017, and ride it back downstream to today, where the series begins.

## 3. The controlling idea: the token stream as a current

The script's own thesis is line L14: *"If the electron stream was a general form of energy, the token stream is a general form of intelligence."* The whole film is built on that comparison, from the first frame, not only when the line is spoken:

- Electricity is a flow you can't see. It runs through a grid into homes and factories, and there it becomes light, heat and motion.
- Tokens are a flow you can't see. They run through a network into windows, and there they become answers, text, summaries and translations.

So the film happens in **one city at night**, where we can see both currents. The cold blue electric grid is already there in the streetlights. The warm amber token stream is the new current above and through it.

## 4. One world, with geography that means something

One city, built once, seen from one continuous camera. Its map carries the story:

- **West is the past, east is the present.** The city's old low district lies west (left of frame), and its new towers lie east (right). The main avenue runs west to east.
- **The token stream flows west to east** along the avenue, from where it started to where it is now. It is a thin thread in the west and a broad river of light in the east.
- **Screen direction follows that map, always.** Left is earlier, right is later; a stream on screen moves left to right, or from the sky into a window (from source to work). Going back in time is the only leftward camera move in the film (act 3).
- **The sky over the east district** is where the month's tokens are measured (act 1).
- **One street in the east district** holds the windows where the work happens (act 2).
- **The old industrial district** sits north-west, lit cold blue: the physical-power era (L17).
- **One lit window at the far west end of the avenue** is the 2017 desk, where the thread begins (act 3).

## 5. One character: the token

A token is one small warm mote of amber light: a soft, hot core with a short streak along its direction of travel. It is the same size at the same depth in every shot, and it never changes into a box, a chip or a slab. Words appear only where tokens arrive (on a screen, a page or a sign), so the viewer always sees tokens turn into words.

Human writing is the only other kind of mote: **cream**. Electricity is **cold blue**, and lives only in the city's grid. Nothing else in the film carries colour; the city is neutral navy with warm window light.

## 6. Visual grammar (the rules every shot obeys)

### 6.1 Three states of tokens, each with one meaning

| State | Meaning | Motion | Used when the narration… |
|---|---|---|---|
| **Swarm** | an amount: tokens counted as a whole | Flocking (murmuration): each mote steers by its 7 nearest neighbours (alignment, cohesion, separation), with a minimum and maximum speed and a turn limit. No net direction: the flock holds over one place, and turning waves cross it. Denser at the edge than the centre. | counts or compares (L01, N03, L03, L04, L05) |
| **Stream** | work: tokens being processed and going somewhere | Laminar flow along one planned 3D path at constant speed. Each mote keeps its own lane in the tube's cross-section (lanes evenly filled by a sunflower spiral, not scattered), so the stream reads as one smooth ribbon. Direction always source → work, west → east. | says tokens pass through, go to work, or trace a trail (N10, L08–L17, L18, L22, L24, L25) |
| **Form** | a stated fact | Motes are assigned targets on a shape (a number's glyphs, a cube) and arrive on damped springs, staggered by distance, then keep a small living sway. They return to the swarm or stream with an impulse along the shape's edge, never by flying straight out. | states one exact number (3.2 quadrillion, the month cube) |

- A swarm never moves like a stream, and a stream never moves like a swarm. A mote changes state only on a narrated cause, and the change is shown: the month's swarm *drains from its edge* into the streams on L08 "every token of it goes to work", because that is the sentence that turns an amount into work.
- **Randomness.** No choice in the film is random. Three places use a fixed, documented spread so that a crowd doesn't look like a grid: the flock's starting positions, the order lanes fill in a stream, and building heights around the era rule. Each is a fixed seed with a stated reason in the JSON, the same on every render, and none of them decides a direction, a timing or a word.

### 6.2 Colour

- Amber `#f2a64a` (hot core `#ffcf7a`): tokens processed by machines.
- Cream `#f3e7d3`: text written by people.
- Cold blue `#8fb3ff`: electricity and the industrial era.
- City: navy `#0b1224` blocks, warm window light `#ffd9a0` at low intensity. Sky `#02040a` to `#1a2440`.

### 6.3 Camera

- **One continuous camera for the whole film.** No cuts. Every change of place is a camera move through the one world (crane, truck, push through a window).
- Single-axis, eased moves (travel: in-out quint; settling: out cubic), each with one subject.
- The camera holds while words on screen are read.
- Leftward travel happens once: act 3, going back in time.

### 6.4 Words on screen

- Only numbers and names the narration says, shown while they're spoken, one idea at a time, in the upper third.
- Numbers are made of tokens (a form) when the number is the subject (3.2 quadrillion). Supporting labels are plain type (IBM Plex Sans SemiBold, at least 63 px for must-read text).
- No footnotes on screen. Where a figure is an estimate, the label itself says "estimate".

### 6.5 Sound

- One continuous narration take at one natural pace (requested: HQ s-claude-q4-004).
- The existing score stems under the voice at the mix rules (voice 22 dB over music).
- Two deliberate silences: music drops out for "Let me say that again" and for "Think about it", and returns after each line lands.
- No effects that the picture doesn't motivate.

## 7. The story arc

Four acts, one per chapter. The film opens and closes on the same frame: one token in the sky over the city. At the start the city is dark. At the end the stream runs through it.

| Act | Chapter | Question the viewer holds | Feeling | Place |
|---|---|---|---|---|
| 1 | Scale | How much is that? | wonder, then disbelief | the sky over the east district |
| 2 | Work | What is it actually doing? | recognition: it's in my day | down into one street, then the whole city |
| 3 | Origin | Where did it come from? | curiosity, a mystery solved | back west along the stream to one window in 2017 |
| 4 | The series | Where is it going, and why should I care? | purpose | along the stream from 2017 to today, up to the sky |

Turning points:
- End of act 1: "the same words, passing through again and again" is the shock; "every token of it goes to work" turns the amount into action.
- End of act 2: the two currents side by side make the thesis visible (energy, intelligence).
- End of act 3: the T in ChatGPT connects the 2017 desk to the present.
- End of act 4: the opening frame returns, now understood.

## 8. The script (v3)

401 words against 336 published (+19.3%, under Hadi's 20% limit). Changes from the published transcript, each with its reason:

- L01 adds "Did you know?" and "are": the film can't open mid-number (Hadi's r2 note P8).
- N02 is new: the film never said what a token is.
- N03 adds "number": "that" was vague after the definition.
- N10 shortens L07: it repeated L04's nine-word phrase; "that whole estimate" points back to it.
- L13 moves before L11: the four jobs (search, voice, document, translation) are shown window by window in act 2, then L11 and L12 pull back to the whole city's scale.
- N29 is new: attention needed one concrete example.
- N30 is new and short ("Tested on translation, it set new records."): it pays off L19's "translate… holy grail".
- L23 removes "a" (a grammar slip in the published take).
- N32 is new: it brings the 2017 story back to today.

## 9. Scene list

Times are approximate (about 2.7 words per second plus pauses). Exact times come from the new narration take; every key in the JSON is tied to a word in `cues.json`, not to seconds.

| # | Scene | Lines | ~Time | Where we stay | How we move on |
|---|---|---|---|---|---|
| S1 | One token | L01 "Did you know?" | 0–3 | High over the dark east district, horizon low; one amber mote, centre. | It divides (the next scene starts from it). |
| S2 | The month's swarm | L01 | 3–7 | Same frame. On "three point two quadrillion" the one mote becomes a swarm that fills the sky; the number forms out of the swarm's own motes in the upper third. | The number releases back into the swarm; the camera pushes in. |
| S3 | What a token is | N02 | 7–13 | Close inside the swarm: a few motes in the foreground settle into a line and light up as tiles of text, "a short word, or part of a longer one", and "longer" splits into "long" and "er". | The tiles go dark back into motes and rejoin the flock; the camera pulls back out. |
| S4 | Google alone | N03 | 13–17 | Wide again: the whole swarm is one bounded murmuration holding over the east district. "Google · one month" names it. | The camera trucks right and back to make room on the left. |
| S5 | 300 times in two years | L03 | 17–22 | Same wide. A small swarm sits at left: May 2024. It grows to the size of the May 2026 swarm by "two years" (the counter shows "more than 300×"). Volumes are true to the ratio. | The 2024 swarm merges into the big one. |
| S6 | Everything people wrote | L04 | 22–30 | The camera tilts down to the city: from the windows of houses, libraries and offices, cream motes rise and gather into a cream swarm at right. "Usable public text written by people ≈ 300 trillion tokens (estimate)". | Both swarms hold side by side. |
| S7 | A tenth | L05 | 30–33 | Same frame. Both swarms gather into cubes (the form state) so their volumes can be compared: the cream cube is a tenth of the amber one. "≈ 1/10". | Hold. |
| S8 | Let me say that again | L06 | 33–35 | Music drops out. Nothing moves but the flocks breathing. | The cream cube releases into a stream. |
| S9 | Ten times, every month | N10 | 35–43 | The cream stream loops through the amber volume, left to right, again and again. Each pass lights a count: 1, 2 … 10, then a little more. "More than 10× that estimate, every month". | The amber cube releases into its swarm again. |
| S10 | Every token goes to work | L08 | 43–48 | The swarm drains from its lower edge into many streams that descend into the city, and the camera cranes down with them to street height. | The camera ends at the start of one street, facing a row of windows. |
| S11 | A search, answered | L09 | 48–52 | One stream enters the first window: a laptop on a desk. Tokens arrive at the screen and the answer writes itself, word by word, as they land. | The camera trucks right along the street (with the flow). |
| S12 | A voice, a document | L10 | 52–57 | Second window: a phone's voice wave becomes a line of text. Third window: a long lease shrinks to a three-line summary. Each stream arrives just as its job begins. | Continue right. |
| S13 | Another language | L13 | 57–61 | Fourth window: a station sign; its English line is rewritten in Spanish as the tokens arrive. | The camera cranes up and back. |
| S14 | Millions, billions | L11, L12 | 61–68 | The camera rises over the city: window after window lights with the same arriving streams, street by street. "Millions of hours of speech", then "Billions of searches". | Keep rising to a wide over the whole city. |
| S15 | Two currents | L14 | 68–75 | The whole city from above, west at left, east at right. The cold blue grid glows along the streets (the electron stream); above it the amber streams branch to the windows (the token stream). Two labels: "electricity: a general form of energy", "tokens: a general form of intelligence". | Hold. |
| S16 | At this scale | L15, L16 | 75–82 | Same wide; the stream brightens on "humanity, with its machines". Music drops out for "Think about it". | Hold. |
| S17 | Physical, cognitive | L17 | 82–90 | Same wide. The north-west industrial district (left) lights in cold blue: "physical power". Then the east district (right) in amber: "cognitive power". | The camera turns west. |
| S18 | The trail leads back | L18 | 90–97 | The camera travels left along the main stream, against its flow (back in time). The stream thins with each year marker it passes: 2026, 2024, 2022, 2020, 2018. At the far west it is one thread entering one lit window: 2017. | Push through the window. |
| S19 | The holy grail | L19 | 97–104 | Inside: a desk at night under a lamp. An English sentence on a page; beside it a blank page where its translation should be. | Hold. |
| S20 | Predict the next word | L20 | 104–109 | The thread from the window reaches the page: "Once upon a …" and the next word, "time", is written where the thread lands. | The page slides into the lamp light. |
| S21 | A new architecture | L21 | 109–113 | The paper on the desk: "Attention Is All You Need · Google · 2017". | The camera settles over the page. |
| S22 | Attention | L22, N29 | 113–126 | "I tied my boat at the ___". Lines of light reach back from the blank to every earlier word; the line from "boat" is the brightest, and "dock" is written. "boat" changes to "horse"; the brightest line moves with it, and "post" is written. | Hold. |
| S23 | Translation records | N30 | 126–129 | The sentence is written in German, then French, beside the English. Two small records: "German 28.4 BLEU, a new record", "French 41.8 BLEU". | The attention lines gather into one glowing shape. |
| S24 | The Transformer | L23 | 129–135 | The lines and the page gather into the Transformer: a stacked block of light on the desk. Cream motes (text written by people) stream into it from the shelves. "Transformer". | Hold. |
| S25 | The T in ChatGPT | N32 | 135–141 | "ChatGPT", with the T glowing in the same amber as the block. | The camera pulls back out of the window. |
| S26 | One ability grew into another | L24 | 141–150 | Outside, the single thread leaves the 2017 window and flows east; the camera travels right with it. As it passes each year it widens, and a stage lights on its bank: predicting the next word, writing, conversation, using tools, agentic systems doing jobs. | Keep travelling right and rise. |
| S27 | From 2017 to today | L25 | 150–163 | The stream reaches today's east district and the river of light we started with. Three words appear in order: understand, use, live through. | The camera rises to the sky. |
| S28 | Close | (silent) | 163–170 | The opening frame returns: one token over the city, but now the city below is threaded with light. Title: "3.2 quadrillion tokens a month". | Fade on the music's last chord. |

## 10. Choreography rules per element

- **Swarm (S2–S9):** one flock simulation, about 6,000 motes, holding over a fixed point in the east sky. Its parameters (7 neighbours, speed range, turn limit) are constant across the act, so the flock behaves the same each time we see it.
- **Number forms (S2, S7):** motes leave the flock nearest-first, arrive on springs in 0.6 s, sway gently, and leave along the glyph's edge when the next line starts.
- **Cream swarm (S6):** rises from the windows (writing comes from people), never from the sky.
- **Loop stream (S9):** one closed path through the amber volume, clockwise on screen (left to right along the top), one pass every 0.6 s, eleven passes counted.
- **Work streams (S10–S14):** every stream starts at the swarm and ends at a window. Speed and width are the same for every stream. The stream entering a window arrives 0.3 s before its job's first word appears.
- **Grid (S15–S17):** the cold blue electric grid has been in the city since S1 as dim streetlight; it brightens on "electron stream", never moves, and never mixes with amber.
- **Back in time (S18):** the stream's width scales with the year's volume (from today's river down to one thread); year markers sit on the avenue and read left to right as earlier to later, even though we travel right to left.
- **Desk (S19–S25):** the camera holds still while text is read; the thread from the window is the only amber in the room until the Transformer forms.
- **Downstream (S26–S27):** the same path as S18, travelled the other way.

## 11. How every effect is checked

For every scene, before the full render:
1. Render stills at the scene's start, its busiest moment, its end, and 0.2 s either side of every transition.
2. Look at each still at full size and at phone width (390 px). Write what each one shows into `reviews/r5-stills.md`, with the fix for anything that is ugly, unclear, crowded or dated.
3. Render a short clip of every motion effect (swarm, form, stream, push-through) and watch it at normal speed.
4. Only then run the measured gate. Passing it is necessary, not sufficient.

## 12. Build plan

- Engine: a `world` layer drawn with WebGL (three.js, vendored, MIT) inside the same video-agnostic compiler: the city, the grid, flocks, streams, forms and the one camera path all come from JSON. Text stays in the 2D layer and is placed with the same camera.
- Assets: window interiors (laptop, phone, lease, station sign) and the 2017 desk are image plates placed in the 3D world behind their windows; the city itself is generated from the JSON's rules.
- Narration: one continuous take from Codex. Until it arrives, the build is timed to the current master and clone takes through the cue keys, so the new take drops in by replacing `cues.json`.
