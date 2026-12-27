# Section Zero · Unit 1 vs Unit 2: how each unit is built

Read-only audit, Dec 23, 2026, about 00:20–00:45 EST. Hadi asked whether Unit 1 and Unit 2 are made the same way, so every unit inherits the same video-agnostic principles instead of inventing its own.

Compared: Unit 1 FINAL (`unit1-final/Atelier-Ravi-FINAL.blend`, v4/v5 scripts), Cut 13 Unit 1 (`work/cut13/unit-01/`), Cut 13 Unit 2 (`work/cut13/opening/Picture-02.blend` + `opening/*.py`), and Unit 2 Ravi v1 (`unit2-ravi-v1/`). Blender 4.3.2 headless dumps are in `consistency/dumps/`; a still comparison is `consistency/u1-vs-u2-frames.jpg`. No files were changed, and nothing was rendered except four still frames taken from the existing MP4s.

## Verdict: **partly consistent**

**What's shared (good):**
- Unit 2's picture file is built by opening Unit 1's `Atelier.blend` and freezing it at frame 1291 (`opening/stage.py: workshop()`). The set, lights, camera, materials and fonts are literally Unit 1's.
- Identical helper library: `unit-01/studio.py` and `opening/studio.py` are byte-identical.
- Identical scene settings: Cycles CPU, 3 samples, no denoiser, 0 bounces, Standard view transform, Look None, 1280×720 at 30 fps, 35 mm camera, no depth of field, no motion blur, one sun light ("Window wash"), the same 4 font families with licenses packed, and baked LINEAR camera keys.
- Ravi's motion fixes use the same grow curve in both units: a 3% dot growing to full size at the apex with a quadratic ease-out. Both use 16-frame flights. Both move voice only for pauses (one untouched music run per unit). Loudness matches: Unit 1 −14.5 LUFS / −2.1 dBFS, Unit 2 −14.6 LUFS / −1.8 dBFS.

**What's not:** Unit 1 and Unit 2 were built in two different ChatGPT eras with two different renderers, two label systems and two exit styles. Ravi's arcs were coded twice, with different settings. Several of these differences are visible.

## Differences

| # | Area | Unit 1 | Unit 2 | Visible? | Severity | Fix |
|---|---|---|---|---|---|---|
| 1 | **Renderer** | Full Cycles render of every frame (`renderer: workshop`) | `renderer: tabletop`: a custom C++ CPU rasterizer (`opening/fast/raster.cpp`) draws flat-shaded meshes and a projected contact shadow, 4 samples per pixel, over Cycles plates of the empty room. The fast/README says shadows, edges and noise "can differ" between the two paths. | Yes, subtly (shading, shadow softness, edge antialiasing on labels) | **High for consistency** | Decide one look. Either (a) keep the fast path for tray shots but make it the documented standard for all tray units, matched against a Cycles reference frame, or (b) render tray actors in Cycles too, which is slower. Add a "look-match" QA check: one frame rendered both ways, compared by pixel difference. |
| 2 | **Label system** | Big 3D cast display words (WORDS, NUMBERS, ENGLISH, 1, 2, 3…), all caps, tilted 64°, with enamel, brass lip and side layers. WORDS and "1, 2, 3…" use a 2-layer build (`choreography.block`); NUMBERS and ENGLISH use a 3-layer build (`lettering.casting`). So Unit 1 itself has two builders. | Flat ceramic plaques and enamel pills (`motifs.tile` / `pill`), lowercase Lora, Oswald numerals, 1.5–2 mm extrude | Yes | Medium: partly legitimate (title words vs data labels) | Write two named label roles in a kit: **Title word** (3D cast, caps) and **Data tag** (plaque or pill, lowercase). Pick one builder per role (merge `block` and `casting`). Keep one font per role: Title = Fraunces/Oswald, Tag = Lora, Number = Oswald. |
| 3 | **Bounce on landing** | Every flying word lands with 3 shrinking rebounds (`hop_count`, `gravity_per_frame`, `contact_frames` on 5 objects) | Cards fly in on Ravi's arc but land **dead, with no rebounds**. Unit 2 has no hop properties of its own; the "4" counter has a scale "tap" pulse, not a hop. | **Yes**, and Hadi explicitly likes the bounce | **High** | Add the Unit 1 landing (3 decaying hops, same gravity) to every flying label in Unit 2. Do it in the same render pass as the next Unit 2 change. |
| 4 | **Arc settings (Ravi's code)** | `apply_v5.ballistic`: arc in world space, gravity derived from the label's own rebound gravity (about ×2), apex at least **80 px** above launch on screen | `apply_u2v1.fly`: arc designed in screen space, apex only **25 px** above launch for cards (40–50 px for the counter and era ticket) | Yes: Unit 2 arcs read flatter | Medium | Partly caused by the overhead camera (height reads as size, not as screen rise). Write one shared `arc()` function with one rule in screen terms, e.g. "apex ≥ 60 px above launch, or ≥ 8% of the flight's screen length". Use it in every unit. |
| 5 | **Exits / disappearing** | Objects leave by scaling down into their base (`withdraw`, `off`). Unit 1 has no fades at all. | Groups leave by **alpha dissolve**, a photographic crossfade using a second view layer and the compositor (`motifs.fade`, `dissolve.py`; 594 objects carry `dissolves`) | Yes | Medium (style choice) | Hadi's call: one exit grammar for the film, or "shrink for single props, dissolve for whole-tray scene changes". Write the choice down as a rule. |
| 6 | **Workshop inherited by copy, not link** | Source of the set | Unit 2 contains a **frozen duplicate** of the whole Unit 1 set (about 650 meshes). Animation is wiped at frame 1291. No Blender library links. | Not by itself | **High risk for the pipeline** | Any later change to the set (the persistent LANGUAGE MODELS sign, the removed window pulse, a colour fix) must be copied by hand into every later unit, and it drifts otherwise. Move the set into one `Workshop-Set.blend` and **link** it into each unit, or keep a single `sync_set.py` that re-copies it plus a check that compares object transforms and materials. |
| 7 | **How time is written** | Keys authored in **seconds** (`studio.frame(t)`) from `cues.py` TAKES, then shifted by `apply_lead` | Keys authored in **local frames** typed into each lesson script (`revision.py`); cue JSON in `sound/u2.json` | No | Pipeline | Use one timing source per unit: a Words.csv plus a cue table, and keys referenced by word ID. Then pause edits are a remap and not hand-editing. (Ravi's pause tools already remap keys in both units, but in two separate implementations.) |
| 8 | **Audio assembly** | Music and takes packed inside the Unit 1 FINAL .blend (one "Music (one continuous score, volume only)" strip + 9 takes) | Picture .blend has **no sound**. Audio is built outside Blender by `build_audio_u2v1.py` (numpy), as in Cut 13, where `mix.py` makes a separate master | No | Pipeline | Pick one: an audio WAV built by one shared `build_unit_audio.py` (score offset, gain, takes, pauses), and packed into the master the same way for every unit. |
| 9 | **Build pipeline layout** | `unit-01/` (and a duplicate copy at `opening/workshop/`), its own build, render and verify scripts | `opening/` shared by Units 2–4 (`build.py UNIT=n`). Units 5 and 6 have a third layout (`unit-05/export.py`). `production.json` lists three renderers: workshop, tabletop, export. | No | Pipeline | Long term: one `kit/` package (below) plus one folder per unit with the same file names. Don't refactor the locked units; apply this from Unit 7 on, and to any unit that gets rebuilt. |
| 10 | **QA set** | v5/FINAL QA: spelling, ±1-frame word sync, safe areas, label collision, text size, contrast, flicker, black frames, loudness, clicks, handoff | Unit 2 v1 QA: black frames, luma jumps, flicker, unchanged-frame match, static holds, stitch seams. **Missing:** spelling, sync count, safe areas, contrast, text size, loudness (measured here: −14.6 LUFS, fine) | No, but gaps can hide visible issues | Medium | One `qa_unit.py` that runs the same checklist on every unit and writes the same report. |
| 11 | **Encode** | 1.90 Mb/s video, AAC 256 kb/s | 0.59 Mb/s video, AAC 192 kb/s | Barely (Unit 2 is mostly a static tray) | Low | One encode preset: CRF 15, `yuv420p`, AAC 256 kb/s, `+faststart`. |
| 12 | **Built-in font** | 38 text objects (dictionary cover "DICTIONARY", "E N G L I S H", keyboard keycaps) use Blender's built-in Bfont, not a packed project font | Same objects (inherited) | Small (cover lettering) | Low | Swap them to DM Mono / Oswald in the set file once. Every unit then inherits the fix. |
| 13 | **Pre-existing naming** | `B00n \| Name` parents, `Material \| part` meshes | Same pattern, plus `Clear plate \| …` duplicates for the dissolve layer and `lesson` / `background` properties | No | Low | Fine. Write the convention into the kit. |

What matched exactly and needs no fix: resolution, fps, colour management, sampling, lens, sun light, fonts packed, grow-from-dot math, 16-frame flight length, the voice-only pause rule, one untouched music run per unit, loudness target, and the seamless audio seam between Unit 1 and Unit 2 (measured step 0.0).

## Legitimate per-unit differences (keep)
- Camera framing: Unit 1 is a wide room shot; Unit 2 is overhead on the tray. The LANGUAGE MODELS sign is only in frame during Unit 2's first ~59-frame push.
- Props and lesson content: number line, plaques, boats, counter.
- Where things launch from: the open dictionary in Unit 1, the closed dictionary's page edge in Unit 2 (it closed at the end of Unit 1), the printed "4" for the counter.
- Score file: each unit has its own continuous score under the current rule, until whole-film music replaces it.

## Proposed "Section Zero production kit"

One folder, `section-zero/blender/kit/`, that every unit imports. Nothing in the locked units gets refactored; the kit applies from now on and to any unit we touch.

1. **`style.py`: constants.** Palette hex values (INK, TEAL, HONEY, PAPER, the boat palette…), font per role, cap heights, minimum on-screen text size (24 px), minimum contrast (3:1 large text), safe area.
2. **`render_preset.py`.** Cycles CPU, 3 samples, Standard view, filter 1.15, 1280×720 at 30 fps, no DOF, no motion blur. It also defines which shots may use the fast tray path, plus the look-match test.
3. **`labels.py`.** `title_word()` (one cast builder), `data_tag()` (plaque or pill), `numeral()`.
4. **`motion.py`: Hadi's motion grammar as functions.**
   - `launch_from(source)`: sensible physical origin.
   - `arc(obj, origin, land_frame, frames=16, min_rise_px=…)`: true ballistic flight.
   - `grow_from_dot(dot=0.03, ease='quad-out', full_at='apex')`.
   - `land_with_bounces(hops=3, decay=…)`: the Unit 1 rebounds.
   - `exit_shrink()` / `exit_dissolve()`: whichever exit Hadi picks.
   - Each function writes its own checks (gravity constant, apex rise, scale ≤ 1, landing on the word frame).
5. **`timing.py`.** Words.csv → word-ID cues, `remap_pauses()` that moves voice takes and picture keys together, and the researched pause table (question ≈ 1.6 s, sentence 0.7–0.95 s, idea or section 1.1–1.5 s).
6. **`audio.py`: `build_unit_audio()`.** One continuous score run, volume only, voice takes placed whole, a 10 ms end fade only where the unit cuts the score, the loudness target, and packing into the master.
7. **`set/Workshop-Set.blend` linked into every workshop unit**, with the persistent LANGUAGE MODELS sign, plus `check_set.py`, which proves each unit's copy or link matches.
8. **`qa_unit.py` + `encode.py`.** The same QA checklist and report for every unit, and one encode preset.

The custom skill `section_zero_unit_upgrade` should point to this kit, so the next unit imports the functions instead of copying `apply_v5.py` or `apply_u2v1.py`.

## Suggested order
1. Now, small: give Unit 2 v1 the Unit 1 landing bounces and the shared arc rise rule. These are the visible gaps. Batch them into one render pass with any other Unit 2 notes from Hadi.
2. Ask Hadi two style questions: the exit grammar (shrink vs dissolve), and whether the tray renderer's look is acceptable or should match Cycles.
3. Build `kit/` (motion, timing, audio, qa, encode) from Ravi's existing v5/v1 code. This is code-only, with no re-renders.
4. Move the workshop set to a linked file before Unit 7. This is what keeps the persistent sign and other set fixes from drifting.
