# VOICE BATCH — arc v4 FINAL (P033 / J0037, 2026-12-11 00:44 EST)
Ready for ONE HQ request by the orchestrator (Muse (Ravi) → Codex, root HQ.json on muse/section-zero-polish). **Not posted** by this job.
- Voice: Hadi's cloned voice, same recipe as earlier deliveries (fal-ai/chatterbox/text-to-speech with the approved Hadi reference; workshop archive voice/takes.json). 48 kHz 24-bit WAV, one file per line, file name = beat id (e.g. `B094e.wav`), transcript must match the text below word for word. No music, no effects, ≤ 0.15 s silence at head and tail.
- Target s = beat length in the plan (arc v4 §2); the spoken line should run ≈ 0.3–1.0 s shorter (natural pace ≈ 3.6 words/s like the neighbouring takes). If a take runs long, keep it (do not speed up); the plan absorbs it.
- Source of truth for text: `plans/plan/arc-v4/beats.py` (`python3 beats.py voice`). Story: `plans/observe/OBS_story-arc-after-concepts.md` v4 §2.
- Unchanged beats are not listed (existing clean takes are used; tightened beats keep their takes whole). B086's sentence 2 is removed by JSON, no take needed.

| # | Beat | Status | Exact text | Target s | Words |
|---|---|---|---|---|---|
| 0 | B075a | new | Inside one family, smaller directions sort out the kinds. | 4.0 | 9 |
| 1 | B079a | new | Now add every concept we know. Keep only where each arrow points: the tips cover a ball. | 6.0 | 17 |
| 2 | B082a | new | Some directions run right across the ball. The step from man to woman also takes brother to sister, and even king to queen. | 7.0 | 23 |
| 3 | B082b | new | Others do too: one boat to many boats, sail to sailed. | 4.5 | 11 |
| 4 | B082c | new | Each step is one direction, shared by many words. | 3.5 | 9 |
| 5 | B082d | new | Let's thin it out. Hundreds of thousands of arrows, then just a handful: boat, houseboat, house. | 7.0 | 16 |
| 6 | B086a | new | That step is a translation. Take the same step from house, and you land on casa. | 6.0 | 16 |
| 7 | B086b | new | How does a model learn steps like this? Its training text holds millions of translated sentences. | 6.5 | 16 |
| 8 | B086c | new | Directions are so alike across languages that each translated pair helps line up many at once. | 5.5 | 16 |
| 9 | B086d | new | Keep the meaning, change the language. That's a text calculator, and translation is its first job. | 5.0 | 16 |
| 10 | B086e | new | Back in concept space. A model reads pieces of text called tokens, so let's call this token space. | 6.0 | 18 |
| 11 | B092a | new | Dictionaries go in circles. Every word is explained with other words, and each explanation should point where its word points. | 7.0 | 20 |
| 12 | B092b | new | Different words, same meaning: in about twelve thousand directions, they point nearly the same way. | 6.0 | 15 |
| 13 | B094 | reword | That's the calculator again. Change what goes in, and the direction that comes out changes. | 6.0 | 15 |
| 14 | B094a | new | Back to our ball. This time, give every arrow its length back, and it bursts open. | 5.0 | 16 |
| 15 | B094b | new | Some directions hold whole families of finer directions inside them, and their tips lead on to others. | 6.0 | 17 |
| 16 | B094c | new | The deeper you go into a family, the more directions there are. | 4.5 | 12 |
| 17 | B094d | new | It's a sketch: each family gets its own starting point. A real model uses one. | 5.0 | 15 |
| 18 | B094e | new | Boatness is two tokens, boat and ness. Ride the boat road, ness on top. House joins: things people make. | 6.5 | 19 |
| 19 | B094f | new | Tree joins: things in the world. Each carries its own ness. | 3.5 | 11 |
| 20 | B094g | new | Down to thing: nouns. Thingness is a real word. | 3.5 | 9 |
| 21 | B094h | new | Small and swift join, where ness really lives. Every ness points one far way: the quality of being something. | 6.0 | 19 |
| 22 | B094i | new | Boat and house together: things people make. We only see three of its directions. | 4.5 | 14 |
| 23 | B094j | new | Sort them by how new the idea is, and the group leans one way: inventions. | 4.5 | 15 |
| 24 | B094k | new | Inventions are ways of getting things done. One word for that: technology. | 4.0 | 12 |
| 25 | B094l | new | Each phrase points where a single word points. | 2.5 | 8 |
| 26 | B097a | new | Tell the same story with different sentences, and it lands in the same place. Even what you type to a model, your prompt, becomes a direction. | 8.0 | 26 |
| 27 | B099 | reword | Across three journeys, somebody finds the way home. That's what the book is about. | 6.0 | 14 |
| 28 | B105 | reword | Hear the same word twice. If the words around it change, could its direction change too? | 6.0 | 16 |

**29 lines** (#0–#28): 25 new, 3 reworded (B094, B099, B105), 1 new in b073-077 (B075a).

Pronunciation notes for the request: "casa" = Spanish KAH-sah; "ness" as in the suffix; "thingness" THING-ness; in B092b say "twelve thousand" (the plaque carries 12,288).

Optional, NOT in the batch (would add ≈ 2.5 s; Doc #28): "Google researchers showed this step in 2013." — only if the orchestrator decides to spend the time; source Mikolov, Yih & Zweig 2013.

Already requested elsewhere (do not duplicate): B027 values/directions line and B015/B030 (HQ m-muse-006).
