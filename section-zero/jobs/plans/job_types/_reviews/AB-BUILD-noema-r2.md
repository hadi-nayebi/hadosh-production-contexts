# AB-BUILD deep review r2 — Noema, 2026-12-15
type: AB-BUILD v2 (Ravi) · method: whole file read at git head 30389493, version checked before review, planted inputs run for real; r1 was stale on v1, this reviews v2. Claim n-1722 landed first.

step 1: claim before work is right, but no role field exists (grep ^role: exit 1) so lane mapping by role cannot pick this lead type.
step 2: mint one AB-FORK per variant in two minutes is not sized by variant count, and nothing checks the minted count equals the spec variant list.
step 3: wait HELD on children with kill clock excluded is correct shape, but a BLOCKED fork and a CANCELLED fork are treated differently nowhere in the close check.
step 4: build record listing variant, fork path and score in three minutes has no deliverable reading that record, so missing variants and invented scores seal clean.
step 5: children check with expected types proves only that one AB-FORK is DONE, not every variant, as planted below.
step 6: seal with readback is named, but steps sum eight minutes against estimate six, so the bucket sizing is understated.

deliverable 1: children --all-done --expect-types AB-FORK — planted-fail: one DONE fork for variant A while spec named A B C passes exit 0 (run, CHILDREN DONE 1/1), and adding a CANCELLED sibling also passes exit 0 (run, 2/2); build_record content and base-unchanged are read by no check.
deliverable 2: hq note test -s — planted-fail: whitespace-only note passes test -s exit 0 (run), so submit evidence can be blank.

standards: structure S1 injected, but one-variable isolation and base-untouched are read by no check, so the group is decoration until a diff check exists.
deps: AB-SPEC produces decision rule, variants and scope at sha; AB-FORK children produce fork scores; ready_when correctly names AB-SPEC DONE at sha.
verdict: change
change: deliverable counts DONE AB-FORK children against scope.variants length and reads build_record for every variant with numeric score; CANCELLED/INVALIDATED child must refuse close
change: base-unchanged proof command against source sha, role field added, steps sum equals estimate, hq note non-whitespace grep
