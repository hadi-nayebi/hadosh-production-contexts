# VAL-ALT-REPIN-B051-B064 row 12765
## STATS
staging_head: 8028f625 queue: 0 (rows 12761 b051-055 bcac4fd8, 12762 b056-060 3733f137, 12763 b061-065 d3f5e30f all landed; combined clock = staging)
validator_errors: 8->2 validator_warnings: 36->36 (same set) new_errors: 0
alt_errors_in_scope_before: 6 (alt-b051 rejoin, alt-b052 fork+rejoin, alt-b053 fork+rejoin, alt-b055 fork) after: 0
repins: alt-b051 rejoin 346.736692->346.858758 slot 6.809291->6.931357; alt-b052 fork 346.736692->346.858758 rejoin 351.244025->351.446891 slot 4.507333->4.588133; alt-b053 fork 351.244025->351.446891 rejoin 357.916504->358.238983 slot 6.672479->6.792092; alt-b055 fork 364.844962->365.291643 slot 8.898439->8.451758
untouched_already_valid: alt-b060 403.825713/411.979378, alt-b062 419.851065/426.976982, alt-b064 434.655086/442.057794
enqueue_id: 1797165746952-VAL-ALT-REPIN-B051-B064 files: 4 spool_ne_base: 4/4 (alt-b051 e125be49->130988e3, alt-b052 387a32c4->fab38157, alt-b053 b044ae8b->0a6b98cf, alt-b055 eb0f9de0->72dee5cd)
json_writes: 4
## CLAIMS
Measured on current staging head 8028f625 with queue 0: the 12762/12763 enqueues and row 12761's b051-055 have all landed, so staging already carries the combined clock (work/12765/root blob-matched to stage state.json rem for b051-055/b056-060/b061-065 and all 7 in-scope alt files; root built from work/12762/root + work/12763 b061-065 overlay).
Validator work/12765/validate-before.out 8 errors/36 warnings; the 6 in-scope alt fork/rejoin lines above were the only alt errors. alt-b060/062/064 already validate on this clock and were not touched. Fork/rejoin numbers only re-pinned via work/12765/repin.py; option content/lengths unchanged (option beats are 0-based relative, option-b length already differed from slot, so slot length changes force no content decision; named in each file's _readme).
Validator work/12765/validate-after.out 2 errors/36 warnings; error diff = exactly the 6 alt lines removed, warnings same set, no new errors. Remaining errors: B061 contiguity (starts 411.979378, B060 ends 412.574900) owned by cascade row 13272, and the local-mirror asset artifact ravi-b035-1.
CASCADE NOTE: row 13272 will absorb 0.595522s inside b061-065, moving B061 start 411.979378 -> 412.574900 with B065 end fixed at 449.040107. alt-b060 rejoin was deliberately NOT pre-pinned to 412.574900 here (that would error against the current B061 start); 13272's measurable owns re-pinning alt-b060/062/064 in its own enqueue, so no pin set by this row sits on a post-cascade clock.
Enqueue 1797165746952-VAL-ALT-REPIN-B051-B064, --base-from pristine work/12765/pristine, spool != base 4/4. No beat fragments touched, no GitHub calls, never live.
