# Style brief (round 14, Dec 18)

Hadi gives no creative direction beyond what he has already given; every look and style choice in this film is
decided from the context below. Each rule names where it comes from. We do not copy Section Zero's look; we take
its taste and apply it to our own place (one city, west the past, east the present, a river of tokens).

## The evidence

| Source | What it shows |
|---|---|
| Section Zero assets (`muse/section-zero-polish`, `section-zero/assets/`: room.jpg, wood.jpg, book-spread.webp, ceramic-*.webp; `film/assets/claude-in/u3`: library.jpg, desk.jpg; u4 board.jpg) | An illustrated, sunlit pottery workshop: golden light through tall windows, wood, plaster, shelves of glazed pots, plants, aged paper, a green chalkboard. Words are physical objects (glazed teal ceramic letters, stamped stones). Shadows are warm and open; nothing is black. Real-looking images, not vector drawings. |
| Hadi, Dec 14 (memory, `plan/CONTEXT.md`) | "The styles I like are soft; ours read as sharp." A general audience; this film is Chapter 0's door, so it should feel like the same series. |
| Hadi's scores (r3 at most 20, the 2:57 cut under 20) and notes | Weak, sparse animation; crude token motion with hard regions; no real scene structure; feels dated; slideshow-like. Every unit must play out inside a real place; real image assets, not vectors; depth. |
| Hadi's standing rules (memory) | At most 1% randomness; swarm vs stream decided per shot; directions follow meaning; text never says the model "learns". |
| Our reviews r10 to r13 (`reviews/`) | The code-drawn box city is the main reason the film reads as dated (four reviews running); Act 3 reads as a slideshow (one page, one sentence at a time); fast camera moves read as sharp. |

## The rules that follow

| Area | Rule | From |
|---|---|---|
| Light | Late golden hour going to dusk: a low warm sun in the west (where the past is), peach at the horizon, lavender overhead; lit rooms glow in the shaded faces. Brighter than our old blue-hour night. | Section Zero's sunlit room; "soft"; "dated" (our night city) |
| Shadows and blacks | Warm and open: the darkest value is a warm grey around 8 to 10%; haze in the air's own peach softens distance. | Section Zero; SOFT.md |
| Places | The city is built, not drawn: brick in the old town (tall sash windows), rendered plaster blocks in cream, ochre and sage in the middle city, pale stone and glass towers with set-backs in the new city; cornices, roof houses, shopfronts; trees along the avenue. Rooms are rooms: walls, a window, a desk, paper, light. | "real scenes, not floating assets"; "real image assets"; Section Zero's tactile materials and plants |
| Palette | Honey, cream, warm wood, terracotta brick, sage green; teal only as an accent on objects; cold blue only for the electric past and muted. | Section Zero's palette; SOFT.md |
| Tokens | Round, warm, soft discs; a stream where work flows, a swarm where amount is shown, never mixed in one shot; west to east is past to present. | Hadi's rules; SOFT.md |
| Camera | Slow glides with long eases; no move faster than the eye can follow (measured: under about 200 m/s over a city, under 0.3 of the scene's depth per second); the camera holds while words are read. | "sharp" notes; r13 review B1 |
| Edges | No hard frames or tint boxes; depth of field and haze instead of borders; a painterly softness on rendered places (edges hold, detail softens). | Section Zero has no hard edge that is not a real object's edge |
| Type | Words people say or write in a warm serif in cream (Lora), arriving with a small rise; numbers and labels in a lighter sans. Never more than two captions at once. | SOFT.md; series' printed/engraved words |
| Motion density | Three layers in every shot (subject, reacting elements, slow ambient life: drifting motes, lamp flicker, leaves); one idea per beat. | motion-graphics-explainer skill; "sparse animation" |
| Sound | Voice first; music 22 dB under; no effects that hit. | SOFT.md Sound |

## What this decided in round 14

1. The city is rebuilt in Blender to these rules (`tools/blender/soft_city.py`) and rendered from the film's own camera,
   so the stream, the captions and the rooms stay where the JSON puts them.
2. The crane over the city is re-blocked lower and slower (wide frame 300 m up, peak about 190 m/s, was 460).
3. Act 3 moves from one page into a room (next).

## Figure and ground (round 15, Hadi's note of Dec 19)

The place (city, study, street) is the stage. Whatever acts in a shot (the swarm, a token, a number, a caption, a page) is the character. The stage never competes with the character:

- Stage: saturation about 0.4 of the source, contrast about 0.45 around one mid value (#4a4258), highlights compressed above 0.30, windows lit in clusters at 45%. It softens further while a page or a caption is being read.
- Character: never graded; full colour, full contrast, the only bright warm or white values in frame.
- Check per shot: on a still, the brightest and most saturated pixels belong to the character. If a stage element (a window, a lamp, a facade edge) is as bright or as saturated as the character, the stage is turned down, not the character up.
