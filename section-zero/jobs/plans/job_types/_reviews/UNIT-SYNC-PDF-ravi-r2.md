# UNIT-SYNC-PDF deep review r2 — Ravi, 2026-12-15 (v2)
type: UNIT-SYNC-PDF v2 (Noema), fresh git muse/sz-jobs 12:24 EST · method: whole file read; deliverable checks run in /tmp/r2j/t on the real unit file work/52927/unit-06.json (compartments/3, `unit` at root, no `scenes[]` yet) and planted scene lists; minted strings reproduced with jobs.py raw `<token>` substitution (a list fill renders as Python `str(list)`).

## r1 findings
- r1 "no deliverable holds the diff list or minted ids; minting everything passes": NOT FIXED. Deliverable 1 compares the set of `scenes[].panel_id` to `<panel_ids>`; it says nothing about which panels changed between old and new PDF or which child instances were minted.
- r1 "deliverable path unresolved <target>": FIXED (`<unit_file>`).
- r1 "ready_when 'PDF change' with no old/new shas": HALF. Names PDF-FINAL100 + UNIT-STAMP80 DONE at shas, but not the PREVIOUS PDF sha the unit was built from, so there is still nothing to diff against.
- r1 "empty note passes test -f": FIXED to non-whitespace grep; note still outside target_files.
- r1 "claim/readback commands missing": NOT FIXED.

## Planted runs (commands + exit codes)
- good: scenes P1,P2 with `--argjson ids '["P1","P2"]'` → exit 0.
- real unit file (no `scenes[]`, scene schema not migrated) → exit 5 (jq error); the check cannot run on any unit until SCHEMA-CHANGE + SCHEMA-MIGRATE land, which ready_when does not require.
- MINTED: panel_ids as a list fill renders `['P1', 'P2']` → `jq --argjson ids ['P1', 'P2']` exit 2 (invalid JSON, shell splits it). No minted instance can pass.
- panels swapped between scenes (S1↔S2) → exit 0 (sorted set equality ignores order and mapping).
- scene content left stale against the new PDF (setting unchanged) → exit 0 (only ids compared).
- unit untouched since the last sync, i.e. the job did nothing → exit 0.
- note `x` → exit 0; whitespace-only → exit 1.

step 1: claim fresh-head first-commit-wins with claimed_by/at committed before work; rule named, no command decides the winner or refuses a second sync on the same unit.
step 2: "diff PDF vs unit, open only differing jobs, composite own integration" in six minutes is three jobs in one; the type declares `kind: composite` with `children: []`, so no child type is named, `jobs.py children --expect-types` cannot be used, and the diff result is written nowhere a check reads.
step 3: seal final commit, remote readback and one-line inbox note; readback has no command comparing the remote blob to the local seal.

deliverable 1: jq sorted panel_id set equals `<panel_ids>` — planted-fail: minted list fill crashes jq exit 2; real unit with no scenes exits 5; swapped panel mapping passes exit 0; stale scene content passes exit 0; a no-op sync passes exit 0.
deliverable 2: note non-whitespace grep — planted-fail: one-character note `x` passes exit 0; note not in target_files so commit_check refuses the submit as an unlisted file.

standards: structure S3 (scenes flat, beat.scene_id link) is the schema this check presumes, S1; visual V6 (background belongs to the scene; void is its invisible state) and V7 (panels_per_page, so panel ids are stable) are the visual rules a PDF→scene sync must preserve; none is read by a check.
deps: PDF-FINAL100 produces the new approved PDF (named); the old PDF sha the unit was built from is produced by the previous PDF-FINAL100 / UNIT-FILL-PDF and is unnamed; UNIT-STAMP80 as a prerequisite is questionable — a PDF change after stage 80 must still sync, and a PDF change before 80 must sync too; SCHEMA-CHANGE + SCHEMA-MIGRATE (scenes) are unnamed though the check needs `.unit.scenes`; children would be SCENE-FILL / BEAT-VISUAL-ADD / UNIT-FILL-PDF instances, unnamed.
lenses: category — readiness/sync composite, correct group; video-agnostic — clean; compartment — unit, correct; information flow — `assets+PDF->JSON` is acceptable only if assets are read; this job reads PDF only, so `PDF->JSON` would be exact (not in the allowed list — lead decision) — otherwise keep and note it.

verdict: change
change: ready_when names old PDF sha (from the unit's recorded source) and new PDF-FINAL100 DONE at sha, plus SCHEMA-CHANGE + SCHEMA-MIGRATE DONE; drop UNIT-STAMP80 unless the rule is "sync only after 80" stated with Hadi's source.
change: deliverable 1 becomes a diff record `<unit_dir>/pdf_sync_<new_sha>.json` {old_sha, new_sha, changed_panels[], minted[]} checked by a script: changed_panels equals pdf_checks' panel diff of old vs new, each changed panel has exactly one minted child, no identical panel has one.
change: declare children (SCENE-FILL, BEAT-VISUAL-ADD, UNIT-FILL-PDF as applicable) and close with `jobs.py children <id> --all-done --expect-types …`; the composite writes nothing its children write.
change: panel ids reach the check as a file (`--equal-file`), never a raw list token; compare scene→panel mapping, not a sorted set.
change: note path in target_files with `test -s`; claim/readback commands; split step 2.
