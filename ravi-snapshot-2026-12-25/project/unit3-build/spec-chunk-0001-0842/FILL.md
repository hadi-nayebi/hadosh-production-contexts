# Unit 3 spec skeleton — how to fill after U3-DUMP (U3-SPEC-SKELETON, Dec 25 2026)

- 16 JSON files, same layer files as unit2-build/spec (u2-hide-render -> u3-hide-render; compare-intended-fac/fades18
  are produced at fill time inside fades.json `groups`), plus 3 new layers from FIX-PATTERNS: arrows, leaders, boats_map.
- Every dump-dependent value is `"TODO_DUMP:<where to read it>"`. Full list with sources: `TODO-FILL.tsv` (129 rows; was 111 in round 1).
- Fill = replace each row from `unit3-build/dump/dump-v6.json` / `keys-v6.json` (Unit 2 dump names), then delete the row
  from TODO-FILL.tsv. `python3 check_skeleton.py` checks the markers set-equal the manifest both ways, so a field
  forgotten or silently literal-guessed fails by name. When the manifest is empty the spec is filled.
- Never fill from inventory frames: they are pre-retime (to 4145); the delivered v6 is 4,084 frames.
- `intended-differences.json`: the 7 FIX-PATTERNS ids (axis-head-size-lift, boat-head-lift, tether-live-anchor,
  thread-shadows-off, map-true-xy, print-world, arrow-world-size), each with pattern, span (TODO), proof, known_bad,
  compare "judged, never exempted".
- kit/build_unit.py has no arrows/leaders/boats_map layer yet: U3-KIT-STAGING code (unit3-build/kit-staging/) merges
  into kit/ after the Unit 2 render frees the slot. Run kit/dryrun_build.py on the filled spec before any Blender admission.
- Regenerate the skeleton: `python3 make_skeleton.py` (overwrites the JSON files — only before the fill starts).

## U3-SPEC-SKELETON-2 additions (Dec 25 2026)
- Consumer coverage: `consumers.py` AST-scans kit/build_unit.py (+ kit modules it passes spec values to, staged kit-staging plan_arrow / validate_leader_spec, kit/audio.build_unit_audio) for every field the builder reads. `check_skeleton.py` requires each read to be TODO_DUMP, a literal frozen in `CONSUMED-PINS.json` (value + source: Unit 2 same value, or a named Unit 3 reason), or absent where read optionally / named in DECLARED_ABSENT.
- During the fill: after replacing TODOs, any new consumed literal must be pinned: run `python3 check_skeleton.py --freeze` only after review of the filled values (freeze refuses a value that differs from Unit 2 without a PIN_REASONS entry). Never freeze to silence a failure.
- TODO manifest (TODO-FILL.tsv, 129 rows) is keyed by path AND fill source.
- Library/file paths in the spec must exist; only unit3-build/assets/u3_props.blend may be missing (by name) until U3-ASSETS. Workshop set = kit/workshop_set.blend.
- render.json fps/resolution/percent/view_transform/motion_blur must equal kit/render_preset.PRESET.
- arrows.history_axis records are exactly plan_arrow's SPEC_KEYS; placement start/end moved to history_axis_placement. Leaders items are leader records only (more_items = TODO list to expand); radius 0.005 numeric.
- assets.desk_words is required by check_expect.desk_words_plan (TODO: Unit 2 'omit' block if v6 never shows desk words).
- Reference is v6 (REV-U3-SPEC-SKELETON).

## Audio (U3-SPEC-SKELETON-3, Dec 25 2026)
- Music = `clean-music/units/u3-clean-bed.wav` (clean-music/PLAN.md Files): one continuous run, exactly unit length (6,534,400 samples = 4,084 frames), no shutter inside; `score_offset` 0. Never the old `unit1-final/work/snd/03/u3-score.wav` (shutter baked in) or `clean-music/u3-clean-part.wav` (mid-unit splice); check_skeleton refuses both by name.
- Shutter = `clean-music/units/shutter-x0346.wav` (Cut 13 level baked) as the one entry of `mix.shutter` (kit/audio `effects`), offset filled from the v6 B033 flash.
- Audio parameters (U3-SPEC-SKELETON-4): every `kit/audio.build_unit_audio` parameter has one disposition in `consumers.AUDIO_DISPOSITION`, set-equal with `inspect.signature`. `mix.pauses` stays `[]` (v6 takes are already retimed; never copy Unit 2's `pauses=PAUSES`). Never add `mix.gain_env`/`env_unit` (the clean bed has its ducking built in) or `mix.out_wav` (output). Any other mix key is refused.
- `mix.frames` fill must equal the bed length. If the v6 frame_end differs from 4,084, update `clean-music/logs/plan.json` units.3 and rerun `clean-music/build_units.py 3`; never trim or pad the bed.
