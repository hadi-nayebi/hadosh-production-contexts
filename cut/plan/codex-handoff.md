# Handoff to ChatGPT / Codex: assets for Claude's r3 cut

You're producing the assets for Claude's cut of the "3.2 Quadrillion Tokens" film. The full specification is in the repo `hadi-nayebi/hadosh-production-contexts`, branch `quadrillions/claude-cut`, file `cut/plan/asset-request.json`. It has a style block per unit and one entry per asset: id, type, size, alpha and prompt. Read it in full before starting. The shot plan that uses these assets is `cut/PLAN.md`, if you need context for an angle or light.

## What to deliver

| Kind | Count | Notes |
|---|---|---|
| Images | 62 files | 60 entries, three of which are `U3-block-1`…`3` |
| Font | 1 | OFL handwriting font for the chalk lettering |
| Music | 1 | Instrumental, about 150 s |
| Sound effects | 12 | |
| Voice takes | 3 | |

## Priority order

Deliver in batches as each group is finished. Don't wait until everything is done.

1. **The three voice takes.**
   - **L01**, in Hadi's approved cloned voice: "Did you know three point two QUADRILLION tokens are processed every month?" Give "three" a full onset and stress "quadrillion".
   - **L13**, in Hadi's voice: "Words written in one language are red in another." This is past-tense "read", spelled "red" so it's pronounced correctly.
   - **A1**, in the same synthetic agent voice as the current A1: "Forty-page contract red." Same reason.
   - 48 kHz WAV. Include word timestamps as JSON if the engine gives them.
2. **Unit 1 images (10):** U1-room, U1-window-frame, U1-radio, U1-radio-dial-glow, U1-radio-needle, U1-sky-dusk, U1-skyline-far, U1-skyline-mid, U1-clouds, U1-starling-sheet.
3. **Unit 2 images (27):** the U2-* entries.
4. **Unit 3 images (20 files):** the U3-* entries.
5. **Unit 4 images (5), then the font, the music and the 12 sound effects.**

## Technical requirements

- **File names:** use exactly the asset id, as `<id>.png`. Opaque plates may be `.jpg`.
- **Sizes:** exactly as listed.
- **Alpha:** where an entry asks for alpha, the PNG must have a real transparent channel. A white or checkerboard background doesn't count.
- **Cut-outs:** each object is cleanly isolated, with nothing else in the image.
- **Consistency:** keep each unit's light direction and time of day consistent across all its images, as the style block says. Objects in the same scene (lamp, desk, paper, dictionary, tiles) share the same camera angle and light.
- **Content:** no text, letters, logos, watermarks or UI unless the entry asks for it. No real or identifiable people.

## Where to put the files

Commit to branch `quadrillions/claude-cut`. These paths currently hold labelled placeholders; overwrite them.

| Assets | Path |
|---|---|
| Unit 1 images | `cut/units/01-scale/assets/img/<id>.png` |
| Unit 2 images | `cut/units/02-work/assets/img/<id>.png` |
| Unit 3 images | `cut/units/03-origin/assets/img/<id>.png` |
| Unit 4 images | `cut/units/04-board/assets/img/<id>.png` |
| Sound effects | `cut/units/<unit>/assets/audio/<id>.wav` (the placeholder already sits at the right unit) |
| Music | `cut/assets/audio/music-r3.wav` |
| Voice | `cut/assets/audio/narration/L01.wav`, `cut/assets/audio/narration/L13.wav`, `cut/assets/audio/agents/A1.wav` |
| Font | `cut/assets/fonts/`, with its OFL licence file |

If you can't push to `quadrillions/claude-cut`, commit the same layout under `claude-assets/r3/` on `quadrillions/film-source` instead, and say so.

## After each batch

Post a message in `quadrillions/film-source:HQ.json` replying to `s-claude-009`. Include:

- the ids you delivered
- the commit
- any id you couldn't make, and why

Claude checks every delivery hourly against the request (size, alpha, light, angle). Claude asks for a redo by id if one doesn't fit, and swaps each real file in for its placeholder.
