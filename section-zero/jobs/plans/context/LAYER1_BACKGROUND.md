# LAYER 1 — BACKGROUND (base scene per unit), Section Zero

Load first: plans/CONTEXT_HUB.md

Order (Hadi 2026-12-13 14:04 + 15:18): layer 0 = audio (live v97, whole film, unit compartments) → **layer 1 = the base
scene each unit sits in** → then visual elements one atomic job at a time (from the stamped unit PDFs). This file
decides layer 1 for every beat after B039. Timing is NOT tuned here (Hadi 15:18: timing is adjusted at the end;
20:00 is not a hard limit).

## Mechanism (generic, all in JSON)
- `tools/audio_layout.py --write` now also writes root cues `unit-NN.start` / `unit-NN.end` for every compartment.
- Each unit compartment `system/scenes/section-zero/unit-NN.json` gets `nodes.background` = one node (or one per
  range) with `time: ["unit-NN.start", "unit-NN.end"]` (cue names, never seconds), plus `units[0].background`.
- Root `root.children` gets `{"$include": "section-zero/unit-NN.json#/nodes/background"}` after the workshop world
  include (`b036-040.json#/nodes/film`), so the background is drawn over anything older.
- No player change: `image` node + `grade` + `opacity` track keyed on `[cue, offset]` are existing generic features.
- Beats keep `visual.layers: []` — elements are later jobs.

## Backgrounds available (reuse first)
| id | asset | source | look |
|---|---|---|---|
| computer void | `computer-void` = `assets/computer/void.png` sha256 afc5c7a8… | staging sz-next b046-050/b056-060/b061-065/b066-071/b072-075a/b076-080 (`assets` + nodes b056-void…b060-void); intake Computer-void-start.png inpainted at centre (B060.md A1) | near-black navy field, faint floor glow; same grade matrix as staging void nodes |
| workshop world 3D | space3d `b036` (`b036-world`, walls/window/wood table photo planes) | live b036-040.json `nodes/film` | the 3D workshop the film is in at B036–B039 |
| workshop room plate + table | `room` (assets/opening/muse/set/room.webp) + `table` (…/table.webp) | live root `held-opening` (B001 opening set) | the opening workshop set |

## Per unit
| Unit | Beats | Background | Source line | Status |
|---|---|---|---|---|
| 4 | B040–B048 | workshop world 3D (`b036-world`), held | unit-04 TRANSCRIPT_LOCKED: "Ends on camera step inside the computer"; B048 "Let's step inside the computer and look at our map another way." (closing hinge) — everything before it is in the workshop | already drawn live (b036-world time [248.5997, 1e9]); row LAYER-BG-U04 = bind its end to cue `unit-04.end` (+1.0 s overlap for the void fade) so it stops rendering under the computer units |
| 5 | B049–B056 | computer void | unit-05 B052 "In the workshop there was no room for it. In here, there is."; ARC-5 "inside computer" (HADI_ARC_20261211-1635.md row 5) | **BUILT** (this run) |
| 6 | B057–B065 + B059.1 | computer void | staging b056-060.style.md:6 "background = near-black void, no tray/room"; B060.md A1 asset.void_plate; ARC-8 back to local space (inside) | row |
| 7 | B066 … B079 (13 beats) | computer void | staging b066-071/b072-075a carry computer-void; house local map + pull back to the shared origin (unit-07 TRANSCRIPT_LOCKED visual column) is inside the computer | row |
| 8 | B079.1–B082.8 | computer void | unit-08 B079.6 "let's stay on the surface" — concept sphere is an element over the void; staging b076-080 carries computer-void | row |
| 9 | B083–B086.6 | computer void | unit-09 visual column: local spaces / language clusters / sentence pairs (all token-space elements); ARC language space inside the computer | row; PLAN decides: void for B086.5 "brief paper card" too (card = element over void), source unit-09 TRANSCRIPT_LOCKED B086.5 |
| 10 | B087–B094.1 | computer void | unit-10 visual column: English local space, ness highway, phantom origins (all inside token space); B088.7 "inside a language model, this concept space is a token space" | row |
| 11 | B095–B098.3 | computer void | unit-11 B095 "zoom out … to the whole exploded token space; map slides left" (token space stays the scene) | row |
| 12 | B099–B102.3 | computer void | unit-12 B099 "token space left"; ARC "stay inside → attention"; PLAN decides: B101 paper/link cards are elements over the void, source unit-12 B101 visual "callback on screen" | row |
| 13 | B103–B104.6 | computer void | unit-13 B103.3 "camera rises out to the concept sphere (Unit 8 look)"; ARC-20 prediction, "stay inside the computer" (MEMORY: "Stay inside computer for prediction") | row |
| 14 | B106–B107.4 | workshop room plate + table | unit-14 B106 "back at the workshop: WORDS and NUMBERS props from the opening"; B107.4 "the tray, small, glowing on the workshop table; end card" | row; PLAN decides: one workshop background for the whole unit — B106.3 token-space flash and B107–B107.3 paper/timeline/title/subscribe cards are elements over it (source: unit-14 visual column; "Unit 14 returns to workshop") |

## Rows (family LAYER-BG, tier T0 next to AUDIO)
Each row: target_file = that unit's compartment on the live branch; check = `nodes.background` present + root include +
`audio_layout.py --check` ok + validator 0 errors + one warm PNG frame inside the unit through `tools/render_slot.sh`
compared with this table (no review clips, no MP4); push live (Git Data API, non-force, ref fetched fresh, CHANGELOG
card, root byte-equal). Copy the Unit 5 recipe (unit-05.json `nodes.background`).

## Open (named, not blocking)
- B048 → B049 "camera step inside the computer" is a visual-element job; the 1.0 s void fade is its placeholder.
- Unit 13 → 14 return to the workshop transition: element job; layer 1 hard-switches at the unit boundary with the
  same 1.0 s fade.
