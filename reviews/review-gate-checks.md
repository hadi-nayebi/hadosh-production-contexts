# Standing review gate for every Hadi video (from Dec 21, 2026)

Every round runs all of these on the full render. Any failure blocks delivery. No video reaches Hadi until all pass.

## Motion over time (measured from the render)
- Stillness: frame-difference the render; any stretch over 2.0 s with no visible change fails.
- Stop-start: per-frame speed of each moving asset's position/scale; any move that slows near zero and restarts mid-move fails. Every move is one continuous eased motion.
- Rushed motion: a move the narration explains that finishes too fast to read (under ~0.6 s) or is cut off before it lands fails.
- Cuts: list every hard cut; continuous camera moves/in-shot transformations are the default. Each remaining cut needs a stated reason.
- Streams/swarms: each stream has a source, path and destination its line explains. Converging streams with no reason, or a stray crossing stream, fail.
- Narration pauses: any gap between lines over ~0.8 s fails unless it is a listed intentional beat with a set-up.
- No side notes, sticker annotations or asides.

## Picture
- City reads as buildings at a glance (soft but visible building edges), not a sea of windows.
- Background never competes with the characters (swarm, numbers, captions).
- Every visual action is tied to its narration line; nothing random.

## Transcript
- Hadi's wording kept (80% his, max 20% growth); every line connects to the lines before and after with transitions, no listed disconnected prose.

## Player
- At phone width: plays, touch-draggable seek bar, skip back/forward work, playback resumes at the right frame.

## Standing notes
- Every kind of fault Hadi has named in any round is checked again in every later round.
- The update lists faults this gate found and fixed on its own.

## Plateau rule
- If scores don't clearly rise over three rounds, rebuild from a new written plan instead of patching the same base.
