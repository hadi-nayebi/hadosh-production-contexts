# A/B regions — A/B played inside the film (generic player feature)

Source: Hadi 2026-12-19 23:08 + 23:11 EST (verbatim in the jobs branch `_hadi_feedback/HADI-AB-IN-PLAYER-UX-20261219-2308.md`).
An A/B is never a separate link. It lives in the main film; the viewer picks the version while watching.

## What the viewer sees
1. 5 s before a region starts, three circles appear in the bottom-right corner of the picture:
   a countdown (5 4 3 2 1), **A** and **B**. The version that will play is filled.
2. No tap = **A** (the main film). Tapping **B** (or back to **A**) before the region picks the version.
3. The region plays in the chosen version. The circles are hidden while it plays.
4. When the region ends, the circles come back for 5 s with a new countdown. Tapping the version that did
   **not** play jumps back to 5 s before the region and plays it. No tap (or tapping the one just watched) = the
   film continues.
5. A region that starts less than 5 s into the film (e.g. at film 0) has no lead-in: its countdown runs over the
   film's first 5 s, visible from the first frame (also while paused there); a pick switches the version at once.
6. A region that ends where the film ends (live `playUntil`) gets its after-countdown while the last frame holds.
   Keys: `a` / `b` during a countdown. Touch targets are at least 44 px.

## Region size (Hadi 23:11)
- **kind "scene"** — the smallest and default region: one whole scene. A change to one beat is packaged as its whole scene.
- **kind "unit"** — only when the change truly spans several scenes: the whole unit is the region (`why_unit` says which scenes).
- Default: keep each A/B inside one scene, improving every scene individually.

## Data (root scene `ab_regions`, one file per A/B under `scenes/section-zero/ab/`)
Root: `"ab_regions": [{"$include": "section-zero/ab/<ab-id>.json#/regions"}, ...]`
```json
{"regions": [{
  "id": "AB-U2-1", "kind": "unit", "unit": "U2", "scenes": ["U2-S1", "..."], "why_unit": "...",
  "from": "B010", "to": "B021", "lead_s": 5, "title": "...",
  "b": {"assets": {"<new asset id>": {"src": "assets/...png", "sha256": "..."}},
        "nodes": {"<existing node id>": {"asset": "<new asset id>"}}}
}]}
```
- `from`/`to` are beat ids; film times are derived from the beats (never stored), so audio swaps re-time regions.
- **A = the main film, untouched.** B = field overrides on existing nodes (any field except `id`/`time`) plus new assets.
  Asset `src` is relative to the ROOT scene file.
- The player (`MuseScene.applyAB`, run inside `resolveIncludes`) clones each overridden node right after itself as
  `<id>~ab-<region>` (same z-order) and tags original/clone A/B; `Scene.build` draws a tagged node only while the region
  plays that side. Default playback therefore renders the main film pixel for pixel.
- Refused at load: `ab_regions` not an array, unknown kind, kind unit without `unit`, missing from/to, `lead_s` <= 0,
  empty `b.nodes`, a B node id not in the film, one node in two regions, a B override of `id`/`time`/`children`/`clock`
  (A and B share timing and structure), a B asset id that already exists with different content.
- API: `film.ab.regions` (with start/end), `film.ab.get(id)`, `film.ab.set(id, 'A'|'B')`; live shell:
  `museLive.ab.{regions, get, pick, state}`. UI lives in `live.js` (circles, countdown, jump).

## Player merge (2026-12-20)
player.js/live.js are the staging builds (scenes[] visual nodes, text nodes, in-node word anchors, `variants`)
plus ab_regions; audio.js is the live build (phone streaming) plus staging `setSpec`. Region start/end are
mapped to viewer time when variants shift the timeline; the circles stay above the variants circles.
Old beat-level `variants` groups are a different, older mechanism (VARIANTS.md): do not publish a root that
declares them unless Hadi has decided them — new A/Bs are ab_regions only.

## Selftest
`ab_selftest.py` (kept with the A/B rules: goal `hidden_files/video_build/ab/tools/ab_selftest.py` + `abtest.html` harness) on the live launcher flow: default A = main film
(stage pixels identical), countdown at −5 s, 3 circles bottom-right, B pick plays B (= the variant pixels, diff only
in the changed area), after-countdown at film end and mid-film, tap other = back to start −5 s, no tap continues,
phone landscape touch, schema guards.
