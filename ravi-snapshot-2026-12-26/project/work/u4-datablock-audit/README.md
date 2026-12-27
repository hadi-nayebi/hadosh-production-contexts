# Unit 4 data-block audit (Dec 26, 2026)

Read-only. Evidence: audit.py, known-bad.log, run.log, rerun.log
(re-run diff-empty), datablocks.csv 1811 rows.

Known-bad first, PASS: plants 19 bad 0 through classify()+judge()
together -- zero-user drawn and zero-user still ZERO-USER, NaN/inf/
bool/string/fractional/negative users NONFINITE, unknown/lowercase/
plural family UNKNOWN-FAMILY near-miss named, duplicate name
DUPLICATE-NAME, linked lib LINKED, packed flag string and NaN drawn
NONFINITE, packed image and text-with-no-users-recorded PASS.
Reference locked Unit 3 source through the same judge: source 2090
judged 2090 named_unjudged 0 difference 0, verdicts PASS 2090,
zero_user 0 linked 0, packed 5, shared_names 6.

Census: source 1811 judged 1811 named_unjudged 0 difference 0.
Families ACTION 427 CAMERA 1 COLLECTION 18 CURVE 49 FONT 91
IMAGE 1 LIGHT 1 MATERIAL 224 MESH 988 TEXT 5 VECTORFONT 5 WORLD 1.
Verdicts PASS 1811. Every family reconciles with the dump counts
dict (curves 140 = CURVE 49 + FONT 91, TextCurve lives in
bpy.data.curves); data_kinds count_outside 0; empty_objects_no_
datablock 201 of objects 1376 named. zero_user 0 linked 0
duplicate_conflicts 0: nothing in the source survives on a fake
user alone and nothing is linked, so GEN inherits no hidden
library state -- every block is a local copy the kit must create
or link deliberately. packed 5: the photo image and the DM Mono,
Fraunces, Lora and Oswald vector fonts are packed into the file;
Bfont Regular is builtin and unpacked (font audit owns its
decision). shared_names 6: the B001 Numbers and B002 English
brass lip / enamel / sides names exist as both FONT data and
MATERIAL, so GEN naming must qualify by family. users_ne_refs 44,
all MATERIAL: slot references on objects exceed the recorded
users count (object-linked slots), so GEN declares material users
from its own slot list, never copies the source users number.
users_max 311 (Bfont Regular), users_one 1604,
users_none_recorded 24 (TEXT 5, COLLECTION 18, WORLD 1: the dump
records no users for those families).

Decisions in U4-GEN-INPUTS: (1) GEN data-blocks created by kit
with declared users, check re-proves zero ZERO-USER, zero LINKED
outside declared library links, zero DUPLICATE-NAME; (2) shared
FONT+MATERIAL names qualified by family in spec; (3) packed image
and fonts carried as declared external files or linked library
assets, never silently packed; (4) material users declared from
GEN slot list; (5) TEXT/COLLECTION/WORLD users declared in GEN
since the dump records none.

Named limits: fake-user flag not in dump (zero_user 0 makes it
moot live; an action with users 1 may be fake-user-held, GEN
declares its actions); drawn basis from the reviewed
drawn-inventory CSV for referencing objects, actions/texts/
collections/world have no drawn basis in the dump; library
records would be judged LINKED by name only, libraries 0 live.
