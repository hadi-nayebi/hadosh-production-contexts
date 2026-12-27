# U4-COMPARE-FIX

Cause: the compare was ported from Unit 3, where every declared head was a
boat head or a history rod head with a built name carrying the pipe suffix.
Unit 4 declares same-name axis heads that GEN keeps unrenamed, starting with
the speed-axis head drawn in chunk one. The head judge split the GEN name on
the pipe and indexed the missing piece, so the compare crashed and no verdict
or pin could exist.

Fix in `unit4-build/compare_gen_u4.py`: one dispatch by GEN name shape. A boat
suffix goes to the boat judge, a history rod suffix to the rod judge, and
every other shape is refused once per object by name, with the entry and the
drawn-frame count, instead of crashing or silently skipping geometry. Missing
head, rod, shaft, boat declaration and rod declaration inputs refuse the same
way. Refusals lead the capped proof list and are printed, and the proof now
carries fail counts by kind. The declaration decision itself belongs to
owner U4-AXIS-HEAD-JUDGE.

Evidence beside this file: the chunk-one compare log and proof, the summary
log, the known-bad plant log, the existing selftest log, and the backup hash.
Reproduce from PROJ with the compare command in the job record, then
`python3 work/u4-compare-fix/summarize.py` and
`python3 work/u4-compare-fix/known_bads_head_dispatch.py`.
