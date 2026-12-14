# Section Zero: feel and pacing floor

Last updated: 2026-12-14 EST.

Two teams can follow the same transcript and still make films that feel like different shows. This file sets the shared floor. Items marked **floor** apply to every version. Items marked **recommended** are our standard, offered as a reference; you may do better. Above the floor, pacing, music and feel are yours.

## Tone (floor)

- **A calm, curious workshop guide**, speaking to one viewer ("you"). The viewer is building the answer with us.
- **Question, hold, reveal.** Each idea is asked, given a moment to think, then shown. Never hype-edited, never fast-cut, never a trailer voice.

## Pace and time

- **Speech pace (floor):** 4.8 to 5.4 syllables per second, measured over speech only (pauses excluded). We do not use a words-per-minute target. Do not time-stretch voice takes to hit it; generate a new take with your development voice instead (see Voice below).
- **Pauses are values, with a floor (floor).** A pause belongs to the beat before it, so moving or lengthening one moves everything after it together. Total silence between one beat's speech ending and the next beat's speech starting: floor 0.6 s, target 0.8 to 1.0 s; unit entries and question holds run longer. Fixing pauses that are under the floor lengthens the film, and that is accepted: never trim narration or holds back to a runtime number to compensate.
- **Holds are real (floor).** "Look closer" and the silent beats are moments for the viewer to look. Do not cut them short to save time.
- **Thinking room after a viewer question (recommended):** about 1.5 to 3 seconds of quiet (or picture-only time) between a question to the viewer and the next spoken word. The questions are B004, B020, B022, B024, B035.1, B067 and B103.1. Our own film is below this at several of them today; see [TIMING_REFERENCE.md](TIMING_REFERENCE.md).
- **Unit 7 moves brisker (recommended)** than Units 2 to 4. It is the same trick on a new cluster (houses instead of boats), so it should feel like a quick, satisfying confirmation, not a second lesson.
- **Length:** about 20 minutes is the working size. It is not a hard limit. Do not trim narration or holds to hit a number; final timing is adjusted at the end. Our current per-unit lengths are in TIMING_REFERENCE.md as a reference, not a target.

## Sound

- **Voice: develop with your own, ship with Hadi's (floor; Hadi Nayebi, 2026-12-14).**
  - *During development:* each team uses its own free TTS or voice source to lock timing, pauses and pacing. You may also borrow audio or visual assets from other teams' public branches (all branches are public; keep the license credit, see the repository root).
  - *At final assembly:* the shipping cut swaps one-for-one to Hadi Nayebi's cloned voice, take for take, under the same file names. Development voices never ship. Design your JSON so this is an asset swap, not a re-edit (for example voice modes, or a placeholder/final pair per beat).
- **Speech never overlaps speech (floor).** One voice at a time, in every voice mode.
- **No generic sound effects (floor):** no whooshes, pops, risers, swooshes or stock UI sounds. Only diegetic sounds where the story calls for them. In our film that is exactly two: a camera shutter when each picture is kept (B033 and B040).
- **Music (recommended):** one continuous score under the film, edited on bar lines and ducked under the voice. Your score is your choice.

## Emphasis (recommended)

When a picture element reacts to a spoken word:
- a subtle, scale-only pulse (no colour flash, no decorative glints or sparkles);
- peaking on the stressed syllable, a hair before it (a few hundredths of a second), never late;
- one pulse per spoken mention, at least 0.5 s apart;
- only for an object the narration names and that is on screen.

## Materiality: the story's reference arc (recommended)

The film goes from touchable to abstract and back:
1. **1D:** thick die-cut stickers on a workshop tray.
2. **2D:** the stickers rise off the tray into 3D objects.
3. **3D:** refined 3D objects above the table.
4. **Units 5 to 13:** inside the computer, an abstract void of glowing arrows, wireframes and radial structures.
5. **Unit 14:** back to the warm workshop and its tray.

The return to the workshop in Unit 14 is required by the story (STORY.md). The materials are our reference; another team may choose others if the touchable-to-abstract-to-touchable arc still reads.

## Legibility (floor)

- Text and labels at **at least 4.5:1 contrast** against what is behind them.
- **Readable on a phone 412 px wide**, held upright, without zooming.
- Labels stay on screen long enough to read.
- **Captions (floor):** caption text is the narration verbatim, at most 17 characters per second target and 20 CPS hard cap, measured over the caption's on-screen span; one card at most 7 s and 84 characters. Splitting a line into cards does not lower CPS — holding the card into the following pause does, so extend the span before shortening the words.
- **No unmotivated dimming:** labels and arrows do not fade or darken over time unless the story moves attention elsewhere.
