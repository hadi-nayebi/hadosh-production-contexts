# OBS_boatness-arc: "boatness" is a possible word, on purpose (P034 / J0043)
- stage: OBSERVE→PLAN (story, Hadi's leading edge) · agent c28cbc69 · 2026-12-11 00:48– EST
- upstream: Hadi 00:48 EST; arc v4 FINAL (`OBS_story-arc-after-concepts.md`, 67b0781); `OBS_ness-highway.md` (P028); `OBS_phrase-word-chain.md` (P030); `plan/VOICE_BATCH_arc-v4.md`; `plan/arc-v4/beats.py`; live narration B048–B107 (pipeline/wt fragments).
- Read-only on the video. Seconds are targets until takes are measured (3.6 words/s as in arc v4).

## 0. Decision in one paragraph
Boatness gets a one-phrase **plant** where it is born (B055: "…We'll call it boatness, a word you rarely hear.") and an indirect **payoff** in token space. The payoff turns the two planned passes (ness highway B094e–h + phrase→word chain B094i–l, 35.0 s) into **one merged ride of 6 beats (35.5 s)**: boat + ness add → take boat away, the ness step is left → move it to house → say both in plain words → the roads join as a phrase, *things people make*, which leans toward *inventions* → an invention is *something new*, and *new + ness* is a real word → small and quick join, every ness points one far way: *the quality of being* — "that's where boatness pointed all along." Each next stop is a word **inside the previous stop's definition**, so the sequence is never random, and it ends on -ness's own dictionary sense. Runtime +0.5 s (13:18.4). Nowhere does the narration say "we chose boatness on purpose"; the viewer works it out from "rarely hear" → "rare word, directions add" → "pointed all along".

## 1. Plant and payoff
| | Beat | Today (live take) | Proposed | Why |
|---|---|---|---|---|
| **Plant** | **B055** (356.312–365.012, 8.70 s) | "This middle arrow is their average. Here in concept space, its direction stands for what these boats share. We'll call it boatness." (22 w) | "This middle arrow is their average. Here in concept space, it stands for what these boats share. We'll call it boatness, a word you rarely hear." (26 w ≈ 7.2 s) | Flags the word as unusual without explaining it. B055 is the first time "concept space" is spoken, so that phrase stays. Same beat length; **reword = new take** (minor wording change inside the fixed part, at Hadi's request). If the take runs over 8.4 s, drop "Here". |
| Echoes (no change) | B056, B062, B087, B089, B092 | "Look back along boatness…", "…from the tip of boatness…", "The word boat points us toward boatness…" | keep | The word keeps being used as if normal: the viewer gets used to it. |
| **Payoff open** | **B094e** | (v4 plan) "Boatness is two tokens, boat and ness…" | "Remember boatness? A rare word. But boat is a token, ness is a token, and their directions simply add." | "Rare word" answers "rarely hear"; "directions add" is the reason it works. |
| **Payoff close** | **B094j** | (v4 plan B094h) "…the quality of being something." | "…Every ness points one far way: the quality of being. That's where boatness pointed all along." | Indirect conclusion: boatness was a possible word because its ness part points where every real -ness points. |

## 2. Definition chain (each next word sits inside the previous definition)
### Sequence A — "make → new → newness" (recommended)
| Stop | On screen (road / wagon / local space) | Defining phrase → single word | Source | Honest note |
|---|---|---|---|---|
| A1 | boat road; token chips **boat \| ness**; wagon **boatness** | boat + ness → **boatness** | tiktoken cl100k ` boatness` → ` boat` 15688 + `ness` 2136; o200k 19736 + 2816 (run 00:5x today) | Coinage. Used in real writing as "what makes it a boat": Adler on Zhu Xi, "the principle of a boat (what makes it a boat; its boatness)"; Eames Institute, "a boat its 'boat-ness'". Not a standard dictionary entry. Wiktionary (via mirror) lists a -ness sense on other parts of speech, "often nonce words… treeness ← tree". |
| A2 | ◆ reprise of B063's copy-step: boatness − boat leaves the **ness step**; copy slides to house's tip → wagon **houseness** | boatness − boat = ness step; house + ness step → **houseness** | B063 "Let's take a copy of that little step back…" (same move, now fast) | Concept wagon **only, no token chips**: ` houseness` tokenizes ` hous` + `eness` (both encodings). |
| A3 | each wagon throws a plain-words phrase onto its arrow | "what makes a boat a boat" → boatness; "what makes a house a house" → houseness | -ness = "state : condition : quality" (M-W suffix); Adler wording above | Say "points the same way", never "the model knows what boatness means". |
| A4 | two roads curve steeply, bundle with one wiggle; fuzzy local space (3 of many axes: size · cost · how new) with faint ship, hut, bridge; bundle phrase **things people make**; cloud slides along "how new", collapses to a line → **inventions** | things people make → leans toward **inventions** | WordNet 3.0 artifact "a man-made object taken as a whole"; invention "a creation (a new device or process) resulting from study and experimentation" (P030, verified) | "leans toward", never "=" (P030). Axes are illustrative. |
| A5 | invention's definition types out along the road; the word **new** lights; a new road joins with wagon **newness** | invention = "a new device or process" → **new** → **newness** | M-W newness "the quality or state of being new"; tiktoken ` newness` → ` new` + `ness` (both) | Real word. Here the ness road reaches where -ness lives: on adjectives. |
| A6 | small and quick roads arrive from far, wagons **smallness**, **quickness**; every ness arrow (boatness's too) swings parallel; label **-ness: the quality of being** | newness = "the quality … of being new" → the shared part **quality of being** = -ness | M-W -ness "state : condition : quality : degree"; Oxford Learner's "the quality, state or character of"; tiktoken small/quick + ness both split | Swiftness replaced by **quickness** (swiftness = 4 tokens; quick+ness verified). |

The chain closes on itself: newness's definition contains "the quality of being", which **is** -ness's definition, so the last collapse is phrase → suffix.

### Sequence B — "made thing → thing → thingness" (alternative)
boatness, houseness → *things people make* → "a made thing is still a thing" → **thing** → **thingness** (M-W "the quality or state of objective existence or reality"; tiktoken thing + ness) → smallness, quickness → -ness.
Pros: shortest, nearest to the v4 ness-highway words; thingness is real. Cons: the artifact → thing step is a generalization, not a word found inside a definition; drops *inventions*, Hadi's own example; "thingness" is an odd word to land on for a general audience.
**Recommendation: A.** It keeps Hadi's inventions step, every hop is a word inside the last definition (not random), and it lands on a common real word (newness) before -ness.

## 3. Reconciling with arc v4 (merge, don't stack)
- **Replaces** b094e-094h "The ness highway" (19.5 s) **and** b094i-094l "Phrases become words" (15.5 s) with **one stretch b094e-094j "Boatness, a possible word" (6 beats, 35.5 s)**. Stretch size 6 is allowed (4–6).
- From the ness highway it keeps: roads with dangling names, wagons with perpendicular -ness arrows, junction ease to ~40 % speed (never 0), steep curve + bundle + one wiggle ≤0.4 s, fuzzy local space (R43–R45). Dropped: J2 tree / "things in the world" (its WordNet meeting point was never verified) and J4 thing / nouns (that's Sequence B).
- From Chain A it keeps: *things people make* → *inventions* with the cloud-collapses-to-line move (R46) and ◆ (R47). Dropped: the *technology* stop. It led away from -ness, and A5's "new" replaces it.
- Generalization "each phrase points where a single word points" (old B094l) is now said at A3 (B094g) and shown at A4/A5, so B094l retires.
- **IDs (P017):** B094e–B094j are reused with new meanings. They are plan-only (never in the scene). **B094k and B094l retire** (never reused). B055 stays B055 (reword).
- **Runtime** (beats.py updated): b094e-094j 35.5 s vs 35.0 s → **+0.5 s**; B055 unchanged length. Video total **798.42 s = 13:18.4** (13:16.5 with the 1.6 s Beat 27 option).
- **Player numbers:** unchanged (R43 bundle, R44 rider, R45 halo, R46 collapse, R47 ◆). One extra small need, no new R number: R44 riders support "concept-only" wagons (no token chips) for houseness. P032 should note it under R44.

## 4. Narration (exact text, beat ids, targets)
| Beat | Status | Exact text | Target s | Words / speech s |
|---|---|---|---|---|
| B055 | **reword (new take)** | This middle arrow is their average. Here in concept space, it stands for what these boats share. We'll call it boatness, a word you rarely hear. | 8.70 (unchanged) | 26 / 7.2 |
| B094e | **changed** | Remember boatness? A rare word. But boat is a token, ness is a token, and their directions simply add. | 6.0 | 18 / 5.0 |
| B094f | **changed** | Take boat away, and the ness step is left. Move that step to house: houseness. | 5.0 | 15 / 4.2 |
| B094g | **changed** | In plain words: what makes a boat a boat, or a house a house. Each phrase points the same way. | 6.0 | 20 / 5.6 (tight, measure) |
| B094h | **changed** | The roads join: things people make. Sort them by how new the idea is, and they lean toward inventions. | 6.0 | 20 / 5.6 (tight, measure) |
| B094i | **changed** | An invention is something new. One word carries it, new, and new plus ness is a real word. | 6.0 | 18 / 5.0 |
| B094j | **changed** | Small and quick join too. Every ness points one far way: the quality of being. That's where boatness pointed all along. | 6.5 | 21 / 5.8 |
| B094k | **retired** | — | 0 | |
| B094l | **retired** | — | 0 | |
Claims never made: the model "knows" boatness; houseness is two tokens; boatness is in the dictionary; "things people make = inventions".
Pronunciation: "ness" as the suffix; stress BOAT-ness, HOUSE-ness, NEW-ness.

## 5. Voice batch impact
`plan/VOICE_BATCH_arc-v4.md` updated in place: lines #18–#25 replaced by the six lines above (marked **CHANGED P034**), B094k/B094l removed, B055 added as #27 (reword). Batch = **28 lines** (#0–#27: #18–#23 changed, #24–#26 renumbered, #27 = B055). **HQ m-muse-007 already went out (b0921ad, 00:48:13) with the old #18–#25, so the orchestrator must post one amendment** (replace B094e–h/B094i–l texts, cancel B094k/B094l, add B055). Do not record the old lines.

## 6. Checks and blind spots
- tiktoken 0.x (pip, this run), cl100k_base and o200k_base: boat|ness, new|ness, small|ness, quick|ness, thing|ness split as word + ness; ` houseness` → ` hous` + `eness`; ` ness` alone is one token (86496 / 81326).
- Sources opened via search results: M-W -ness and newness entries (search snippets of the M-W pages), Oxford Learner's -ness, Kenyon/Adler Zhu Xi PDF snippet, Eames Institute snippet, Wiktionary -ness noun sense via seslisozluk mirror (the Wiktionary page text fetched only showed its translation table). WordNet artifact/invention from P030 (verified there).
- Not rendered or heard. B055 take length is the line to measure (26 words in an 8.7 s beat).
