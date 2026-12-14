# 3.2 Quadrillion Tokens · Claude "scale" cut · director's notes (round 4)

Every decision now lives in the data: `video.json` (style, beats, assets, sound), `units/u1..u4/unit.json`
(every node, time and camera key, each with its `why`) and `cues.json` (the script, every line's placement and
every word's time). This file is the reading guide: the idea, the arc, and where each choice is recorded.

## The idea
Make an unimaginable number physical, then show why it exists. If every token were a 1 cm amber tile, one month
of Google's tokens is a cube 1.47 km on a side in a model city. The film measures it, shows the stream at work,
traces it back to one 2017 paper, and ends on the road this series will walk.

## Style
- **The character:** the token, one amber resin tile. It is the only warm, luminous material in the film. It
  opens the film alone, flows as a river through chapter two, becomes the words on the 2017 desk, and closes the
  film alone again (`token_hero`).
- **The places:** a night model city seen low across its roofs (U1, U2, U4); the same city from above (U2 end);
  a 2017 desk behind one lit window (U3), reached by pushing through that window and left by pulling back out.
- **Motion identity:** `video.json` `style.motion`: quint-out entrances, eased exits, in-out moves; 0.4 / 0.7 /
  1.4 s; one entrance (rise with a short blur).
- **Type:** IBM Plex Sans and Mono, tiers in `style.type`, each with its size reason. Must-read text is never under
  63 px, secondary text (sources, small ink) never under 48 px and titles never under 80 px, at any frame
  (measured, `reviews/r4-text.md`).

## Arc (chapters in `video.json` `units`, beats b01–b20 in `video.json` `beats`)
1. **Scale (U1, 0–47 s).** One token; what a token is (the sentence builds tile by tile); the month cube rises in
   the city; the 2024 cube beside it (330×); all public human text as a cube a tenth of the month; ten copies of
   it stack into the month, again and again.
2. **Work (U2, 47–97 s).** The camera follows the river downstream and stops at each job: a search answered in
   words (a true answer), billions of them as a field, a voice becoming text, a document becoming a summary, a
   sentence read in Spanish. Electricity and tokens side by side. The city from above: the old industrial
   district (physical power) and the token network (cognitive power).
3. **Origin (U3, 92–154 s).** The year rolls back to 2017; the camera pushes through the lit window to the paper
   on the desk. The motif sentence "I tied my boat at the dock." first fails to translate, then is used for
   next-word prediction and attention (boat points to dock; horse points to post), then translates correctly into
   German and French with the paper's record scores. The layer stack is built on the desk; "Transformer";
   ChatGP**T**. The camera pulls back out through the window.
4. **The series (U4, 153–177 s).** One path from 2017 to today, with abilities growing into larger ones along it;
   "understand, use, live through"; everything converges to one token, and the opening number returns.

## Script
The published narration, edited within the 20% allowance (net +66 of 343 published words, 19.2%; `cues.json`
`transcript` lists each change and its reason). Length 176.97 s, inside Hadi's 3-minute limit; the extra time is
pauses and picture, not words (`video.json` `length`).

## Sound
`video.json` `audio`, mixed by `engine/audio.js` in the same compile as the picture: voice clips on the cue chain,
the score stems with designed moments, ducking from the voice schedule, −14 LUFS, ≤ −1 dBTP. Measured table:
`reviews/r4-audio.md`.

## Facts
Every number and every example on screen: `plan/facts.md`.
