# REV-U3-RECONCILE-POSTMERGE

Verdict: **right way** — no must-fix. Evidence: census.py/census.log
beside this file (live run, rerun identical, independent census, reviewer
plants on temp copies made with copyfile of spec/ + fill map + merge proof).

Critical list covered:
- Real product: from PROJ `python3 unit3-build/proof/spec_fill_reconcile.py`
  rc 0, markers 128 filled 122 owned 3 dropped 3 bad []; rerun identical.
  Builder run/census/plants logs match (plants 11 pass 11 fail 0).
- No exemption list: dropped keys are read from
  `unit3-build/proof/spec-merge.json` camera.dropped_descriptive
  (method, moves, keys; none present in rig), and a dropped marker counts
  only while every camera.copied successor (13 keys) is present in rig,
  none missing, none TODO-valued. Stale declaration, missing successor,
  malformed/overlapping declaration, duplicate/missing marker rows and
  TODO-table drift both ways fail by name (builder plants, re-read).
- Census: markers 128 unique 128 across 16 spec files; tsv rows 3 =
  owned 3. Drop/copied synonym census over merge-proof section keys:
  copied, dropped_descriptive, remap_keys_dropped_fill_index;
  count_outside claimed 1 — that key declares fill indices dropped from
  remap keys, not rig fields, so no second dropped-key declaration hides.
  Rig key reframe_for_map_true_xy is undeclared in copied; the claim
  enumerates markers, not rig keys, so it is outside this boundary.
- Reviewer unseen plants: dropped-descriptive (hyphen) and
  Dropped_Descriptive (case) declarations refused by name; copied
  non-string member refused by name; rig not an object rc 1; dropped
  prefix-sibling marker (rig.movesXYZ.frames) rc 1; successor
  dolly_keys set TODO_DUMP rc 1 (its own marker reads owned, not in TSV).
- Skill line: section_zero_unit_upgrade Spec fill (line 101) states the
  merged-shape rule and the command; commands-owners.json has no
  spec_fill_reconcile entry (grep rc 1); runner.log shows the reconcile
  row rc 0 from PROJ, remaining problems owned elsewhere.
- Method: declaration-driven contract after a schema change, not a
  hand exemption list — the merge proof is the single record of what was
  dropped and what replaced it, and the check fails when declaration and
  merged spec disagree (parallel change / expand-contract:
  https://martinfowler.com/bliki/ParallelChange.html ; reproducible
  re-derivation: https://reproducible-builds.org/events/berlin2016/reproduciblebuildsdefinitionII/ ).

Archive (2 rows, dropped with reasons in review-archive.jsonl):
- copied list repeats pass (dropped repeats refuse): live copied 13
  unique, a repeat changes no verdict; no consumer reads the list.
- TODO value with a leading space reads filled: live TODO values are
  exact TODO_DUMP prefixes written by the spec tools; census tsv=owned.
Named limits accepted on builder evidence (not re-archived): dropped
classification trusts declaration + successor presence, not re-deriving
the fitted rig; only the camera section declares dropped/copied today,
another section dropping fields fails by name until it declares.
