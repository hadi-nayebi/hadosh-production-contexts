# Choreography, round 19: one continuous shot, two sources, one city

Written before any round 19 production (Dec 21). Rounds 13 to 18 scored 36, 37, 30, 35, 39 and about 40. Each round patched the same base, so the scores stopped rising. This plan replaces that base. It goes back to the round 3 director's plan (`DIRECTOR.md`: one city, one continuous camera, one character) and merges it with what has worked since, and with Hadi's Dec 21 notes:

- the painted city;
- the window push-in and return;
- the shop windows;
- the 2017 study.

Every shot, move and timing below is decided here. Anything the build needs that this plan does not decide is a gap in the plan, not a choice to make while building.

## 1. What I see in round 18 when I watch it as motion (my own faults, before Hadi's)

I watched round 18 at 1 frame per second and in motion. These are faults of the kinds Hadi has named. I should have caught them myself.

1. **Cuts.** There are four hard cuts: 0:45, 1:24, 2:11 and 2:24.6. There is also a sudden camera swing at 1:06. Each cut throws away the place the viewer just learned.
2. **Stillness.**
   - 0:00 to 0:03 is one dot on a still frame.
   - 0:28 to 0:35 is two cubes and a caption, nearly still.
   - In 1:38 to 1:42 and 1:59 to 2:04 a page sits still.
   - At the end, a held card runs about 11 s.
3. **Streams with no logic.**
   - 0:52 to 0:58: four amber streams drop into four shop windows, bend, and all run along one sill toward the same point.
   - 1:03 to 1:15: a cold white line cuts diagonally across the amber stream and the city, from nowhere to nowhere. A faint dashed line crosses them both.

   This is what Hadi meant by "4 streams all to one place and one random stream across".
4. **Electricity is not one flow.** It appears as a sill line, then a diagonal bar, then a lit district, each time from a different place. There is no plant, no lines and no posts.
5. **The city reads as a sea of windows.** From above, the lit windows are the only marks. Building edges, roofs and streets don't separate, so the skyline doesn't read as buildings.
6. **The swarm early on.**
   - It sprays out of one dot (0:03 to 0:05).
   - It smears while the camera pushes (0:07 to 0:09).
   - It turns to haze (0:09 to 0:12), then sits as a fuzzy blob.

   It never looks like a thing in the sky.
7. **The study repeats itself.** The title page comes up three times and the cat page twice (1:30 to 2:05). The camera rocks between page close-ups, which reads as choppy.
8. **Rushed moves.**
   - The token tiles open and close in under a second.
   - The year counter runs 2026 to 2017 in about 4 s, while the camera jumps down a street.
   - The "physical power" district pops on.
9. **Side notes.** "an illustration · a thicker line means that word counts more" stayed on the page through round 18.
10. **The boat example.** Its read is flat, the pause for the viewer's guess is dead air, and nothing leads into it. It is cut (see `TRANSCRIPT-r19.md`).

## 2. The film in one picture

One city at dusk, seen in one continuous camera move. Two sources feed it:

- **The power plant** stands on the western edge (the past). Its **electron stream** runs out along high-voltage lines on pylons, then along the street poles, into the buildings, and lights the lamps and machines inside. It is cold blue-white, and it travels only along wires.
- **The cloud** hangs over the eastern district (the present). It is made of tokens. People's words rise from the windows up into it, and tokens fall back down out of it into the windows as work. This is the **token stream**. It is warm amber, and it travels only as rain from the cloud base down to a window, or as words rising from a window up into the cloud.

The comparison Hadi's line makes ("If the electron stream was a general form of energy, the token stream is a general form of intelligence") is the shape of the whole city, visible from the first wide shot. It is not a caption that appears once.

The cloud is also true to the subject: tokens are processed in data centres, which people call "the cloud".

## 3. Geography (fixed for the whole film)

| Place | Where (world units, x east, z south) | Why there |
|---|---|---|
| Power plant | west edge, x ≈ -1500, z ≈ -500, with two stacks and a soft glow | electricity is the earlier revolution, so it sits in the west (earlier is west in this film) |
| High-voltage line | 6 pylons from the plant, east along z ≈ -480 to the city edge (x ≈ -700) | one visible path from the source into the city |
| Street poles | along the avenue (z = 0) and the shop street, every 40 units | the current reaches every street |
| Old industrial district | north-west, x -1600 to -700 (as now) | physical power |
| The cloud | over the east district, centre x ≈ 650, height 380, about 520 wide, 180 tall, flat base at 300 | the present; big enough to read as weather, low enough that rain reaches the street in about 1.2 s |
| Shop street | under the cloud's west edge, x 700 to 860 (the current shop facades) | the rain reaches these windows straight down |
| 2017 window | west end of the avenue (the current study) | the trail runs west, back in time |

## 4. Grammar (one meaning per element)

| Element | Means | Motion | Never |
|---|---|---|---|
| The cloud (amber motes packed into a cumulus) | the month's tokens, counted as a whole | It billows: its motes circulate slowly inside a fixed cumulus shape (one turn every 12 s), and its edge breathes ±3%. It drifts east at 2 units/s. | It never sprays, smears or turns into haze. It never moves like a flock. |
| Rain (amber streams) | tokens going to work | Straight down from the cloud base to one window, one stream per window. Streams are parallel and evenly spaced. They speed up as they fall (ease-in), and each lands 0.3 s before its job's first word. | They never converge, cross or run along a sill. |
| Rising words (cream lines of real writing) | text written by people | From a lit window straight up into the cloud. They fade into cream motes as they enter it. | They never fall. |
| Electron stream (cold blue-white pulses) | electricity | Plant, then pylon wire, then pole wire, then building, then device. It moves only along a wire, at a constant 160 units/s. | It is never a free-floating line. It never crosses amber. |
| Form (motes holding a shape: a number, a cube) | one stated fact | One spring move in, a slow living sway, then one continuous move out (along the shape's edge) | no steps |

Streams of one kind never cross each other. Amber and blue meet only at a building, where both feed the same window (the "one stream does all of this" and thesis shots).

## 5. Camera

- **One continuous move from 0:00 to the end card. No cuts.** Every change of place is a crane, truck or push.
- Each move is one eased spline (in-out cubic) with one subject.
- Speed limits:
  - no point at the subject's depth crosses more than a third of the frame in under 1 s;
  - angular speed stays at or under 25°/s.
- While words on screen are read, the camera keeps a slow drift (a 2–4% push or a 1°/s truck), never a dead hold. That keeps the frame alive without moving the text out of reach.

| At (approx, v6 take minus the boat lines) | Old | New continuous move |
|---|---|---|
| 0:45 cut (the cloud to the shop windows) | cut to the street | **descend with the rain.** The camera tilts down and cranes from the cloud's underside to the shop street in 3.0 s, following the first streams to the first window. |
| 1:06 swing | fast whip | **truck and rise.** Out of the shop street up to the thesis wide in 4.5 s, on one spline. |
| 1:24 cut (the city to the 2026 street and the 2017 room) | cut | **travel west along the avenue.** A 12 s glide from the east district back over the old town, against the flow, with the years on the avenue. Then a push through the 2017 window into the study (2.5 s). |
| 2:11 cut (the study to the river) | cut | **pull back out of the window.** The camera backs out of the study through the same window (2.5 s), rises, and turns east to follow the thread downstream. |
| 2:24.6 cut (the river to the closing question) | cut | **rise into the cloud.** The river reaches today's district, the camera rises with it into the cloud's base, and one token falls out toward the camera and opens into the question. |

## 6. Line by line

Times are estimates from the v6 take with the boat lines removed and v7's tighter pauses. The JSON keys every move to words, so the v7 take sets the real times.

| # | ≈ Time | Line (v7) | Camera | On screen, and how it moves | Flows into the next line by |
|---|---|---|---|---|---|
| 1 | 0.0–2.0 | (music in) Did you know? | High over the east district at dusk, looking slightly up; slow push in (3%/s) | A small soft cloud over the skyline. One amber mote falls from its base, catches the light, and settles at frame centre. The motion starts from frame 0. | the mote is the subject when the number comes |
| 2 | 2.0–6.2 | Three point two quadrillion tokens are processed every month. | Continue the push, then a slow crane up (1.5 s ease) | On "quadrillion" the cloud lights from inside: it is made of motes like the one we followed, and it swells to full size (one continuous growth). "3.2 quadrillion" forms from motes leaving its front face. "every month": a slow circulation runs through the cloud, so it reads as processing. | the number keeps its sway while the next line starts |
| 3 | 6.8–9.5 | A token is a word, or a piece of one. | Small push toward the number's lower edge | Motes from the cloud's near edge drift forward and open into word tiles, timed to the words: "word" on "a word"; then "hamburger" on "a piece of one", which splits into "ham", "bur" and "ger" (the split OpenAI's own tokenizer article shows). Each tile opens over 0.5 s; they hold about 2 s with a slow drift, then fold back into motes. | the tiles return to the cloud as the label arrives |
| 4 | 10.2–13.0 | And that is Google alone, by Google's own count. | Slow truck right (keeps the cloud left of centre) | "Google · one month" settles under the cloud. The number dissolves back into the cloud along its edges (one move). | the truck makes room on the left for 2024 |
| 5 | 13.5–17.3 | Its monthly processing grew by more than three hundred times in two years. | Hold the truck's drift | A small cloud on the left (May 2024) drifts right and grows continuously into today's cloud over the whole line (one spline: position, size, brightness together). The date ticks smoothly from May 2024 to May 2026. "more than 300×" fades in at the end. | the merged cloud is where people's words will go |
| 6 | 17.8–24.7 | To understand the scale, consider this: the usable public text written by people is estimated at three hundred trillion tokens. | Tilt down (2.5 s ease) to the rooftops below the cloud, then up again | From lit windows across the district, cream lines of real writing rise (a letter, a recipe, a news headline, a line of a novel, a forum post, a line of code). They are legible near the camera. They rise steadily, become cream motes as they reach the sky, and gather into a small cream cloud beside the amber one. Label: "≈ 300 trillion tokens", spoken as "estimated". | the cream cloud forms on the line's last word |
| 7 | 25.2–27.3 | That's about a tenth of Google's monthly volume. | Slow push (2%/s) | Both clouds compress into cubes side by side (one spring move each). The amber cube shows ten faint slabs; the cream cube is the size of one slab. | the cubes keep a slow sway |
| 8 | 27.9–28.9 | Let me say that again. | Slow push continues | The music drops out. The cubes sway, the slabs glow one after another (slow, 1 s). Nothing stops. | the glow reaches the top slab as the line ends |
| 9 | 29.6–39.0 | Every month, Google alone processes more than ten times the estimated usable public text written by people. The same words, passing through again and again. | Slow orbit right, 10° over the line | The cream cube copies itself up through the amber cube slab by slab, one continuous climb (count 1 to 10, the 10 landing on "ten times"). On "the same words" one band of legible cream words loops through the amber cube three times on one closed path. | the cube loosens back into the cloud on the [break] |
| 10 | 40.0–43.0 | And here is what it does: every token of it goes to work. | **Descend with the rain** (replaces the 0:45 cut): a 3.0 s crane and tilt from the cloud's base down to the shop street | The cubes release back into the cloud (one move). From its flat base, rain begins: straight, parallel amber streams falling to rooftops and windows across the district, evenly spaced, about 40 streams. | the camera lands facing the first shop window as its stream arrives |
| 11 | 43.6–45.5 | A search comes back as a written answer. | Slow truck right along the street (with the flow) | Shop 1: a typed question; its stream arrives from above (vertical, into the window top) and the answer writes itself word by word. | the truck carries on to shop 2 |
| 12 | 46.0–49.2 | A voice becomes text; a long document, a summary. | Truck right | Shop 2: a voice wave becomes a line of text. Shop 3: a lease shrinks to three lines. Each has its own vertical stream; the streams stay parallel. | truck continues and starts to rise |
| 13 | 49.7–51.9 | Millions of hours of speech become text. | Rise and pull back (one spline, 2.2 s) | Along the whole street and the next, window after window shows a wave turning into text, each under its own falling stream. | rise continues |
| 14 | 52.4–55.0 | Billions of searches are answered in written words. | Rise continues to rooftop height | Across the district, windows get short amber lines as the rain reaches them, spreading from the cloud's centre outward. | the camera drifts back toward shop 4 |
| 15 | 55.5–58.2 | Words written in one language are read in another. | Glide down to shop 4 (2.0 s ease) | Shop 4: an English question; its stream arrives; Spanish writes in beneath it. | the camera pulls back up the stream |
| 16 | 58.7–60.2 | One stream does all of this. | Pull back up along shop 4's stream (2.0 s) | All four shop streams are seen rising to one cloud above, in one frame. | the pull-back continues west |
| 17 | 60.8–66.3 | If the electron stream was a general form of energy, the token stream is a general form of intelligence. | **Truck and rise** (replaces the 1:06 swing): one 4.5 s spline up and west to a three-quarter wide with the plant at left and the cloud at right | "the electron stream" (on those words): cold blue pulses leave the plant, run along the pylon line into the city, down the street poles, and into the buildings. Windows light and machines inside start (a lamp, a lathe glow). Caption "electron stream · energy" sits by the plant. "the token stream": the cloud rains into the same buildings from above. Caption "token stream · intelligence" sits by the cloud. | the wide keeps a slow drift |
| 18 | 66.8–71.0 | And so humanity, with its machines, is now processing language at this scale. | Slow crane up to the whole city | Every street is lit by both: blue along the wires, amber falling from the cloud. Rising cream words go up all over the city. | the crane eases to a stop |
| 19 | 71.5–72.1 | Think about it. | The crane settles over 1 s, with a 1%/s drift | The music drops out. The city keeps moving (rain, pulses). | the drift continues |
| 20 | 72.7–80.2 | If the industrial revolution multiplied humanity's physical power, this could be the start of an era that multiplies humanity's cognitive power. | Slow pan west (2.5 s), then east (3 s), both on the same wide | "physical power": the north-west district by the plant brightens blue, street by street, from the plant outward (2 s spread, not a pop). "cognitive power": the east district under the cloud brightens amber, spreading from under the cloud outward. | the camera is already facing west along the avenue |
| 21 | 81.2–87.0 | What set this in motion? The trail leads back to a paper from twenty seventeen: Attention Is All You Need. | **Travel west along the avenue** (replaces the 1:24 cut): one 7 s glide at roof height | A single amber thread runs along the avenue from the cloud westward. The camera follows it against its flow. Year markers on the avenue pass, read left to right as earlier to later: 2026 to 2017 over the glide. The thread thins as the years pass. At the west end it enters one lit window: 2017. **Push through the window** (2.5 s): the study. The title page "Attention Is All You Need" on the desk. | the title page is under the lamp as the push ends |
| 22 | 87.5–93.0 | By then, building AI models that could understand and translate language had long been a holy grail. | Slow push to the page (2%/s) | The page turns once (one move) to "The cat sat on the mat. / in French: ____". The blank stays empty. | the same page carries the next line |
| 23 | 93.6–97.5 | And learning to predict the next word offered a way into the patterns of language. | Slow tilt down the same page | "Once upon a ___" writes in beneath; the thread from the window reaches the blank and writes "time". | the page slides back to the title page |
| 24 | 98.0–100.8 | So a team at Google built a new architecture around attention. | Slow pull back (2%/s) | The title page slides over (one move); "Attention" glows. | the title page slides off to the same working page |
| 25 | 101.3–106.2 | It could learn which earlier words mattered, and pay more attention to them when predicting the next word. | Slow push to the sentence | "Once upon a time ___": arcs reach back from the blank to each earlier word, drawn one after another (0.3 s each); the arc to "time" is the brightest. "there" writes in. **No caption.** | the arcs gather toward the lamp |
| 26 | 106.8–114.5 | The Transformer was born, the T in ChatGPT: a model of language that could learn from vast collections of text. | Slow pull back to show the desk and shelves | The arcs gather into the Transformer, two stacks of light on the desk. "Transformer" and "ChatGPT", with the T glowing amber. On "vast collections of text", cream lines stream off the shelves into the stacks, which fill row by row. | the camera keeps pulling back toward the window |
| 27 | 115.5–122.8 | In this series, we will learn how one ability grew into another: how predicting the next word became agentic systems doing jobs. | **Pull back out of the window** (replaces the 2:11 cut): 2.5 s back through the window, rise, turn east (3 s) | The thread leaves the 2017 window and flows east along the avenue: "predicting the next word" at its source. As it runs east it widens, and it rises into the cloud, which rains into windows again: "agentic systems doing jobs". | the camera travels east with the thread |
| 28 | 123.3–130.6 | We will trace how it matured from twenty seventeen to today, and build an intuitive understanding of it: how to use it, and how to live through it. | Truck east along the thread, rising | Dates beside the thread: 2017 at the window, today under the cloud. "how to use it" and "how to live through it" appear one after the other near the cloud. | the camera rises toward the cloud's base |
| 29 | 131.1–137.3 | And we'll begin with a simple question: how could a computer turn a word into numbers, and still keep its meaning? | **Rise into the cloud** (replaces the 2:24.6 cut): 2.5 s | One token falls out of the cloud toward the camera and opens into a word tile, "meaning". The question writes in above it. | the tile sways |
| 30 | 137.5–140.0 | (end card) | Slow push (2%/s) | "Next: How would you turn a word into numbers?" | ends at 2.5 s |

Row 3 shows exactly what the line says: one whole word, and one word in pieces. There is no caption naming the source; the source goes in `facts.md`.

## 7. City (Hadi: "buildings look like buildings")

In the Blender plates (`tools/blender/soft_city.py`):

1. **Edges.** A soft rim light from the low western sun on every roofline and west-facing corner, about 1.6× the wall's brightness, blurred over 2 px at 640 px. It is visible, not sharp.
2. **Faces.** A roof-to-wall tonal step: roofs lighter (they catch the sky), walls darker.
3. **Shadows.** Contact shadows where walls meet the street.
4. **Lit windows.** About 30% lit, down from about 70%, so the windows sit inside buildings instead of making the picture.
5. **Streets.** A slightly lighter street than the blocks, so the block grid reads.

I check stills at phone size: a viewer must name "a city of buildings" in under a second.

## 8. Things that keep moving (no still stretch over 2 s)

Each of these is in every shot:

- The cloud's internal circulation.
- The rain, or the electron pulses.
- The camera drift.

A hold for reading is a slow drift, not a freeze. The end card holds 2.5 s with a push.

## 9. Gates for this round (all measured, all blocking)

The standing gate, `reviews/review-gate-checks.md`, applies, plus these:

1. **Stillness:** no window over 2.0 s where the frame-to-frame change stays under the still threshold (`tools/qa/stillness_check.py`).
2. **Stop-start:** each population's centroid speed and each form target's path have no dip below 10% of the move's peak speed and back up within one move (`tools/qa/stopstart_check.py`, rebuilt to read positions from the JSON and simulation, not frame differences).
3. **Cuts:** camera continuity. There are no camera discontinuities over 1 frame in the camera simulation, and no frame-difference spike above the cut threshold.
4. **Streams:** every stream phase in the JSON has a named source and destination. No two streams of one kind cross in screen space (checked from the projected paths).
5. **Pauses:** narration gaps over 0.8 s, except the listed [break] beats.
6. **Side notes:** a scan of the JSON for any text that isn't a spoken word, number or name in the line.
7. **Player:** phone-width seek test.
8. **Hadi's notes:** a pass/fail watch-through against every note he gave from Dec 13 to Dec 21.

## 10. Build order

1. Write the cloud (a points shape generated once, with a fixed seed, in `tools/assets`), rain paths and rising-word paths into the JSON (acts 1 and 2).
2. Build the plant, pylons and poles. These are new Blender sprites with alpha, placed as plates. Then the electron wire paths (act 2).
3. Build the single camera spline for the whole film in `video.json`, replacing the cuts.
4. Rework the study pages (act 3): one page turn per line, no repeats, no caption.
5. Build the river and the rise into the cloud (act 4).
6. Rework the city edges in Blender and re-render the backdrop for the new camera (from about 40 s to the end).
7. Retime to the v7 take when it arrives. Then render, run the gates, write the review, and do the watch-through.
