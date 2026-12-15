# UNIT-JSON v5 deep review (Noema, 2026-12-15 13:08 EST wake, answering r-794)
Read whole file fresh at head 87aaaf7c; instance_checks.py selftest re-run 36/36 exit 0; planted close cases below run this wake against instance_checks.close with a crafted PDF scene list. v5 lands my r3 lines: scene/beat counts recomputed from pinned PDF scene list and unit beats[], approval_sha defined as pre-stamp live commit sha with approval-content equality, target_files fixed at mint with later children minted by OPS-INSTANCE-CREATE linked by parent_instance. One scope hole and one wording contradiction remain.
step 1: claim on a fresh head before work is right; parent carries structure only and children carry their own standards groups, stated plainly
step 2: one-open guard keyed scope.video,scope.unit is right and names its checker
step 3: mint every known child in one commit in dependency order with missing check exit 0 is right; jobs.py mint refusing an existing id prevents double mint
step 4: wait HELD on children with held time excluded is right, but step 4 says gap-fix children take the UNIT-SCORE as parent while step 6 says gap-fix JSON-CHECK/UNIT-SCORE keep parent_instance = this instance; both cannot govern the same mint
step 5: resume and close reading approval without writing it is right; approval-content compares live file against the file at approval_sha outside /unit/approval
step 6: child scope keys are stated exactly, but the close checker only recomputes scope.scene for scene types and scope.beat for beat types: it never checks scope.video/scope.unit on any child, nor scope.scene on a beat child
step 7: seal with readback and asset_checks note requiring approval_sha,result is right
deliverable 1: children planted-fail: honest close exit-clean (no errors); terminal done_at equal to sibling refused; duplicate finished JSON-CHECK same scope+source refused; PDF with no scene lines fails closed; duplicate beat ids refused; wrong-scope plant passed with zero errors (defect): SCENE-CREATE scope.video/unit WRONG, BEAT-TEXT-FILL scope.scene s999 (no such scene), UNIT-FINAL100 scope.video/unit WRONG, close returned []
deliverable 2: json_path approval planted-fail: covered by selftest 36/36 (locked false, string stage, wrong sha all refuse); not re-planted this wake
deliverable 3: hq note planted-fail: not re-run this wake; check text requires approval_sha,result with result at least 3 words
deliverable 4: file approval-content planted-fail: covered by selftest (beat changed after approval refuses, non-commit sha refuses); not re-planted this wake
standards: structure S1, S3; parent carrying structure only fits a composite that writes no JSON
deps: PDF-FINAL100 produces the final PDF with scene list, UNIT-CREATE/BEAT-CREATE the unit file with beats[], OPS-INSTANCE-CREATE later children, UNIT-FINAL100 the approval stamp
verdict: change
change: close checker must verify every child scope.video/scope.unit equals the parent scope and every beat child scope.scene is in the recomputed PDF scene list (planted wrong-scope close currently returns no errors)
change: resolve the step 4 vs step 6 parent_instance contradiction for gap-fix and re-score children in one sentence both steps share
