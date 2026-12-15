# JSON structure: nested vs files vs flat-with-pointers (PROPOSAL, Hadi 2026-12-15 01:04)

Agreed by all options: video.json = ordered list of pointers to unit files (+ video-wide defaults).
The player knows how to play a unit file, so a video with one unit just plays that unit.
Each unit file is self-contained, so all its parts can be compared with each other.
Shared unit fields (music bed if per-unit, palette, camera defaults, carry in/out) live at unit level and apply to all scenes; video-level values are defaults a unit may override.

| | A. Nested, one unit file | B. Nested, scene files | C. One unit file, flat: scenes[] + beats[], beat.scene_id |
|---|---|---|---|
| Shape | unit{scenes:[{beats:[…]}]} | unit → scene-NN.json → beats inside | unit{scenes:[…], beats:[…ordered]} |
| PDF splits the default void scene | beats MOVE between arrays (structural) | beats MOVE between files; 2+ files change, identity breaks | only scene_id values change (a fill) |
| Beat order / audio chain (beat starts at previous end + pause) | split across scene arrays; crosses containers at every scene edge | crosses files: anchors leave the compartment | one ordered list, never crosses anything |
| Changing scene grouping later (A/B, re-cut) | migration | multi-file migration | value edit |
| Parallel jobs on one unit | same file, git conflicts | fewer conflicts | same file, git conflicts |
| Deterministic check | file + JSON path | file name alone | file + JSON path |
| Human reading | reads like the story | many small files | flat; a tool prints the nested view |

Recommendation: C. Store flat inside one unit file; show nested.
- History: 64% of compartment migrations failed first time. A and B turn every scene change into a migration; C turns it into a value change.
- Audio is the only stored time; beats chain in order across scene edges. Only C keeps that chain in one list.
- Scenes are a visual lens over the beats, not their owner (unit = story, beat = audio, scene = visual).
- Check: each beat has exactly one scene_id; a unit's scene_ids form contiguous ranges, no gaps.
- Human view: a script prints unit → scene → beats so the tree is readable, while storage stays flat.
- Conflict con: handled by the single staging writer (jobs serialise per unit); split beats into per-beat files only if conflicts are measured as a problem — never scene files.

## Deterministic job check (Hadi 01:04)
Type file leaves these empty; the instance fills them when the job is created:
  target_files: [system/scenes/section-zero/unit-07.json]
  target_paths: [/beats/B068/visual/2]        # JSON pointer(s) the job may change
  may_create_paths: []                         # for CREATE jobs only
A commit checker refuses the job's commit if: a listed file is not in the commit, an unlisted file is,
or the JSON diff touches any path outside target_paths/may_create_paths. FILL/LINK jobs may never
add or remove keys (shape check); CREATE jobs may only add under may_create_paths.
