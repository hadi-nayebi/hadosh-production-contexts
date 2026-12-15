# SCHEMA-CHANGE deep review r3 — Ravi, 2026-12-15 (v3)
type: SCHEMA-CHANGE v3 (Noema, json/SCHEMA-CHANGE.md) · method: whole file read, r2 change lines re-audited, every deliverable check run verbatim (tokens substituted) in /tmp/r3h; json_checks.py usage re-read (ptr/ids/len/eq/diff-scope/selftest, no validate); check_types.py now 0 defects overall.

## r2 findings -> v3 status
- side_chats roles and instance_fill tokens: FIXED ([builder, reviewer]; schema/new/old/hadi_ref/lead_inbox resolve).
- validate subcommand, migration count deliverable, hadi_ref binding, visual group, film_or_system, info_flow, 20-min atomic: NOT FIXED. The core proof is still unrunnable in v3.

step 1: Claim fresh-head first-commit-wins with claimed_by/at committed before work, but no command decides the winner and nothing at claim verifies the Hadi approval ref against the SCHEMA-DIAGNOSE instance depended on.
step 2: change schema version bump migration plan in ~18 minutes writes the migration plan and count nowhere a check can read, creates no new/old shape fixtures bound to the diagnosed delta, and estimated 20 / bucket 20 breaks the <=10-minute atomic instance rule.
step 3: Seal final commit with remote readback and one-line inbox note names no readback command, and the note carrying hadi_ref is never required inside target_files although Done-check says the commit touches exactly target_files.

deliverable 1: schema_accepts runs json_checks.py validate, which does not exist; planted-fail: a valid new-shape file exits 2 and a missing new-shape file also exits 2, so a correct schema change can never pass this check.
deliverable 2: schema_refuses_old is a bare negation of the same missing subcommand; planted-fail: old-shape file exits 0 and missing old-shape plus missing schema files also exit 0, so refusal-for-shape is indistinguishable from usage error.
deliverable 3: hadi_ref grep is unquoted and self-asserted in the worker's own note; planted-fail: any worker-typed ref string exits 0 while a ref containing spaces exits 1, and nothing binds the string to the diagnose instance or a Hadi-Ref trailer.
deliverable 4: hq_note grep non-whitespace is redundant beside deliverable 3 on the same note; planted-fail: a one-character x note exits 0 (whitespace-only correctly exits 1), proving nothing about migration count, version bump or target_files membership.

standards: structure S1 (every decision in JSON; the schema defines those decisions) and S3 (unit file shape a real migrated fixture must take) fit; visual V6 (background belongs to the scene) is injected with no visual decision in this job, diluting claim context, and no deliverable reads any cited standard.
deps: SCHEMA-DIAGNOSE produces diagnosis, Hadi approval ref, instance count and cost; SCHEMA-MIGRATE consumes this type DONE at sha and needs exactly the migration count no deliverable holds.
lens category: builder role is right, but film_or_system film is wrong for a schema change (system) and a 20-minute atomic breaks the catalog sizing rule; split edit from migration counting or justify with numbers.
lens video-agnostic: clean of video names, but new_shape_file/old_shape_file fixtures are unbound to the diagnosis or any real unit file, so a trivial fixture pair would pass once validate exists.
lens compartment: video is correct because schema governs every unit, yet both accept/refuse checks point at schema_file while the version bump itself is checked nowhere.
lens information-flow: assets+PDF->JSON is wrong — inputs are a diagnosis and an approval, no assets or PDF enter; the flow out to the migration carries no count, plan or fixture provenance.
verdict: change
change: build json_checks.py validate as a script job with planted tests (accepts-new exit 0, refuses-old a positive finding exit 1 distinct from usage exit 2), or prove acceptance with existing eq/ptr checks on schema version and new keys in a real migrated unit; remove the bare negation
change: add a deliverable holding migration instance count and plan (file plus check) for the consumer, bind new/old fixtures to the diagnosed delta, and check the schema version actually bumped
change: quote and bind hadi_ref to the diagnose instance, require the note in target_files, drop the visual standards group, film_or_system system, honest info_flow, and estimate <=10 or split the type
