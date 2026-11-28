---
name: video-review-gate
description: Strict pre-delivery review for a rendered explainer or motion-graphics video: measured checks, a slideshow-smell audit, reconciliation of the person's last feedback, and a pass/fail report with evidence frames.
---

# Video review gate

Run this before any video is sent to the person. If possible, run it in a fresh agent that didn't build the video, so the work isn't grading itself. The gate's output is a review file with evidence. A render that fails any hard check isn't delivered: fix it and run the gate again.

## Inputs

- the render (full resolution) and its audio stems
- the plan and the project's standards file (or the minimums in **motion-graphics-explainer** and **explainer-audio-mix**)
- every earlier review from the person, and the most recent one in particular

## Step 1: Measured checks (hard)

For each item, report the measured value, the limit, and pass or fail, with the timecodes of any failures.

**Text**

- Every readable text element meets its tier minimum at every visible frame. Effective size includes camera zoom and all scales.
- All readable text stays inside title-safe (90%) while visible.
- Contrast is at least 4.5:1 against the local background.

**Strokes**

- No visible stroke is under 2 px.
- Primary strokes meet the stem-width rule.

**Layout**

- No readable elements overlap. No line or particle crosses text.
- The subject covers at least 50% of width or 60% of height while discussed.

**Camera**

- Nothing that is about to be named leaves action-safe before the narration names it.

**Audio**

- Per voice clip: separation from music ≥ 20 dB, and from effects ≥ 20 dB, each measured separately.
- No effect onset within 0.3 s of speech that's louder than the 20 dB rule allows.
- No continuous noise bed.
- −14 LUFS integrated; ≤ −1 dBTP.

**Technical**

- No unintended frozen stretches and no single-frame pops (intended holds listed by timecode).
- Seams between render chunks show no jump.

## Step 2: Look at the film (hard)

1. Make a contact sheet at 1 frame per second, with frames at 25% scale (480×270). Read every frame. Anything that needs a squint fails.
2. Make full-size frames at the busiest moment of each shot, and at every transition (the frames 0.2 s before and after).
3. View at phone width (about 390 px) for the opening 15 s and for every frame with text.

For each shot, mark every slideshow smell present:

- no scene: assets on a solid or gradient background instead of a real place
- static after a fade
- vector outlines where an image belongs
- a flat fill posing as a surface
- a mostly empty frame
- small text or hairline strokes
- a missing secondary or ambient motion layer
- an unconnected cut or crossfade
- an arbitrary zoom
- repeated icons standing in for variety
- particles with no purpose
- black gaps

Any smell is a fail for that shot.

## Step 3: Feedback reconciliation (hard)

List every point from the person's most recent review, plus any earlier point they repeated. For each one:

- **resolved:** with the timecode and the evidence frame or measurement
- **answered:** with the reason it was handled differently
- **open:** the gate fails

A point counts as resolved only when its evidence is visible in this render. A plan to fix it doesn't count.

## Step 4: Craft review (scored)

Score each category 0–5, noting the weakest shot in each:

- **direction:** each beat shows one idea; the character is consistent
- **motion craft:** easing, arcs, anticipation and follow-through, the 1/3 rule
- **visual assets and depth:** real images, parallax, shadows
- **legibility**
- **transitions:** connected through a shared element
- **audio:** clarity, effect identity, channel changes and other designed moments

Any category at 2 or below blocks delivery.

## Output

Write `reviews/<round>-gate.md` with:

- the measured table
- the per-shot smell table
- the feedback reconciliation table
- the craft scores
- the paths of the evidence frames
- a one-line verdict: deliver, or don't deliver, with the list of blockers

Tell the person only the verdict and the blockers. The file holds the detail.
