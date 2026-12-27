# U4-CUSTOM-PROPS-AUDIT (Dec 26, 2026)

Read-only census of every custom property (ID property) recorded in
`unit4-build/dump/dump-v3.json`, scene and objects, against the locked
Unit 3 source through the same judge. Evidence: `audit.py`, `props.csv`
(743 rows), `known-bad.log`, `run.log`, `rerun.log` (re-run diff-empty).

## What the extractor records, and what it cannot see

Verified in `unit1-inventory/inv_method/dump_build.py`: scene props are
recorded stringified and truncated at 200 chars, object props at 120 chars, keys starting
`_` are skipped, and the object `cycles` key is skipped. No other owner
family is recorded: materials, collections, world, actions, images,
fonts, texts, node_groups and libraries each carry 0 `custom_props`
records in the dump. So every recorded value is a string, a value longer
than the truncation bound loses its tail silently, array and group
contents collapse to a bpy repr, and props on any other owner family
(plus `_`-private and object `cycles` props) are invisible in any dump.

## Known-bad first

KNOWN-BAD PASS plants 33 bad 0, through classify()+judge() together:
NaN/inf/bool/int/float/nested-list/nested-dict/None values NONFINITE,
blank/None/int key FAIL-KEY, duplicate key DUPLICATE-KEY, MATERIAL/
lowercase/plural/list/None owner kind UNKNOWN-OWNER, `_private` and
object `cycles` FAIL-UNRECORDED-KEY, value past the 120 object bound and
past the 200 scene bound FAIL-TRUNC, scene `cycles` repr and array repr
PASS-OPAQUE, clean INT/FLOAT/BOOL/JSON/TEXT PASS. Reference locked
Unit 3 source through the same judge: source 985 judged 985
named_unjudged 0 difference 0, verdicts PASS 979 PASS-OPAQUE 6,
objects 1631 owners 881 scene_props 7.

## Census

u4 source 743 judged 743 named_unjudged 0 difference 0; verdicts PASS 737
PASS-OPAQUE 6; shapes INT 648 BOOL 51 TEXT 25 FLOAT 12 ARRAY-REPR 5
IDPROP-REPR 1 JSON 1; distinct_keys 23 distinct_kv 39. Objects 1376,
owners_with_props 636, owners_empty 740, scene_props 6. Owner kinds
MESH=394 EMPTY=171 FONT=51 CURVE=20; the CAMERA and LIGHT objects carry
none. Synonym key census count_outside 0, owner_kinds_outside 0.

The bulk is bookkeeping: `lesson=628`, every value `4`. The rest is
production metadata the build may or may not read: `background=48`
(all `True`), `arrow_upgraded=20`, the hop family (`arrival_frame`,
`launch_frame`, `contact_frames`, `hop_count`, `gravity_per_frame`,
`arc_height`, 5 each), `photo_surface=3`, `prop=2`, and singletons
`cue`, `front plane`, `type safe`, `projection_frame`, `origin_depth`,
`exit_step`. Scene props: `unit`, `lead_frames`, `preceding frames`,
`c8_key_pull_done`, `retime` (JSON), and `cycles`.

## Finding: six values are opaque, and types are lost

PASS-OPAQUE 6: the 5 `contact_frames` array props record only
`<bpy id property array [3]>` / `[4]>` — the frame numbers themselves
are not in the dump — and the scene `cycles` prop records a bpy repr
with a memory address. Nothing that reads the dump can recover those
contents. Every other value is a stringified scalar, so `background`
`True`, `lesson` `4` and `arc_height` float carry no recorded type;
a GEN check reading the built scene must judge real types there.
max_value_len 147 sits inside the scene bound 200, so no recorded
value is visibly truncated, but a longer source value would truncate
without a marker.

Unit 4 keys with no Unit 3 counterpart: `background`, `projection_frame`,
`origin_depth`, `exit_step`, `c8_key_pull_done`. Unit 3 keys absent here
(`arrow_overlap_k`, `arrow_world`, `crossfade_view`, `print`,
`thickness`, `art_width`, `art_height`, `Edit status`) are that unit's
own metadata, not a carry list.

## Decisions in U4-GEN-INPUTS

(1) GEN custom props are declared by owner+key+value with real types, or
dropped by name; none inherited silently, and the GEN check reads props
back from the built scene re-proving zero NONFINITE/FAIL-KEY/
DUPLICATE-KEY/UNKNOWN-OWNER, since dump values are strings only.
(2) `lesson` bookkeeping either declared per owner family or dropped by
name; it never decides visibility or timing. (3) The hop family and
`background`/`photo_surface` flags: declared with typed values if the
builder reads them, dropped by name if not; `contact_frames` contents
must come from the spec, never the dump repr. (4) Scene props `unit`,
`lead_frames`, `preceding frames`, `retime`, `c8_key_pull_done` declared
or dropped by name; the `cycles` repr string never carries. (5) Props on
owner families the extractor cannot see (materials, meshes, collections,
world, actions) and `_`-private/object-`cycles` props: GEN declares
zero, or each is declared by owner+key before spec fill.

## Named limits

Recorded values are strings truncated at 120 (objects) / 200 (scene);
source types, array/group contents, and any tail past the bound are
unrecorded. Owner families other than scene/objects, `_`-private keys
and the object `cycles` key are invisible in the dump, judged on plants
only. Whether the builder reads any given prop is the spec-fill read;
this audit judges the recorded surface only.
