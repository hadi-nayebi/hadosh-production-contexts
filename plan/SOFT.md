# What "soft" means in this film

Measured against Section Zero (the film that follows this one) and against Hadi's note that our cuts read sharp.
Each rule has its reason, and each is set in the JSON (`style.soft` in video.json, and per node where it applies).

## Picture

| Rule | Sharp (before) | Soft (now) | Reason |
|---|---|---|---|
| Time of day | black night, neon windows | blue hour to dusk: a lavender-to-peach sky, windows warm | Night with emissive grids reads as hard sci-fi. Dusk keeps the lit windows (people at work) but lifts everything around them. |
| Blacks | pure black shadows | darkest value about 9% grey, tinted warm blue | Crushed blacks make every edge a cut-out. Lifted shadows are what makes Section Zero's room feel calm. |
| Contrast and bloom | blown-out highlights, hard glow streaks | highlights roll off below white; wide, low glow | A viewer should never squint at a light. |
| Tokens (motes) | streaked sparks, hot amber | round soft discs, warm honey colour, slight transparency, no streak unless moving fast | A token is a small piece of text, not a spark. Round and soft reads as something you could hold (Section Zero's ceramic words). |
| Swarm motion | fast, wheeling | slower: about half the speed, wider turns, gentle settles | Calm movement lets the eye follow the idea. |
| Stream motion | fast laminar lanes | slow drifting current; lanes feathered | A river, not a laser. |
| Camera | dives, 280 m/s fly-backs | glides with long eases; nothing faster than the eye can follow | A camera that rushes tells the viewer to hurry. |
| Edges | hard frames, hard tint boxes | depth of field, feathered edges, rounded backings | Section Zero has no hard edge that is not a real object's edge. |
| Materials | emissive geometry | paper, glass, stone, wood, light through windows | Tactile things are friendly; glowing geometry is technical. |
| Type for words people say or write | semibold sans | a warm serif (Bookman-like) in cream | The series already writes words as printed or engraved serif. Numbers and labels stay in the sans, smaller and lighter. |
| Text arrival | hard pop | fade with a small rise (8 px), 0.45 s | Words should arrive like a thought, not a slide. |
| Colour | saturated amber vs cobalt | honey, cream, dusk lavender, a little sage; cold blue only for the industrial past, and muted | Fewer, gentler colours, and each keeps its one meaning. |

## Script

| Rule | Example |
|---|---|
| Talk with one person: "you", and questions they can answer in their head | "How much is that?", "Try it: I tied my boat at the..." |
| Plain words, no hype | "Holy grail" → "people had long hoped for machines that could..." |
| Claims about the future are hedged and human | "this may be the start of something that multiplies the reach of our minds" |
| Give the viewer the next move before showing it | "You probably thought dock." |
| No commands to the viewer | "Let me say that again" and "Think about it" are gone |
| End by opening the next door | the last line is Section Zero's own opening question |

## Voice

Warm, unhurried, conversational, like explaining to one friend across a table. One continuous take, no
speed or pitch changes. About 2.5 to 2.8 words per second. A real pause (about 1 s) after "I tied my boat at
the..." so the viewer can answer, and before the last question.

## Sound

Soft in sound means nothing lands and nothing ticks: the voice is the only thing with edges, and the music
breathes under it. Every value below is in `video.json` `audio`, with its reason, written by `tools/author/audio_v4.py`.

| Choice | Value | Why |
|---|---|---|
| Stems | keys at -6 dB and the pad; no pulse | the pulse is a beat (3.5 onsets a second, measured), and a beat under speech reads as urgency, not warmth |
| Voice | -16 LUFS, no EQ | take01 is within 0.6 dB of the master recording across the spectrum (measured), so the old +9 dB presence lift would only make it harsh |
| Music under the voice | 22 dB below it (WCAG 1.4.7 asks at least 20) | the mix check measures every line: lowest 22.0 dB, most 24 to 28 |
| Ducking | 6 dB, 50 ms attack, 700 ms release | the slowest release in the usual range, so the music comes back like a breath between lines, not a pump |
| Edit | three pieces of the score, cut on its bar lines (0.56 + 3.62 s grid) with 40 ms crossfades; chroma match at the joins 0.92 and 0.97 | so the score stays one piece of music, and its own stop falls inside the pause after "I tied my boat at the..." (93.66 to 94.66 s inside 93.59 to 94.81 s): the silence the viewer answers in |
| Effects | none | in a soft film nothing hits; every change is carried by light and motion |
| Ends | 1.4 s fade in; the last chord ends at 149.95 s, before the picture ends | the film opens and closes on the music, never on a cut |
| Delivery | -14 LUFS, -1 dBTP (measured -14.06 LUFS, -1.25 dBTP) | web delivery standard |
