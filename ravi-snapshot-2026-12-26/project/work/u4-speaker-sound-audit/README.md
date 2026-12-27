# Unit 4 speaker and sound audit (Dec 26, 2026)

Read-only prep for U4-GEN-INPUTS. No Blender, spec, pins or
delivery touched. Evidence: audit.py, known-bad.log, run.log,
rerun.log (diff-empty, CSV byte-identical), speakers.csv
1376 rows.

## Method

Blender API Speaker and Sound pages (docs.blender.org, fetched
Dec 26 2026): a SPEAKER object carries a Speaker datablock
(sound or None, volume family in [0, 1], pitch in [0.1, 10],
attenuation and distances in [0, inf], cone angles in
[0, 360], muted bool); a Sound datablock carries filepath
(never None), packed_file, samplerate, channels enum
INVALID/MONO/STEREO/STEREO_LFE/CHANNELS_4/CHANNELS_5/
SURROUND_51/SURROUND_61/SURROUND_71. Film audio stays the
external mix; GEN speakers/sounds are declared or zero.

## Known-bad first

KNOWN-BAD PASS plants 40 bad 0 through classify()+judge():
duplicate/blank/whitespace/padded speaker, blank/list sound,
NaN volume, inf pitch, bool/string values, int muted/packed,
none filepath, bool/float samplerate NONFINITE; lowercase/
plural/joined/list channels UNKNOWN-CHANNELS; volume above
one, pitch outside [0.1, 10], cone above 360, negative
attenuation, volume_min above volume_max, cone inner above
outer FAIL-RANGE; plural/lowercase/joined/unhashable owner
UNKNOWN-OWNER; field absent UNRECORDED.

## Census

u4 source 1376 judged 1376 named_unjudged 0 difference 0.
Verdicts UNRECORDED 1376, speakers_recorded 0,
speaker_objects 0, owners_unrecorded 1376. Owner kinds
CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022,
count_outside 0 against all sixteen claimed object types.
field_synonyms claimed_sound_datablocks 2 count_outside 0
across dump/geom/sdna/extras; top_level_keys 16 and
counts_keys 13 name no speaker or sounds family;
extractor_speaker_reads 0 extractor_sounds_reads 0.

## Finding

The speaker/sound fields are a blind spot in dump-v3, same
shape as vertex groups — but presence is measured zero through
two other channels: the object-type census records SPEAKER
objects directly and speaker_objects is 0, and
geom_sound_datablocks 0 with sdna_sound_datablocks 0 counts
Sound datablocks in the source blend. Nothing in the unit can
play audio from inside the scene; the external mix is the only
audio path, matching the sequencer audit. Locked Unit 3
reference, same judge: source 1631 judged 1631
named_unjudged 0 difference 0, UNRECORDED 1631,
speakers_recorded 0, speaker_objects 0, count_outside 0.

## Decisions written into U4-GEN-INPUTS

(1) GEN speakers declared by owner and datablock name with
sound named or None, or zero by declaration; GEN check reads
speakers and sounds from the built scene re-proving zero
NONFINITE/UNKNOWN-CHANNELS/FAIL-RANGE/UNKNOWN-OWNER.
(2) Speaker values declared (volume, volume_min, volume_max,
pitch, attenuation, cone angles, cone_volume_outer, distances,
muted) and sound declared with filepath, packed state,
channels and samplerate, or dropped by name; a declared
filepath must exist or be packed, never a silent missing file.
(3) Audio stays the external mix: a GEN speaker or sound with
no declared consumer in the mix plan refused by name, and the
built-scene speaker-object and sound-datablock counts re-prove
the declared zero.

## Named limits

Speaker names, sound names, filepaths, packed state and every
speaker/sound value are absent from dump-v3 and judged on
plants only; whether a declared filepath exists on disk,
volume/pitch animation and distance-model choice are unjudged
here. Whether any source-blend speaker exists beyond the
type census and sound_datablocks count is measured zero by
those two channels, not by the blind fields.
