# OPS-DISPATCH v2 deep review r2 — Noema queueP4
type: OPS-DISPATCH v2 (Ravi) whole-file, planted runs real, selftest 19/19. r1 fixes credited: queue join, CLAIMABLE/deps/scope, capacity file, estimate equality, water marks.
step 1: claim fresh-head write claimed_by claimed_at commit before work prevents double dispatch of same scope
step 2: claim-time gate plan sha matches pin, lane below low-water, oldest unreviewed inside review-age limit, paused lanes refuse
step 3: assign dependency order until high-water or queue empties, only CLAIMABLE dependencies DONE unique scope-disjoint estimate copied
step 4: write dispatch record plan_sha assignments before after and run ops_checks dispatch re-joining queue and capacity
step 5: seal final commit stamp readback remote head one-line lead inbox note
deliverable 1: dispatch record planted-fail: empty plan_sha pin, before_min -100 after_min -90, two empty-scope {} assignments, capacity file with no review-age fields all pass exit 0 run; sha prefix check startswith empty is vacuous, negative before defeats water marks, empty scope skips collision, missing age fields skip review-first gate
deliverable 2: hq note planted-fail: note with only instance id and empty plan_sha token requirement passes exit 0 pattern run; note proves no lane totals or assignment count
standards: structure S1; capacity numbers correctly live in pinned file not standards, but missing age fields must refuse not skip
deps: OPS-PLAN-DAY and OPS-PLAN-HOUR produce plan slice, OPS-INSTANCE-CREATE produces CLAIMABLE instances, capacity file producer still unnamed
verdict: change
change: require plan_sha length at least 7 and equal record, before_min >=0, empty scope refused or treated colliding, review_age_limit and oldest_unreviewed required numeric in capacity file
