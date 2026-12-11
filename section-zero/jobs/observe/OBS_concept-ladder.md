# OBS-P006: Concept ladder and concept sphere (Hadi's idea, 22:40 EST)
- stage: OBSERVE   - job: J0009 (JOBS.md)   - agent: ac57510b
- upstream: plans/jobs/pending/P006.md (Hadi's message at 22:40 EST, 2026-12-10, as Ravi summarised it back to him at 22:43)   - downstream: proposed PLAN jobs listed in §7
- stretch/scope: b049-107 (U05–U08); story-leading-edge, so Hadi decides placement
- branch / commit: muse/sz-plans (see JOBS.md J0009)
- started / finished (EST, real clock): 2026-12-10 22:55:18 / see JOBS.md
- infographic: `observe/concept-ladder/concept_ladder.png` (1080 wide)

## 1. What was looked at
- Narration and visual notes for B049–B107 in the v19 joined scene (root `section-zero-b001-035.final.json`, read-only).
- CONTEXT.md (unit summaries, Doc comments #19–#30), ending/ENDING_OPTIONS.md (A/B/C), observe/CHATGPT_MATCH_B036-086.md, TOOL-3DLINE.md (generic `space3d` layer plan), STANDARDS.md.
- Source for a real "how many concepts" figure: Princeton WordNet 3.0 has **117,659 synsets** (groups of words that share one meaning) across 155,287 words. This is cited in many papers, and the OMW table (omwn.org/omw1.html) lists eng = 117,659 synsets. The figure counts meanings that lexicographers chose to list, not the concepts a model learns. Say it as "more than a hundred thousand", never as "the number of concepts".

## 2. Hadi's ladder against what the video does today
| Rung (Hadi) | Where it is today | State | Gap / redundancy |
|---|---|---|---|
| 1. Local spaces: kinds inside a family (sport/transport, home/patrol) | B057–B061 (purpose regroup), B073–B075 (patrol/sport/transport steps), B066–B077 (house local map) | Partly said | Narration never says the rule in plain words: *inside a family, small directions sort its members into kinds*. B060 says "similar directions now mean similar uses", which is the closest line. Boat-family kinds are scattered across B060, B061 and B075. |
| 2. Concept space: shared direction = boatness; boat→houseboat step = house | B051–B056 (boatness), B062–B065 (house) | Strong | B079 names "concept space" **after** both concepts are found (Doc #25), which is good. B071–B072 (pull back) and B100–B101 (return to map) restate it. |
| 3. NEW: concept sphere, families of concepts seen from far away | B078–B082 (properties have directions; "room for many more"; learned from text; families: nature / made / describing / what people do) | **Missing as a picture** | B081–B082 already say families exist, but the visual is a flat chart with unreadable word lists (CHATGPT_MATCH #2) and a 6 s static hold (B082). There is no sense of scale. This is exactly where Hadi's missing middle step belongs. |
| 4. Language space | B083–B086 (boat→barco, 12-language atlas) | Weak visual (Hadi; CHATGPT_MATCH B083/B085/B086: near-empty frame, thin rays, 12 identical fans, "why twelve" #29) | Separate job P007. The sphere gives it a better entry: the same globe, seen in another language, keeps the same layout of directions. |
| 5. Back to concept space, renamed TOKEN space; boat + ness, a definition, a sentence, any prompt = directions added | B087–B099 (tokens at B090, text calculator at B094, sentence→book at B095–B099) | Tokens appear without renaming the space | Nothing says "the space we came back to is where tokens live". The "prompt is a direction" idea is implied by B094 ("change what goes in…") but never said. |

**Hadi's question: is there a step between the arrow tips (concepts) and language?** Yes. The tips of all the concept arrows, seen together, form families of concepts that themselves point in shared directions. That is rung 3. Without it, the video goes from two concepts (boatness, house) plus a short list straight to "different languages". With it, the viewer first sees that *English itself* is one huge arrangement of directions. Only then does "other languages share the arrangement" (rung 4) make sense.

**Why a sphere is honest, not just pretty.** If we care only about where an arrow points and ignore its length, every arrow can be shrunk to the same length, and its tip lands on a ball around the origin. That ball *is* the set of all directions. Models compare meanings mostly by direction (cosine similarity), so a globe of tips is a fair picture. The caveats are said once: the real ball has 12,288 directions, not 3 (B104), and the globe is a view from far away. One line covers it: *"If we only care where each arrow points, every tip sits on a ball around the starting point."*

## 3. Placement: Hadi's choice, with my recommendation
| | **After B065 (house cluster)** | **After B081/B082 (families of concepts)** |
|---|---|---|
| What the viewer knows by then | boatness, house, purpose groups | boatness, house, patrol/sport/transport, materials, "concept space" named (B079), "learned from text" (B080) |
| Fit | Interrupts the house local map (B066–B077) halfway. The sphere would show families before the video has said what a family is. | B081–B082 already say "families". The sphere *becomes* their picture, replacing the weakest flat chart and the 6 s static hold. |
| Hand-off | Has to come back down into the house map afterwards: two pull-backs (sphere, then B071) | Flows straight into language: "Would a different word find the same place on this globe?" (B083) |
| Runtime | +35–45 s | +15–25 s net (replaces most of B079–B082, 29.5 s) |

**Recommendation: after B080, carrying B081–B082** (the "after B081" option, using B079–B082's time). Reasons: it reuses lines that already say "families", fixes two listed defects (unreadable B081 word lists, B082 static hold), needs one pull-back instead of two, and makes the language step a question about the globe.

## 4. Two sphere sequences (sketches, target times are scene-clock targets, not measurements)
**S1 "Satellite": recommended, ≈ 45 s, replaces B079–B082 (29.5 s), net ≈ +15 s**
| # | Target | Picture | Sample narration (draft; plan/wording decided later, takes for Hadi's ear) |
|---|---|---|---|
| 1 | 6 s | Pull back from the house view (B077). Boatness, house, patrol and the materials shrink into a small fan. | (existing B079) "This is our concept space… room for many more." |
| 2 | 7 s | Every tip slides out to the same length. The fan's tips settle onto a faint wireframe ball. | NEW: "If we only care where each arrow points, every tip can sit on a ball around the starting point." |
| 3 | 8 s | Camera rises to a slow satellite orbit (≈ 6°/s, eased in). Tens of thousands of faint dots fade in over the surface, dense but calm, with no labels. | NEW: "English has more than a hundred thousand groups of meaning. A language model learns a direction for each, from patterns in text." (merges B080) |
| 4 | 9 s | One region brightens and lifts slightly. Its local map opens as a small inset: nature, then wood and stone under it. It settles back. | (existing B081, first half) "Wood and stone come from nature." |
| 5 | 8 s | Orbit continues. "Things people make" lifts, with house and boat inside it as sub-groups, and our boatness arrow lands there. Settles. | (B081, second half) "We make houses and bricks… and boats." |
| 6 | 7 s | "Things people do" lifts: patrol, sport, transport. Then wide view: three families lit at once, each a patch of shared direction. | (existing B082) "Patrol, sport, and transport cluster together… something people do." + NEW tail: "Families share directions too." |
| → | | Hand-off: globe keeps turning; B083 asks whether a different word finds the same place. | B083 unchanged |

Calm rules (STANDARDS motion section): never more than one cluster raised at a time; raise/settle with the decelerate/accelerate easings at 0.8–1.0 s; at most 3 labels on screen; labels are IMG-T plaques at ≥ 34 px cap as rendered (TOOL-3DLINE R20); dots ≤ 40 % opacity; no camera move faster than the 6 px/frame no-blur cap.

**S2 "Glimpse", ≈ 22 s, the shortest version.** Only S1 steps 2, 3 and 6: the tips settle on the ball, a satellite turn with one family lit, then the hand-off. B081's nature/made line stays on the flat chart. Use it if runtime is tight (for example, if ending option A is chosen).

## 5. Rungs 1 and 5: narration additions (for the stretch plans to decide, wording standard)
- **Rung 1 (local spaces):** one sentence at B061 or B075. Draft: *"Inside the boat family, smaller directions sort boats into kinds."* Optionally echoed at B076 for houses ("…and homes into kinds"). +3–4 s.
- **Rung 5 (token space rename):** at the return from the language map (B086→B087). Draft: *"Back in our space, a language model doesn't see ideas or languages. It sees pieces of text called tokens, so let's call this token space."* This absorbs B090's first sentence. Net ≈ +3 s. Honesty: the model's input space is token embeddings, and the concept directions emerge from them. That fits the line.
- **"Prompt is a direction" (Hadi's choice):** one line after B094 or after B099. Draft: *"Every phrase, every instruction, every prompt you type becomes a direction like this."* +4 s.
  - **Recommendation: plant it in this video, pay it off in the next.** Say it once here as "adding directions". Then Attention (next unit or video) reveals the honest part: the words are not added equally, and the weights are attention. That matches ending option B's hand-off ("every word got an equal say; should it?"). Landing it fully here would need the weighting idea now, and that would claim plain addition is how models combine words.

## 6. Cost: assets, generic player capabilities, voice, runtime
- **Generic player (amend TOOL-3DLINE, plan v1 → add R21–R23):**
  - R21: a sphere primitive (lat/long wireframe and a deterministic point cloud from a seeded JSON list, back-side depth fade);
  - R22: orbit camera on a sphere (az/el/dist tracks) — R1 already has the orbit form, check it reaches;
  - R23: radial "lift" of a point group plus an anchored inset plane (R9 + R11).
  - No WebGL is needed: the point count is capped at about 3–5k for the 1.5-CPU render budget.
- **Assets:**
  - point-cloud layout as JSON data (positions grouped by family; WordNet top-level groups can seed which families exist, with no claim of real embedding positions);
  - 6–8 label plaques (IMG-T): nature, things people make, things people do, describing words, boat, house, wood, stone;
  - wireframe and glass material per the MATERIAL rule (the inside-the-computer stage = wire diagrams).
  - Nothing has to come from ChatGPT except voice.
- **Voice (cloned, via HQ.json to ChatGPT):** S1 needs 3 new lines (steps 2, 3, 6-tail) plus a reworded B081 second half. The rungs 1/5 and prompt lines need 3 more. Total 6–7 takes.
- **Runtime:** S1 +15 s, rung 1 +4 s, token rename +3 s, prompt line +4 s = **≈ +26 s**. Ending option B (−30 s versus today) offsets it fully, and option A does not. With option A, use S2.
- **Ending options:** B fits best: token space → calculator → "equal say?" → Attention. C's lantern line is unaffected. A keeps the long chapter→book list, so the total grows.

## 7. Observations ready for PLAN jobs (each with an effectiveness measure)
| # | Proposed PLAN job | Waits for Hadi? | Before → after measure |
|---|---|---|---|
| 1 | **PLN concept sphere S1 (or S2)** in b076-080 / b081-085 fragments | **Yes: placement (§3)** | B081 word lists readable at 412 px (cap ≥ 34 px rendered: today ~5–9 px → pass); longest static hold B079–B083 (today 6 s at B082 → ≤ 3 s); "families" shown as lit regions (0 → 3) |
| 2 | **TOOL-3DLINE amendment R21–R23** (generic, its own PLAN→EXECUTE→VERIFY) | No (generic tooling; build only once #1 is chosen) | sphere renders deterministic (identity md5 equal 2/2); orbit peak ≤ 6 px/frame |
| 3 | **Rung 1 narration line** at B061/B075 (+ voice take request) | No (wording is a standard choice; take goes to Hadi's ear) | local-kinds rule stated explicitly (0 → 1 line); B075 6 s static (CHATGPT_MATCH) covered |
| 4 | **Token-space rename** at B086→B087 | Folded into ending decision (U07 is leading edge) | "token space" named before the first token appears (no → yes) |
| 5 | **Prompt-as-direction line** | **Yes: this video or next (§5)** | — |
| 6 | **Voice request draft** for all approved lines (HQ.json, not posted) | after 1, 4, 5 | takes delivered and placed |

## 8. Blind-spot check
- No frames were rendered or watched for this job. The B049–B107 visuals were judged from scene visual notes, CHATGPT_MATCH contact sheets (3 frames per beat) and Hadi's own words. Motion, pops and sync were not checked here.
- Audio not listened to. Durations come from scene beat times, not voice measurements.
- The 117,659 figure is from WordNet 3.0 (2006), seen in many secondary sources and the OMW table. The Princeton page itself was not opened.
- Point-count and render-cost limits are estimates from the TOOL-3DLINE plan and DISPATCH load notes. No sphere was prototyped.
- Language-space visuals (rung 4) were left to P007. This doc only notes that the sphere gives P007 a stronger entry.
