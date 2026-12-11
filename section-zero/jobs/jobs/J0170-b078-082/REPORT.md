# J0170 (P077): B078–B082 rough build. Paused for verify.

Branch `muse/sz-b078-082` @ f30b5ea (base a246ed6). Not integrated.
Generator: `gen_b078.py` (writes the fragment and root slots; safe to re-run). Chips and tags: `typeset.py`. JSON audit: `audit.py`.

## What it shows (scene time; Ravi clips from P068 are not moved)
- **B078 (8:34.2–8:40.9):** the beige concept stage dissolves in. Four arrows draw from one origin, each on its word, with ink captions: size, age, location, speed (speed points up).
- **B079 (8:40.9–8:48.7):**
  - The property arrows fade out and the caption "concept space" appears (top left).
  - Three green house-view axes draw: floor area, age, material cost. The chips hut, cottage and mansion appear at their values.
  - At about 8:46, faint spokes start appearing all around (40 of them).
- **B079a (8:48.7–8:54.7):**
  - Spokes grow from 40 to 980 while the camera pulls back.
  - On "keep only where each arrow points", the spokes shrink to their tips, so the tips form a ball.
- **B080 (8:54.7–9:02.5):** chips boat, house, sail and king appear at their tips. Thin arrows from the origin draw on "directions".
- **B081 (9:02.5–9:09.8):** the camera moves from cluster to cluster:
  - wood and stone, then the caption "nature";
  - houses and bricks, then "things people make";
  - size and speed, then "qualities".
- **B082 (9:09.8–9:17.5):** patrol, sport and transport, then "things people do". The labels clear, and the camera settles on B082a's opening pose. The ball fades out from 9:17.0 to 9:17.9 so that B082a's identical ball takes over.

## Checks
- **Validator:** 0 errors (1 known warning, mixed voice) and smoothness hits 0.
- **JSON audit:** labels checked every 0.1 s for out-of-frame and overlap. One sample at about 10 % opacity during a fade-out is partly off frame (houses, 9:07.0). Longest camera still: 0.2 s. The eye never comes within 2.2 of the origin.
- **Legibility:**
  - Chips are 70 px tall, about 35 px cap height. Tags are 72 px tall, about 34 px cap height.
  - Contrast: ink on #bcaf9b is 6.4:1; chip text on its plate is about 13:1.
- **Frames:** 20 warm fast-lane frames (chk1–3), all looked at.
  - Fixed after looking: location arrow running under the caption; dimmed property arrows cluttering the house view; branch captions drawn over arrows; qualities chips crowding patrol.
  - The final caption placement (arrow-avoiding layout) is checked by JSON only. I had no frames left for it.

## Open
- **No pulses.** No ASR is installed. Draw times come from silence boundaries in the take plus word onsets estimated within each phrase.
- **Hand-off and handover:**
  - B082a (J0098/J0115) is not on live. Until it is, the ball fades out to an empty stage at 9:17.9.
  - b073-077 is unbuilt, so B078 dissolves in over whatever plays before it.
- **Root:** this job adds 3 slots: a node child, `spaces` and `styles`. Other builders adding the same lists may conflict at integration.
- **Rough look:** the 980-spoke mass is dense. The category captions in B081 can sit some way from their cluster.
