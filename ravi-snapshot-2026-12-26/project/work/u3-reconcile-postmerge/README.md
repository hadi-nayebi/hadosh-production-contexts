# U3-RECONCILE-POSTMERGE

Cause: the reconcile was written pre-merge. The merge replaced the skeleton
camera rig inputs with the fitted rig the builder reads and recorded the
descriptive fields it dropped in `unit3-build/proof/spec-merge.json`
(`camera.dropped_descriptive`), but the reconcile still demanded every
skeleton marker path resolve in the merged spec. The other rows from the
original failure have since filled or been owned; the live failure was the
dropped rig markers alone (before.log).

Fix, by cause and with no exemption list: `spec_fill_reconcile.py` now reads
the merged shape. A marker under a key the merge proof declares
dropped-descriptive counts dropped only while that key stays absent from the
merged rig and every `camera.copied` successor key is present. A stale
declaration (dropped key present again), a missing successor, a malformed
merge proof, duplicate markers and TODO-table drift all fail by name.
Without a merge proof the pre-merge shape still reconciles as before.
The skill line in section_zero_unit_upgrade Spec fill now states this
instead of the old failing-check owner note, and the command's owner entry
is removed from commands-owners.json because the command passes.

Proof, from PROJ `python3 unit3-build/proof/spec_fill_reconcile.py` (run.log):
markers 128 filled 122 owned 3 dropped 3 bad [].
From PROJ `python3 work/u3-reconcile-postmerge/census.py` (census.log):
source 128 judged 128 named_unjudged 0 difference 0.
From PROJ `python3 work/u3-reconcile-postmerge/plants.py` (plants.log):
plants 11 pass 11 fail 0, covering successor missing, dropped key present,
merge proof removed, wrong-type and overlapping declarations, TODO-table
drift both ways, duplicate and missing marker rows, and the pre-merge shape.
Skill-command runner (runner.log, light run to a scratch results file):
the reconcile row passes; the remaining problems in that log belong to
other commands and owners, outside this job's boundary.

Named limits: the dropped classification trusts the merge proof's
declaration plus successor presence; it does not re-derive that the fitted
rig reproduces the dropped descriptive values (that is the camera rig
proof's read, and the builder never reads the dropped keys). Only the
camera section of the merge proof carries dropped/copied lists today; a
future merge dropping another section's fields fails by name here until
that section declares the same shape.
