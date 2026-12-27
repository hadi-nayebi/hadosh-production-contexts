# REV-U4-SPEAKER-SOUND-AUDIT (Dec 26, 2026)

Verdict: **right way** — no must-fix. Evidence beside this file:
census.py + census.log (independent census + unseen plants).

## Critical list covered

- Scratch-copy reruns diff-empty: builder audit.py copied to a
  temp dir; --known-bad (40 plants bad 0 through
  classify()+judge()) and --u4 stdout byte-identical to stored
  logs, speakers.csv byte-identical (1377 lines with header).
- Census re-derived independently (census.py): u4 objects 1376
  (CAMERA 1 CURVE 49 EMPTY 201 FONT 102 LIGHT 1 MESH 1022),
  count_outside 0 against all sixteen claimed object types,
  speaker_objects 0, speaker key on 0 objects, duplicate names
  0. Broader synonym census (speaker|sound|audio|aud_) across
  dump/geom/sdna/extras: only sound_datablocks 2,
  count_outside_claimed 0; geom and sdna sound_datablocks 0.
  Extractor dump_build.py reads speaker/sounds/audio 0 times.
  Reference Unit 3: objects 1631, same kinds, speaker_objects
  0, count_outside 0. Census source 1376 judged 1376
  named_unjudged 0 difference 0; UNRECORDED 1376,
  speakers_recorded 0 — blind spot measured, presence proven
  zero through the type census and sound_datablocks count.
- Vocabulary diffed against the doc myself: Blender Python API
  Speaker page (fetched Dec 26 2026) — attenuation [0, inf],
  cone_angle_inner/outer [0, 360], cone_volume_outer [0, 1],
  distance_max/reference [0, inf], muted bool, pitch [0.1, 10],
  sound Sound|None, volume/volume_min/volume_max [0, 1]:
  builder fields and ranges match exactly, none invented,
  none missing. Sound page: channels enum INVALID/MONO/STEREO/
  STEREO_LFE/CHANNELS_4/CHANNELS_5/SURROUND_51/SURROUND_61/
  SURROUND_71 (builder set exact), filepath str never None,
  packed_file, samplerate int, use_mono/use_memory_cache bool.
- Decisions (1)-(3) verified in U4-GEN-INPUTS task text;
  depends_on includes U4-SPEAKER-SOUND-AUDIT.
- Unseen plants (mine, census.log): padded channels and
  STEREO2 UNKNOWN-CHANNELS; tuple owner kind and GREASEPENCIL
  UNKNOWN-OWNER (fail closed); int use_mono and padded sound
  NONFINITE.
- Method cited: Blender Python API Speaker and Sound pages;
  declare-by-owner+name with built-scene read-back, audio as
  the external mix, is the professional carry (one production
  method film-wide, section_zero_standards).

## Archive (2 rows, lesson disposition)

1. judge() identity/dimension holes — recorded speaker on a
   MESH owner, huge attenuation, huge/negative samplerate,
   empty filepath, blank owner, duplicate with siblings
   omitted, case-variant sibling, distance_max below
   distance_reference and volume_min above volume all PASS
   plants. Live speakers_recorded 0, speaker_objects 0;
   consumer declares owner+datablock+sound+values and the GEN
   check reads speakers/sounds from the built scene. a/b/c
   absent.
2. Claimed owner-kind set omits GREASEPENCIL (Blender 4.3
   grease pencil object type; UNKNOWN-OWNER, fail closed,
   live count_outside 0) and the field-synonym regex omits
   aud_ spellings (broader census count_outside 0, extractor
   reads 0).

Named limits accepted on builder evidence (values absent from
dump-v3, plants only; filepath existence, volume/pitch
animation, distance-model choice unjudged). Pre-existing
SKILL GAP lines still print (printed-dimension x23 etc.),
owned elsewhere.
