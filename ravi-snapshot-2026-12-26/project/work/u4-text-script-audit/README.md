# U4-TEXT-SCRIPT-AUDIT (Dec 26, 2026)

Read-only census of text/script datablocks and app handlers recorded in
`unit4-build/dump/dump-v3.json`, judged by the same classify()+judge() as
the locked Unit 3 reference (`unit3-build/dump/dump-v9.json`). No Blender,
spec, pins or delivery touched. Method: evidence-first re-derivation from
the dump and the extractor source; vocabulary from the Blender Python API
Text page (fetched Dec 26 2026): use_module boolean default False, "Run
this text as a Python script on loading"; filepath string never None;
indentation enum TABS/SPACES. Declare-by-name with built-scene read-back
is the professional carry, as in the sibling datablock audits.

## Known-bad first

KNOWN-BAD PASS plants 42 bad 0 through classify()+judge(): duplicate,
blank, whitespace, padded, None and list names NONFINITE; NaN, inf,
bool, string, negative, fractional and None lengths NONFINITE;
use_module True AUTORUN, use_module 1 or "yes" NONFINITE; filepath None
or list NONFINITE; lowercase, MIXED and list indentation
UNKNOWN-INDENTATION; a .py name SCRIPT-UNDECLARED; an unclaimed text
name OTHER-TEXT; plural, uppercase and missing kind UNKNOWN-KIND;
depsgraph_update_post, LOAD_POST and load-post UNKNOWN-HANDLER; handler
functions as string, None, blank entry, duplicate entry and None list
NONFINITE; a non-internal or frame-change handler HANDLER-PRESENT.

## Census

u4 source 10 judged 10 named_unjudged 0 difference 0 (5 text records +
5 handler kinds). Verdicts PASS-LICENCE 4, PASS-NOTE 1, PASS-EMPTY 4,
PASS-INTERNAL 1. texts_recorded 5, counts_texts 5, text_lengths
[3584, 4390, 4391, 4391, 4423], scripts_recorded 0.
handler_kinds_recorded 5, handler_functions 1, load_post
['_on_blendfile_load_post'] — Blender's internal module loader, the only
handler function anywhere; frame_change_pre, frame_change_post,
render_pre and render_post are all empty. Reference Unit 3: source 10
judged 10 named_unjudged 0 difference 0, same verdicts,
reference_u3_text_lengths [4390, 4391, 4391, 4423, 7230] — the four
licence lengths identical, the START HERE note shorter in Unit 4.
Re-run diff-empty, texts.csv byte-identical, texts_csv_rows 10.

## Finding: name and length only; auto-run invisible

The extractor records texts as [name, len(as_string())] and nothing
else: use_module_recorded 0, filepath_recorded 0, content_recorded 0,
users_recorded 0, library_recorded 0; extractor_reads use_module 0,
as_string 1, bpy.data.texts 1, bpy.app.handlers 1. So whether any of the
5 texts runs as a Python script on loading (use_module), points at an
external file, or is linked from a library is unrecorded — judged on
plants only. Presence and identity are measured: four font licence
texts matching the packed fonts, one START HERE note, no .py name.
Handlers are recorded for exactly 5 kinds; every other
bpy.app.handlers kind (depsgraph, save, undo families) is unrecorded by
construction. Synonym census across dump/geom/sdna/extras:
field_synonyms claimed_handler_key 1 count_outside 0 (the one
"persistent" hit is the Cycles persistent-data key, named and claimed).

## Decisions for U4-GEN-INPUTS

(1) GEN texts declared by name with length and content source, or zero
by declaration; the four OFL licence texts and the START HERE note are
declared by name or dropped by name, never carried silently.
(2) No auto-run scripts: GEN use_module False on every text, declared
explicitly; GEN check reads texts from the built scene re-proving zero
AUTORUN, SCRIPT-UNDECLARED, OTHER-TEXT, UNKNOWN-INDENTATION and
NONFINITE, and a .py text or use_module True refused by name.
(3) GEN handlers declared by kind with function names, or empty by
declaration; only the internal load_post loader may appear undeclared,
any other handler function refused by name, and handler kinds beyond
the recorded 5 declared explicitly or proven empty in the built scene.

## Named limits

Text content, filepath, use_module, indentation, users, fake-user and
library state absent from every dump file, judged on plants only;
whether a licence text's content matches its font's licence unjudged
(length only); handler kinds beyond the recorded 5 and handler
persistence unmeasured by design (no Blender); START HERE content
difference between units named by length only.
