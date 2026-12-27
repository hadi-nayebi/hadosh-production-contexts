# U3-INTENDED-DIFF-FIELDS — evidence

Job: fill missing known_bad/pattern on the 8 post-skeleton intended-difference
entries, re-pin compare, check_skeleton live, catalogue rerun. Report-tier;
nothing in front of Blender; delivered files untouched.

## Known-bad first
From PROJ `python3 unit3-build/spec/check_skeleton.py` (under cpulock, waited
183.7 s) → `before.log`, rc 1. LIVE problems 490 = 477 camera-container +
2 leaders read-site + **11 intended known_bad/pattern missing** (the job's
known-bad, all named). Count command: parse the `LIVE FAIL [...]` line of
before.log/after.log with ast.literal_eval and bucket by substring (run
2026-12-26 ~07:55 EST; output in the job report).

## Change
`edit_fields.py` writes exactly 11 fields on 8 entries in
`unit3-build/spec/intended-differences.json`, each from that entry's own
what/proof; emphasis-on-word / exit-shrink-14f known_bads from the audit rows
those entries cite (unit3-build/method_audit.json U3-45/48/57, U3-02/03).
Pattern values are descriptive (the post-skeleton entries have no FIX-PATTERNS
P-code; leader-rig-ends already carried P3/P4, workshop-sign-linked W2).
Pre copy: `pre/intended-differences.json` (SHA 8c318637…); live after edit
d1efad7c…. Diff confined to the 11 added fields (probe asserts stripping them
reproduces pre exactly). Hostile rerun refused by name, SHA unchanged
(`hostile-rerun.log`).

## Re-pin (honest, pin_compare --write only)
`repin.sh` under cpulock → `repin.log`: unit + c01–c06 all honest PASS,
5 inputs each, pinned_by U3-INTENDED-DIFF-FIELDS. c06 included because its pin
also hashes intended-differences.json. Note: the unit pin was already stale on
intended-differences before this edit (ac13f071… vs pre-edit live 8c318637…);
pre pins in `pre-pins/`. Compare verdicts unchanged (all PASS, same frame
ranges as the rebind pins).

## Proof
- Probe: from PROJ `python3 work/u3-intended-diff-fields/probe.py` →
  `probe.log`, **PROBE ALL PASS** (85 PASS): all 15 entries carry
  proof/known_bad/span/pattern; diff confined; every pin input + script SHA
  matches live; 7 hostile plants (known_bad removed/blank/falsy-list, pattern
  emptied/null, empty differences, differences missing) refused by name via
  check_skeleton.check on in-memory copies.
- After: from PROJ `python3 unit3-build/spec/check_skeleton.py` →
  `after.log`, rc 1, LIVE problems **479 = 490 − 11**: intended-field problems
  11 → 0, no new problem of any kind.
- Catalogue: from PROJ `python3 unit3-build/spec/catalogue_u3.py` →
  `catalogue.log`, **OOM-killed rc 137 three times** (twice in a batch, once
  alone under cpulock after a 55.7 s wait). Last surviving run
  unit3-build/spec/catalogue_u3.log (Dec 25 21:26): mutants 4776, holes 0,
  assert_all_fail PASS — but that predates this edit, so it is not proof for
  it. The intended-difference rule itself is hostile-probed in probe.py above
  (7 plants refused by name); the full catalogue over the whole spec no
  longer fits the 6 GiB cell. Disposition: owner job U3-CATALOGUE-U3-OOM
  registered in the same jobsdb batch (stream/chunk mutants or drop the
  probe+assert double run; never cap sites silently).

## Named limit (rule 12)
check_skeleton live does **not** PASS overall: 479 pre-existing live problems
remain — 477 "consumer expects a container at camera.json:rig.aim_remap_keys/
dolly_keys[…].ipo/h1/h2, spec has 'BEZIER'/'FREE'" + 2 "consumer read site
leaders.json:constraint/shadow missing". Census: before.log/after.log counts
above; they were absent at U3-CHECK-SKELETON-LIVE (only the 11 then) and are
identical before/after this job, so this edit neither caused nor can fix them
inside its boundary (out of scope: spec content decisions; the fix is in the
consumer scan or camera/leaders spec shape, a different consumer). Must-fix
test: (a) Hadi sees nothing wrong — report-tier check only, film/delivery
untouched; (b) no Hadi rule broken by this job; (c) downstream data: pins were
re-pinned honestly and compare PASSes, so no wrong data feeds forward.
Disposition: owner job U3-SKELETON-LIVE-CONSUMER-SHAPE registered in the same
jobsdb batch as code-done.

## Boundary held
Only intended-differences.json fields + 7 compare pins changed. No compare
verdict change, no spec content decision, no Blender, delivered files frozen
(never opened for writing), heavy steps under render-slot/cpulock.
Wall time queue-dominated: cpulock waits 183.7 s + ~300 s (repin) + 272.3 s +
163.1 s measured in logs; work itself inside the 10-min estimate.
