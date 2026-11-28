---
name: motion-graphics-explainer
description: Direct, plan and build narrated explainer motion-graphics videos that read as film, not slides: shot direction, motion craft, camera, type and stroke minimums, swarms, image assets.
---

# Motion-graphics explainer

Use this skill for any narrated explainer or motion-graphics video. Use it together with **explainer-audio-mix** for the sound, and run **video-review-gate** before anything is delivered. All sizes assume 1920×1080 at 30 fps. Percentages are of frame height unless stated.

## 0. The slideshow test (the failure to avoid)

A shot reads as a slideshow if any of these is true. Each one means rework, not a note.

- There's no scene: assets float on a solid or gradient background instead of playing out in a real place.
- Elements fade in and then sit still. Opacity is the only thing that changes.
- A new static layout appears for each narration line: boxes, cards or centred text.
- Objects are drawn as thin vector outlines when an image of the real thing could be used.
- A flat colour fill stands in for a surface (a brown rectangle as a "desk", a green one as a "board").
- The subject occupies a small part of the frame and the rest is empty.
- Text is small relative to the frame. Lines are hairlines.
- Nothing moves except the element being introduced (there's no secondary or ambient layer).
- Shots are joined by cuts or crossfades with no shared element. The camera zooms for no narrative reason.
- The same icon is repeated to mean "many kinds".

## 1. Plan before building

Write the plan first. It should hold at least 80% of the decisions; anything left to the build is a gap.

1. **Beat sheet from the real voice track.** One row per narration phrase, with word onsets measured from the audio (forced alignment or an energy envelope), never estimated.
2. **For each beat, record:**
   - the subject (what the eye must land on)
   - its image asset
   - its entrance (property, direction, duration, easing)
   - what it becomes in the next beat (the transformation link)
   - the camera (framing, axis, start and end)
   - on-screen text (exact copy, tier, effective size)
   - the sound event
   - one sentence on why: the idea the beat makes visible
3. **Asset audit before design.** Nothing carries over from an earlier round by default. Judge every existing asset against the new plan's scenes and the standards, and keep it only with a written reason. Replace everything else. Then list the new images to generate: subject, angle, lighting, size, alpha required, and the prompt. Request them early.
4. **Motion identity**, recorded once for the film (or once per unit, with a stated reason):
   - one signature easing used for about 80% of moves
   - a duration palette of three values (quick, standard, slow)
   - one entrance pattern
5. **A recurring character.** If the film has one (for example a token or particle), give it a consistent look, a scale range and a behaviour, and track its position across every shot boundary.

## 2. Visual rules

- **Every unit happens in a scene.** Before designing anything, choose a real place for each unit: a room, a street, a library, a classroom, a sky over a city. Build it from image plates in depth (a background plate, midground set pieces, foreground elements) with light that has a direction and a time of day. Every motion graphic plays out inside that place, and objects touch its surfaces, catch its light and cast shadows into it.
  - A solid colour or gradient with assets floating on it is a slide, not a scene. It fails review.
  - The plan states each unit's place, why the place fits the idea, and how one place hands over to the next (a window, a zoom, light that carries through).
- **Images for objects.** Use photographic or rendered PNG/WebP with alpha. Use vector line art only for diagrams and data, never for physical objects or surfaces.
- **The subject fills the frame.** Its bounding box is at least 50% of frame width or 60% of frame height while it's being discussed. Supporting elements sit around it, not stacked in a corner.
- **Depth in 2D.** The video is 2D, and depth is built from the assets and the animation, never left flat. Every shot has at least three planes: background, midground and foreground. Each shot uses at least four depth cues:
  - occlusion
  - parallax (the foreground moves fastest)
  - relative scale that changes with dolly
  - atmospheric haze and lower contrast on distant layers
  - depth-of-field blur away from the focus plane
  - cast and contact shadows
  - light falloff from the scene's source
  - motion that slows and shrinks as things move away
  - Give each layer a depth value, and derive parallax, scale, haze and blur from it.
- **Three motion layers in every shot.** A shot that looks flat usually lacks the secondary or ambient layer.
  - primary: the subject's action
  - secondary: elements that react to it, such as shadows, particles or connected parts
  - ambient: slow background life
- **Clean layout.** Readable elements never overlap, and no line, connector or particle crosses readable text.
- **Variety means variety.** When the narration names several kinds of thing, show distinct, recognisable objects, not copies.

## 3. Type and strokes (minimums)

Measure the **effective size**: size × camera zoom × every parent scale, at every frame where the element is visible.

| Element | Minimum at 1080p | Source |
|---|---|---|
| Text the viewer must read | line height ≥ 7% of height (font ≈ 63 px+) | BBC Subtitle Guidelines §9.2.1. The size isn't reduced on small phones (§9.2.2). |
| Secondary text | 60–80% of its primary, never under 48 px | Lower-third guidance (48–64 px names at 1080p) |
| Titles | 80–120 px | Same guidance |
| Text placement | inside title-safe, 90% of width and height | SMPTE ST 2046-1 |
| Subjects about to be named | inside action-safe, 93% | SMPTE ST 2046-1 |
| Contrast | 4.5:1 (3:1 for titles) | WCAG 2.2 SC 1.4.3 |
| Any stroke | ≥ 2 px (thinner strokes shimmer on mobile) | Video design-system practice |
| Primary strokes (outlines, connectors, timelines) | ≥ the stem width of the must-read text beside them: about 6 px with a Regular weight, 8 px with SemiBold at 63 px | Derived: lines and words read at the same weight |
| Secondary strokes | ≥ 4 px | Same derivation |

- Set variable-font weights explicitly. A variable font's default instance may be Thin.
- A callout stays on screen 2–6 s. Words appear when they're spoken, not before.
- Texture text (unreadable print on paper, background code) carries no information and is marked as texture in the data.

## 4. Motion craft

- **Easing.** Never use linear easing for spatial movement. Linear is only for constant mechanical motion (conveyors, spinning wheels, progress).
  - entrances ease out (decelerate)
  - exits ease in (accelerate)
  - moves within the frame ease in and out
  - loops use a sine ease
- **Anticipation and follow-through.** Give 2–4 frames of counter-motion before a big move. Secondary parts keep moving 4–8 frames after the primary stops (overlapping action).
- **Arcs.** Natural motion travels curved paths. Orient objects to their path.
- **Durations at 30 fps.** Entrances run 30–50% longer than exits.
  - text reveal: 15–25 frames, ease out
  - transition: 10–20 frames, ease in-out
  - lower third: 12–18 frames in, 8–12 frames out
- **The 1/3 rule.** No move crosses more than a third of the frame without an intermediate key. With three or more elements, no more than a third move at once.
- **Stagger.** Groups enter with 50–100 ms between items, and the whole group within about 500–600 ms.
- **Motion blur.** Use it on fast moves, with the shutter at 180° (half the frame time).
- **Exaggeration.** It's allowed: an overshoot of 105–120% that then settles reads as alive. It needs to be consistent with the film's personality.

## 5. Camera

- Use controlled, single-axis moves (push, pan, tilt, crane), each with a clear focus. Ease every move in and out. Avoid untethered, wandering moves.
- The camera doesn't push in past something before the narration reaches it. Anything about to be named stays inside action-safe.
- Hold the camera still while text is being read, for at least the reading time.
- **Transitions connect the two shots through something they share:**
  - a match cut (a shape continues)
  - a morph (an object becomes the next object)
  - a push-through (the camera travels into an object)
  - a motion-blurred whip
- Avoid crossfades between unrelated frames. Avoid black gaps longer than 0.5 s unless the beat is about darkness and something (the character) remains visible.

## 6. Swarms, flocks and particles

- **Murmuration model.** Each agent aligns with, and is attracted to, its roughly 7 nearest neighbours (topological, not a fixed radius; Ballerini et al. 2008). It also keeps short-range separation. Real starling flocks are denser at the edge than at the centre. Disturbances travel as turning waves across the flock.
- **Agents are birds or fish, not dots.**
  - Give each agent a heading, a speed between a minimum and maximum, and a turn-rate limit.
  - Draw them as oriented streaks or bodies with motion blur, sized by depth.
  - Fish schools are more tightly aligned (polarised) and turn together faster.
- **Turning into a shape.**
  - Agents keep flocking until they're assigned targets.
  - They arrive with damped springs, staggered by distance.
  - They keep a small living jitter after arrival.
- **Turning back into a flock.** Release the agents with an impulse along the shape's tangent, not straight outward.
- **No inert particles.** Particles that don't move or don't mean anything (static dotted lines, stray trails) are removed.

## 7. Hand-drawn and chalk

- **Chalk writing is handwriting.**
  - Each letter is drawn along stroke paths in writing order, with pressure-varying width (≥ 4 px), grain with dropouts, and a slightly wandering baseline.
  - Chalk dust gathers at stroke ends.
  - Don't wipe a typed font in from left to right.
  - If a font is used, it's a handwritten chalk face revealed along its strokes.
- **The board looks like a board.** Use a photographed slate with its frame and rail, ghosting from earlier erasing, and erased smears that stay where the eraser passed.
- **Drawings are drawn.** Lines are imperfect, overdrawn at the corners, and drawn in an order a person would draw them.

## 8. Build and review loop

1. Before the first full render, render full-size stills at the busiest moment of every shot and look at each one.
2. Review every shot at 25% scale (480×270) and at phone width (about 390 px wide). If you have to squint, it's too small.
3. Run the measurement checks: effective text size, safe areas, stroke widths, overlaps.
4. Render scenes as separate files with identical settings, join them with the concat demuxer and `-c copy`, then mux the audio.
5. Run **video-review-gate**. Don't deliver a render that fails it.

## Sources

- BBC Subtitle Guidelines §9.2 (font size and line height): https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles/
- SMPTE ST 2046-1 safe action and safe title areas, as summarised by the NAB: https://www.nab.org/xert/scitech/pdfs/tv031510.pdf
- WCAG 2.2 SC 1.4.3 Contrast (Minimum)
- cursa.app, "Titles and Simple Graphics" (1080p title and lower-third sizes, safe margins, on-screen durations)
- LottieFiles motion-design skill (easing direction, three motion layers, 1/3 rules, stagger budgets): https://github.com/LottieFiles/motion-design-skill
- dylantarre/animation-principles, video-motion-graphics (the 12 principles for video; frame counts for anticipation, follow-through, text and transitions)
- IBM Design Language, animation tips (controlled camera moves, rhythm)
- Ballerini et al. 2008 and Hemelrijk & Hildenbrandt 2015 (topological neighbours, 6–7 for starlings); Hoetzlein 2024, Flock2 (agitation waves)
- Remotion agent skills (frame-driven interpolation, clamped extrapolation, scene sequencing): https://www.remotion.dev/docs/ai/skills
