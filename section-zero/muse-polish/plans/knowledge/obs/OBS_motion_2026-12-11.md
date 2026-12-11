# OBS — motion principles (learning loop topic 5, 2026-12-11)

Research + measurement for the condensed doc `plans/knowledge/MOTION.md`.
Census script: `plans/knowledge/obs/motion_census.py` (reads live wt only).
Run: 2026-12-11 ~14:36–14:55 EST. Live range measured: B001–B040
(fragments b001-005 … b036-040 in `pipeline/wt`).

## What the research says

### S1 — The 12 principles (Thomas & Johnston 1981)
Slow in / slow out, arcs, follow-through & overlapping action, anticipation,
timing, squash & stretch. Real objects need time to accelerate and slow down:
more drawings near the start and end of an action, fewer in the middle.
Natural movement follows arcs, not straight lines. Loose parts keep moving
after the body stops and settle at different times. Anticipation prepares the
viewer (crouch before a jump). Timing — the number of frames an action takes —
sets weight and mood.
— Thomas & Johnston, *The Illusion of Life: Disney Animation* (1981);
summary https://en.wikipedia.org/wiki/12_basic_principles_of_animation

### S2 — Material Design durations & easing (already in STANDARDS §4)
Enter 225 ms, exit 195 ms, standard 300 ms, full screen up to 375 ms;
transitions over 400 ms feel slow; tablet +30%. M3 tokens: short 50–200,
medium 250–400, long 450–600, extra-long 700–1000 ms; longer distance or
larger area = longer duration. Easing: standard (0.4,0,0.2,1), decelerate
(0,0,0.2,1), accelerate (0.4,0,1,1); M3 emphasized-decelerate (0.05,0.7,0.1,1).
Entries ease out, exits ease in, moves ease in-out; never linear except
continuous mechanical motion.
— https://m1.material.io/motion/duration-easing ;
M3 tokens via https://github.com/cgallic/design-os/blob/HEAD/design_os/canon/motion-design.md

### S3 — Duration scales sub-linearly with distance
A fixed duration makes speed vary with distance; a fixed speed makes long
moves intolerably long. Sub-linear scaling — roughly the **square root** of
distance — sits between: short moves stay quick, long moves take longer but
not proportionally. Clamp always: ~150–450 ms for UI motion. Below ~100 ms a
change reads as instantaneous; 200–300 ms the eye can track the path; past
~400 ms motion becomes a wait. Distance bands used in practice: <100 px fast,
100–400 px moderate, 400 px+ slow, full-screen slowest; exits 60–75% of the
enter duration.
— https://www.css-animation.com/core-css-animation-fundamentals/timing-functions-easing-curves/scaling-duration-by-distance-and-size/ ;
https://skillmd.com/skills/yogvidwankhede/motion-design ;
https://www.72technologies.com/blog/motion-ratios-animation-duration-scale ;
https://www.agskills.dev/iart-ai/motion-design-skills/animation-principles
(cinematic camera move 800–2000 ms, same source)

### S4 — Pan speed / judder ceiling (already in STANDARDS §5)
Pan no faster than one image width per 7 s (24 fps, 180° shutter); at
1280 px / 30 fps that is peak ≤ ~6 px/frame, and with **no motion blur** the
ceiling binds at the peak of the ease, not the average. Faster than that,
objects flash across in discrete jumps (strobing). Higher fps or a larger
shutter angle softens it; neither applies here (30 fps, no blur).
— RED, https://www.reddigitalcinema.com/red-101/camera-panning-speed ;
Rick Gerard, https://community.adobe.com/questions-529/avoiding-judder-in-motion-graphics-by-rick-gerard-36294
(Gerard: only whole px/frame speeds give a solid line; non-integer speeds
flicker thin type/lines — already STANDARDS §4)

### S5 — Springs: damping ratio sets the overshoot
ζ < 1 underdamped (overshoots, oscillates, each swing smaller);
ζ = 1 critically damped (fastest arrival, never crosses the target);
ζ > 1 overdamped (sluggish). Overshoot at ζ = 0.7 is 4.6% of the distance
(e^(−πζ/√(1−ζ²))). The useful UI range is ζ 0.7–0.8: one small overshoot
and a clean settle; below ~0.5 the wobble becomes the message. Text and
layout values want ζ ≈ 1 (crossing would be a lie).
— https://preetsuthar.me/writing/what-a-spring-actually-is ;
https://vocab.design/damping ;
https://www.framekitui.live/guides/apple-style-spring-animation-values
(presets: damping ratio 0.75–1 settles in 200–400 ms)

### S6 — Camera paths: fewer, slower, better-eased keyframes
The most common beginner mistake is a camera that moves too fast, snaps into
motion, whips around corners. The fix is almost never more keyframes — it is
fewer, slower, better-eased ones. Smooth (spline) interpolation, eased ends,
level and aimed. A fast aim swing is exactly what makes viewers queasy; keep
the target moving gently or lock the camera to a fixed point of interest.
Deliberate holds let a space breathe.
— https://www.studiomatrx.org/students/architectural-visualization-rendering/camera-paths-and-walkthroughs
(practice)
— Apple Motion manual: smooth the speed at the start and end of a motion
path so the camera starts slowly, reaches full speed, then slows down.
https://www.manualowl.com/m/Apple/M8987B%2FA/Manual/294593?page=806

### S7 — Easing rules with numbers (single-product blog → practice)
Entrances land fast then settle (39.5% of distance in the first 10% of time
for a landing ease); exits 0.35–0.6 of the entrance and accelerating;
follow-through: the trailing property ends 0.05–0.15 s after the main body;
anticipation: hero moves only, a 2–4% dip opposite the move; stagger 30–80 ms
apart, whole run within 0.5 s; camera flights: constant speed in the middle,
eased ends; no dead stops — nothing sits still for more than 0.5 s mid-move;
no linear over 0.3 s.
— https://vawe.dev/blog/easing

### S8 — Angular speed / smooth pursuit (secondary)
Dialogue pans 1.2–2.4°/s (ASC Technical Bulletin #217, 2020, via
https://frameandfocal.com/camera-reviews/six-essential-camera-movements-make-your-videos-look-more-cinematic-377508
— weak source, treat as practice). Smooth-pursuit tracking limit ~25°/s
(J. Neurophysiology 2019, via same). Whip pans are the only exception:
>45°/s reads as a blur, not a judder
(https://genvidatlas.com/pan-tilt/ — weak source, practice).

### S9 — Ease-in build-up (practitioner)
Ease in over 12–20 frames to full speed; ease out before a halt. A fast
reaction can ease in over 3–4 frames, never 0.
— http://www.stopmotionanimation.com/sma1/?archive=forum&topic=1&subtopic=8&message=7341

## What our player already provides (read in player.js)
- Eases: `linear`, `hold`, `smooth` (smoothstep, the default), `standard`
  (0.4,0,0.2,1), `decelerate`, `accelerate`, `emphasized` (0.05,0.7,0.1,1),
  `bezier(...)`, `trapezoid(r)` — constant speed in the middle, eased ends.
- `{"interp":"spline","keys":...}`: monotone cubic Hermite (Fritsch–Carlson)
  through every key — no overshoot, speed stays non-zero through interior
  keys, slope 0 only at the first and last key. Per-key ease modes ignored.
- `bounce()`: gravity 2400, ratio 0.3, hops 2, dwell 0.04 — i.e. 1–2 decaying
  overshoots, the Hadi-approved settle for words.
- Ease names the segment that ARRIVES at a key.

## What our video actually does (motion_census.py, live wt B001–B040)

### Ease inventory (24,009 segments)
| Ease | Segments | Note |
|---|---|---|
| linear | 22,771 | ~all dense baked/sampled tracks (132 tracks with keys ≤0.05 s apart, e.g. ChatGPT's per-frame camera poses, 317-key boat tracks B031–035) — the sampled curve IS the motion; linear between 1-frame-apart keys is not a designed ease |
| smooth (default, absent) | 332 | |
| smooth (named) | 108 | |
| smoothstep | 48 | |
| hold | 107 | deliberate dwells |
| standard (0.4,0,0.2,1) | 19 | Material standard — barely used |
| accelerate | 2 | |
| decelerate / emphasized / trapezoid / bezier | 0 | the named Material eases and the trapezoid camera-flight ease are unused |
| vector keys (no ease slot) | 256 | [t, x, y, …] paths |

### Stop-start risk: per-segment smooth easing with interior keys
Smoothstep has zero slope at BOTH ends of a segment, so a multi-key track
eased per-segment stops dead at every interior key — the "anything"
setting-tool defect (DECISIONS.md: the exit stuttered because x stopped at
+0.84 s while y stopped at +0.60 s). Census: **120 non-baked tracks with
204 interior smooth stops**. Largest: a stretchX track (33 keys, 5 stops),
multi-key opacity fades (6 keys, 4 stops each — small stepped fades),
the B016 x drift tracks (52 keys, 4 stops — sampled drift), ROOT
brass-rule-height (36 keys, 4 stops). The clearest live case of the classic
pattern is B031–035 `in-film-7[1].children[4].children[12]` x/y and
`children[6]` angle: 11–12 keys, 4 smooth stops each on position/angle.
Caveat: closely-spaced keys with small value steps approximate a smooth curve
(the stalls are small); the defect is visible where keys are far apart in
time or value. Spline interp — the player's fix — is used on only **4 tracks**:
B036 camera eye/target/f/center.

### Linear segments >0.3 s in non-baked tracks: 79
By kind: x 20, y 17, opacity 13, draw 12, stretchX 6, scale 4, angle 2,
reveal* 4, base 1. Most are constant-rate progress where linear IS correct
(draw/reveal/opacity wipes) or long slow drifts inside multi-key sampled
tracks (e.g. B016 x: 132→660 px over 15.8 s = 33 px/s ≈ 1.1 px/frame;
B011–015 20.85 s linear segment sits inside an 85-key opacity curve that
starts and ends at 0). No designed constant-speed position move over 0.3 s
was found that is not a sampled drift.

### Designed-move speeds (distance ÷ duration, non-baked x/y pairs)
Fastest: 143–163 px/s (4.8–5.5 px/frame average) on sub-second moves
(B001–B005). Long slow drifts: 6–17 px/s (0.2–0.6 px/frame) over 5–56 s.
Sampled peak speeds (240 Hz sampling of the smoothstep segments) exceed the
6 px/frame ceiling on three early moves:
- `in-film-4[3].children[0]` (t≈2.2–2.9 s): x peak ~8.6 px/frame
- `in-film-4[8].children[1]…children[0]` (t≈14.9 s): x peak ~10.1, y ~3.9 px/frame
- `in-film-4[8].children[4]…children[0]` (t≈31.5 s): y peak ~7.1 px/frame
These are small-object moves the eye can track (smooth pursuit), so the
ceiling is softer than for a camera pan — flagged for an eye check, not a
verdict.

### Camera push B009 (cameras.push, Hadi-locked even-speed look)
- 36.567→38.967 s (2.400 s). x total 121.1 px, y total 204.9 px.
- Eases in AND out properly: first 5 frames mean 0.22 px/frame, middle 5.27,
  last 5 **0.00** — it lands, it does not stop dead.
- Combined peak translation **6.03 px/frame** — exactly at the STANDARDS §5
  ceiling (6 px/frame, no motion blur).
- Scale 1.000→1.627 (+62.7%): peak **1.59%/frame = 47.7%/s**.
- **CONTRADICTION FOUND:** STANDARDS §5 says "B009-style push: ≤ 4 %/s scale
  change at peak". The Hadi-locked B009 push peaks at 47.7%/s — 12× the
  written number. The 4%/s figure cannot describe this push; it fits only a
  slow push-in on a still. Hadi's locked look wins: the §5 row must be
  re-scoped (done in this run — see MOTION.md rule 5 and the STANDARDS §5 edit).
- After the push lands, 7.15 s of held frame before B010 starts (46.112) —
  far over the ≥1 s settle rule.

### B021 tilt-pose (root tracks.tilt-pose)
28 keys, 125.867→127.600 s (1.733 s), pose 0.4→68.0, all linear, peak
4.57 poses/frame (137 poses/s). A measured camera from the cut (sampled,
not a designed ease) — camera moves are the cut's only, so this is a fact
about the cut, not a house choice.

### Bounce signals: 4, all house-standard
words/numbers/english/count-bounce: height 20–24, gravity 2400, ratio 0.3,
hops 2, dwell 0.04 — 1–2 decaying overshoots, exactly the Hadi-approved
settle. No overshoot anywhere else (spline interp forbids it by construction).

## Gaps / blind spots
- Peak-speed sampling assumes the default smooth ease where no ease is named
  and samples at 240 Hz; a rendered-frame check is the verdict for the three
  fast moves, not this census.
- No angular-speed measurement for the 3D spaces (B036+ camera eye/target
  tracks are spline-interpolated; their °/s was not computed — the spaces
  are new and the camera there is the cut's).
- B040+ beats are not in the wt yet; B036–B040 fragments exist but their
  motion was not separately censused beyond the spline camera tracks.
- The 22,771 linear segments were not individually classified; the census
  exempts dense tracks (≤0.05 s gaps) and reports only the 79 long ones.

## Recommended plans
1. Condense into `plans/knowledge/MOTION.md` (rules with numbers + bands,
   how to check with `motion_census.py`, sources S1–S9); point STANDARDS §4
   and §5, playbooks PLAN, OBSERVE, REVIEW, BEAT-ADD, CTX.md and
   WORKER_BRIEF.md at it.
2. Fix STANDARDS §5 in place: re-scope the "≤ 4 %/s" push-in row to slow
   push-ins on a still; record the measured B009 push (peak 47.7%/s,
   62.7% in 2.4 s, peak translation 6.03 px/frame) as the house reference
   for a dolly-zoom push. Hadi's locked look, not a film defect.
3. Proposed jobs to HQ: (a) eye-check the three fast moves peaking over
   6 px/frame (B001–B005, t≈2.6 / 14.9 / 31.5 s) + the B031–035
   multi-key smooth-stop position/angle tracks, frame by frame at phone
   size; (b) tool job: turn motion_census.py's interior-stop + peak-speed
   checks into the validator DECISIONS.md already asked for (flag any move
   whose speed drops to zero at an in-between key), run over the whole video.
4. Next in rotation: 6) text legibility on phone.
