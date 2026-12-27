# U4-COMPARE-GATE-AUDIO: evidence

Every number below is printed by `python3 work/U4-COMPARE-GATE-AUDIO/evidence.py` (log `work/U4-COMPARE-GATE-AUDIO/evidence.log`), run from PROJ.

## Compare: unit4-build/compare_gen_u4.py
- Port of compare_gen_u3.py, made reproducibly by `port_compare.py`. Reference = unit4-build/dump/v3; spec = unit4-build/spec (`--spec`).
- Spec files and sdna are loaded inside the input guard, so a missing or malformed file FAILs by name. Boat built names are derived from the reference sdna parentage, not typed in.
- New check: a presence value other than 0 or 1 FAILs by name (`presence-unreadable`). v3 writes 255 for the 6 '#2' keys from f1865, and the old drawn mask had silently treated those as hidden.
- U3 equivalence: the port, run on Unit 3's own inputs, gives the same verdict, fails and judged counts as compare_gen_u3.py. Log: `equiv_u3.log`, which ends EQUIV PASS.
- Selftest `known_bads_compare_u4.py` (log `known_bads_compare_u4.log`): see the SUMMARY line and the per-probe list in evidence.log.
  - Honest v3-vs-v3 slices PASS (c01, c01+c02, c02).
  - The full 1962-frame range fails closed on the unreadable f1865+ frames only.
  - Every planted known-bad FAILs by name.

## Gate: unit4-build/gate_u4_gen.py --selftest
- Log `gate_u4_selftest.log` ends SELFTEST PASS (see evidence.log for the count).
- ZAX row: the Z axis is allowed from its intro frame (from the spec's z_axis_from, otherwise the v3 first drawn 'Spindle | inlay'). An early Z, a missing Z, or a Z when the spec says z_axis false each FAIL.
- The live spec is refused by name until U4-SPEC-FILL replaces its TODO values.

## Audio: unit4-build/build_u4_audio.py
- 1962 basis: u4-gen.wav PASS. Voice is the reviewed v2 voice, and the whole takes are placed by kit build_unit_audio.
- Music: one continuous run from in-point 8574735, which is seamless with the Unit 3 run end. The bed equals the clean-music u4 bed and the formula.
- The shutter is its own effect at the shipped v2 offset.
- Known-bads are all caught.
- Retimed (GEN edit list from sound.json pauses, `retime/sound-gen-edits.json`): u4-gen-retimed.wav PASS.
  - Only silent voice frames are cut; evidence.log prints the cut spans.
  - The bed is the same run from the same in-point, cut at the new length.
- Retime known-bads: dropping frames with speech is REFUSED (`audio-kb-word-cut.log`, `audio-kb-shutter-cut.log`).
- Joined: Units 1–3 unfaded plus Unit 4, full and C1 preview, on both bases. The C1 preview carries the music-stem-only tail fade (the U3 method). Lengths are in evidence.log.

## Draft chunks: draft/u4/chunks.json
- Uses the retimed draft basis. The 1962-basis compare ranges are in the table note. draft_core.validate_chunks returns OK (`chunks-validate.log`).

## Limits
- The compare selftest uses a fixture spec (empty declarations), because the live spec is still a skeleton.
- G11 has not been run on real blend geometry; that happens on the GEN-C1 dump with `--blend`.
- The compare pin draft/u4/compare.json is left to GEN-C1.
- The shutter-cut refusal is reached in data only via the voice guard: the voice is speaking for the whole shutter span, so the shutter-only branch is unexercised on real data.
