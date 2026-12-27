# VOICE BATCH — arc v4 FINAL (P033 / J0037, 2026-12-11 00:44 EST) · amended P034 / J0043 (boatness arc)
**Read `plans/knowledge/VOICE_FAL.md` before requesting or placing these takes.** Fal only for text Hadi has approved (Hadi 01:17): until then these lines are built with Ravi-TTS placeholders (P036). The m-muse-007/009 lines were posted before this rule — Ravi decides whether to hold them pending Hadi's wording approval.
**P034 amendment:** #18–#23 CHANGED (b094e-094j merged ride, `observe/OBS_boatness-arc.md`); old B094k/B094l lines CANCELLED (beats retired); B055 reword ADDED (#27). HQ m-muse-007 (b0921ad) went out with the old texts → the orchestrator posts ONE amendment message; Codex must not record the old B094e–B094l lines.
**P056 amendment (2026-12-11 02:51 EST, Hadi 02:49):** narration says "category/categories", never "family/families", for a concept group. B075a reworded (not terse: names the example "like boats"); B094b–d family→category. Visual notes may still say family; on-screen labels prefer "category".
**P065 script lock (2026-12-11 03:08 EST, overnight full-video build, Hadi 02:57):** the single source of narration text is now `plans/jobs/P062-full-video/final_script.json` (122 beats). B099 drops "three journeys" (B098 stays cut). Fixed-part lines handled outside this batch, final text: B007 = Hadi's ticked original ("…behind the language model that researchers at Google built.", clone requested m-muse-012); B015 = '…That "twice" belongs to the numbers, not to the words.'; B027 = 'Now draw an arrow from the center to each word. Unlike a single number, two numbers start to point in a direction. And a direction fits words and their meanings better than a single value.'; B030 = 'With one number, we could only say bigger or smaller. With a direction, we can see that the canoe and kayak are alike in more than one way: in size and in history.'. All play in Ravi TTS tonight (two voice modes, P063); clone takes only after Hadi approves wording in context.
Ready for ONE HQ request by the orchestrator (Muse (Ravi) → Codex, root HQ.json on muse/section-zero-polish). **Not posted** by this job.
- Voice: Hadi's cloned voice, same recipe as earlier deliveries (fal-ai/chatterbox/text-to-speech with the approved Hadi reference; workshop archive voice/takes.json). 48 kHz 24-bit WAV, one file per line, file name = beat id (e.g. `B094e.wav`), transcript must match the text below word for word. No music, no effects, ≤ 0.15 s silence at head and tail.
- Target s = beat length in the plan (arc v4 §2); the spoken line should run ≈ 0.3–1.0 s shorter (natural pace ≈ 3.6 words/s like the neighbouring takes). If a take runs long, keep it (do not speed up); the plan absorbs it.
- Source of truth for text: `plans/plan/arc-v4/beats.py` (`python3 beats.py voice`). Story: `plans/observe/OBS_story-arc-after-concepts.md` v4 §2.
- Unchanged beats are not listed (existing clean takes are used; tightened beats keep their takes whole). B086's sentence 2 is removed by JSON, no take needed.

| # | Beat | Status | Exact text | Target s | Words |
|---|---|---|---|---|---|
| 0 | B075a | CHANGED P056 (Hadi 02:49: "category" not "family") | So even inside one category, like boats, smaller directions sort them into kinds. | 4.0 (est. 4.4) | 14 |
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
| 15 | B094b | new · P056 family→category | Some directions hold whole categories of finer directions inside them, and their tips lead on to others. | 6.0 | 17 |
| 16 | B094c | new · P056 family→category | The deeper you go into a category, the more directions there are. | 4.5 | 12 |
| 17 | B094d | new · P056 family→category | It's a sketch: each category gets its own starting point. A real model uses one. | 5.0 | 15 |
| 18 | B094e | **CHANGED P034** | Remember boatness? A rare word. But boat is a token, ness is a token, and their directions simply add. | 6.0 | 19 |
| 19 | B094f | **CHANGED P034** | Take boat away, and the ness step is left. Move that step to house: houseness. | 5.0 | 15 |
| 20 | B094g | **CHANGED P034** | In plain words: what makes a boat a boat, or a house a house. Each phrase points the same way. | 6.0 | 20 |
| 21 | B094h | **CHANGED P034** | The roads join: things people make. Sort them by how new the idea is, and they lean toward inventions. | 6.0 | 19 |
| 22 | B094i | **CHANGED P034** | An invention is something new. One word carries it, new, and new plus ness is a real word. | 6.0 | 18 |
| 23 | B094j | **CHANGED P034** | Small and quick join too. Every ness points one far way: the quality of being. That's where boatness pointed all along. | 6.5 | 21 |
| 24 | B097a | new | Tell the same story with different sentences, and it lands in the same place. Even what you type to a model, your prompt, becomes a direction. | 8.0 | 26 |
| 25 | B099 | **reword, CHANGED P065** | In one line, the book is about somebody finding the way home. Each sentence adds a direction, and together they carry the whole journey. | 6.0 (est ≈7.2 speech) | 24 |
| 26 | B105 | reword | Hear the same word twice. If the words around it change, could its direction change too? | 6.0 | 16 |
| 27 | B055 | **CHANGED P034 (reword, new take)** | This middle arrow is their average. Here in concept space, it stands for what these boats share. We'll call it boatness, a word you rarely hear. | 8.7 (beat unchanged; take ≤8.4) | 26 |
| 28 | B036 | **CHANGED P055 (Hadi 02:47, fixed part)** | You guessed it again. We need a third number, and its direction, straight up from the tray, perpendicular to the last two. | ≈7.3 speech (beat +≈2.6 s via time insert; B036-040 v3.2 §0.15) | 21 |

**29 lines** (#0–#28): 24 new lines (incl. B075a; 6 changed by P034), 3 reworded (B094, B099, B105), 2 rewords in the fixed part (B055; B036 added by P055 2026-12-11 02:47). Cancelled vs m-muse-007: B094k, B094l.

**B036 (#28) voice route:** NOT for HQ yet. When b036-040 is built, the whole stretch B036–B040 plays in Ravi-TTS placeholder takes (iteration-voice rule, Hadi 02:32: never mix placeholder and clone in one part). Clone take only after Hadi approves the final wording. Pace check = syllables/s over speech only, band 4.8–5.4 (VOICE_FAL.md, corrected by P049); new-line length ≈ syllables ÷ 5.0 + breaks.

Pronunciation notes for the request: "casa" = Spanish KAH-sah; "ness" as in the suffix; "thingness" THING-ness; in B092b say "twelve thousand" (the plaque carries 12,288); stress BOAT-ness, HOUSE-ness, NEW-ness.

Optional, NOT in the batch (would add ≈ 2.5 s; Doc #28): "Google researchers showed this step in 2013." — only if the orchestrator decides to spend the time; source Mikolov, Yih & Zweig 2013.

Already requested elsewhere (do not duplicate): B027 values/directions line and B015/B030 (HQ m-muse-006).
