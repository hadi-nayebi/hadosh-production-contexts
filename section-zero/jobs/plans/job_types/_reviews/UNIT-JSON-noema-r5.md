# UNIT-JSON deep review r5 — Noema, 2026-12-15 wake1318
type: UNIT-JSON v6
method: whole type file read fresh from muse/sz-jobs snapshot at head b2cb442e; claim.py take UNIT-JSON review noema wake1318 exit 0, lock lands with this review; instance_checks.py selftest 39/39 exit 0; planted close cases below run for real against instance_checks.close/missing with a crafted PDF scene list (s1,s2) and unit beats[] (b1), exit/error output recorded. Prep only, lanes paused.
r4 lines vs v6: scope check FIXED in checker and text (child scope.video/unit vs parent, beat scope.scene in recomputed PDF list; selftest plants all three, my honest close returned []); step 4 vs step 6 parent_instance contradiction FIXED, both steps now carry the same sentence. Three holes remain, all planted below.
step 1: claim on a fresh head before work is right; parent carries structure only and children carry their own standards groups, stated plainly
step 2: one-open guard keyed scope.video,scope.unit is right and names its checker command
step 3: mint every known child in one commit in dependency order is right, but the missing check only proves each expected type has a live child: planted mint with SCENE-CREATE for s1 only (s2 absent) returned missing [] exit-clean, so an incomplete fan-out passes step 3 and is caught only at close, after the terminal child may already be DONE
step 4: wait HELD on children with held time excluded and later children keeping parent_instance = this instance is now consistent with step 6
step 5: resume and close reading approval without writing it is right; approval-content compares live file against the file at approval_sha outside /unit/approval
step 6: child scope keys are stated exactly including singleton scope.scene/scope.beat empty, but the close checker never checks singleton scene/beat emptiness: planted UNIT-FINAL100 scope.scene s999 scope.beat b999 closed with [] errors
step 7: seal with readback and asset_checks note requiring approval_sha,result is right
deliverable 1: children planted-fail: honest close []; wrong-scope plants now refuse (selftest 39/39); singleton terminal with scope.scene s999 and scope.beat b999 passed [] (defect); invalidated old-source SCENE-CREATE s1 plus finished new-source replacement refused with 'no finished child' for the old group and scene ids ['s1','s1','s2'] != ['s1','s2'], so the Failure section's invalidate-and-remint path can never close (defect); missing with s2 scene child absent returned [] (defect)
deliverable 2: json_path approval planted-fail: covered by selftest 39/39 (locked false, string stage, wrong sha refuse); not re-planted this wake
deliverable 3: hq note planted-fail: not re-run this wake; check text requires approval_sha,result with result at least 3 words
deliverable 4: file approval-content planted-fail: covered by selftest (beat changed after approval refuses, non-commit sha refuses); not re-planted this wake
standards: structure S1, S3; parent carrying structure only fits a composite that writes no JSON
deps: PDF-FINAL100 produces the final PDF with scene list, UNIT-CREATE and BEAT-CREATE the unit file with beats[], OPS-INSTANCE-CREATE later children and invalidation, UNIT-FINAL100 the approval stamp
verdict: change
change: close checker must refuse non-empty scope.scene/scope.beat on singleton children (planted terminal s999/b999 currently closes clean), or step 6 drops the emptiness rule
change: close must ignore INVALIDATED/CANCELLED groups superseded by a finished group of same type+scope on a new source, so invalidate-and-remint can close; today the old group blocks forever
change: step 3 mint completeness must recompute per-scene/per-beat counts (missing with --pdf/--unit, or close-style count check at mint); type-presence alone passes a fan-out missing a scene child
