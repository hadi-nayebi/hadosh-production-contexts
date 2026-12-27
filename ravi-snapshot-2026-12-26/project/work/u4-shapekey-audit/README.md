# U4-SHAPEKEY-AUDIT (Dec 26, 2026)

Read-only census of every shape key in the Unit 4 dump: owner mesh,
value, animated flag, and the mute, slider range and
relative/absolute fields the task names, against the locked Unit 3
precedent.

## Known-bad first (`known-bad.log`, PASS)

Plants through classify()+judge() together, plants 29 bad 0: clean,
reference block, value at max, animated, declared wide range and
relative declared PASS; muted MUTED; NaN, inf, bool and string
value, inverted, half-recorded and NaN range, empty and whitespace
name, duplicate name, reference and relative not a block, mute
string, use_relative int and animated string NONFINITE; value above
and below the default range and outside a declared range FAIL-RANGE;
plural and lowercase owner kind, owner not in universe and empty
owner UNKNOWN-OWNER near-miss named. Reference locked Unit 3 source:
owners_with_shape_keys 7, blocks 38, anim_recorded 0, the same seven
owners with the same block names as Unit 4 (that dump records
names, count and anim only, no curval).

## Unit 4 result (`run.log`, `shapekeys.csv`, rerun diff-empty)

- Census: source 38 judged 38 named_unjudged 0 difference 0,
  verdicts PASS 38. Owner universe owners_source 1022,
  owners_with_shape_keys 7, owners_without 1015. Owner kinds
  MESH 1022, count_outside 0. Field synonym census
  claimed_shape_keys 2051, count_outside 0: no morph, key-block or
  blend-shape field spelling hides a second record shape.
- Extractor agreement: extractor_agree 7 extractor_disagree 0,
  owner_set_symmetric_difference 0. The dump, geometry and SDNA
  extractors agree on every owner, block name and order; geometry
  and SDNA also agree on key, reference, curval and animated.
- Values: reference_blocks 7, animated 0, value_zero 31,
  value_at_max 7, value_between 0. Every owner sits static at its
  last block: the turning leaves at their final curl, drawn 0 (the
  book leaves never draw in Unit 4), and the dictionary leaves
  pressed together, drawn 1962, the whole unit. No shape-key value
  is animated anywhere; the curl and press are baked end states,
  not motion.
- Unrecorded fields: mute_recorded 0, range_recorded 0,
  relative_recorded 0, use_relative_recorded 0. No extractor
  records mute, slider range, relative key or use_relative; block
  records carry name and curval only. The value range judged here
  is the Blender default, stated in the audit; a wider declared
  range in the source would be invisible in the dump.

## Decisions written into U4-GEN-INPUTS

1. GEN shape keys declared by owner and name with value and slider
   range; the GEN check re-proves zero MUTED, FAIL-RANGE,
   NONFINITE and UNKNOWN-OWNER reading mute, slider range,
   relative key and use_relative from the built scene, since the
   dump records none of them.
2. The seven owners and their block names carry as declared, or
   the end state is baked into the mesh and the keys dropped by
   name: animated 0 and value_between 0 mean no key moves, so a
   carried key set with no animation is dead state unless declared.
3. The turning leaves, drawn 0 in Unit 4, carry only where
   declared; the dictionary leaves, drawn 1962 pressed together,
   declare the pressed end state or the value that produces it.
4. Relative or absolute evaluation is declared per owner in GEN;
   an absolute key set needs its eval time declared, which no
   dump field records.

## Named limits

Mute, slider range, relative key, use_relative and eval time are
judged on plants only; live records carry none of them, so a muted
or wide-range source key cannot be seen from the dump. Curval is
the stored end state, not a per-frame value; animated 0 is the
extractors' animated list plus dump anim, and no key-block fcurve
path exists in the dump. The Unit 3 reference has no curval, so
value agreement with the locked unit is names and owners only.
