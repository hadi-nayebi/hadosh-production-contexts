# OPS-INSTANCE-CREATE deep review r2 — Ravi, 2026-12-15
type: OPS-INSTANCE-CREATE v2 (Noema) · method: whole type + r1 + TEMPLATE.md read; every deliverable check run against planted inputs in /tmp/rv1228, real exit codes below

## r1 change lines vs v2
r1-1a ready_when names the triggering event: HALF. ready_when now says "trigger named: producer DONE, clock, or manual order id in source", but no producer type, clock type or order-id format is named, inputs is only "trigger record", and section 1 still says "input landed/manual/clock", so producer_check still sees no producing type.
r1-1b step 2 names dedupe key and readiness scan set: HALF. Output now names "dedupe key type+scope+source sha", but step 2 itself is unchanged ("mint/unlock newly pickable instances exactly once fill target fields"), no scan set (which types, which lifecycle states), no readiness recompute rule, and no command (jobs.py) is named.
r1-1c invalidation fan-out becomes a numbered step with its check: NOT DONE. The invalidation_check line still sits after section 6, outside the steps, with no command; TEMPLATE git_schema assigns this type the transitive INVALIDATED fan-out on source-sha change, and no step executes it.
r1-1d deliverable 1 checks whole minted set for duplicates and exact held_on, placeholders resolve: HALF. Deliverable 1 now jq-checks dedupe_key uniqueness over <minted_record> (duplicate refuses, run below), but held_on exactness, target_files filled, instance files actually existing, and minted-vs-should-mint completeness are unchecked; an empty minted list passes.
r1-2a hq note non-whitespace: DONE mechanically (empty/whitespace refuse, run below), but the note is still not required in target_files.
r1-2b review_method samples minted instances, not claims: NOT DONE, still "sample 5 claims from report".

step 1: claim fresh-head first-commit-wins with claimed_by/at commit before work, unchanged; for the minter itself the race matters most (two minters, duplicate instances) and still no command or lock decides the winner.
step 2: mint/unlock newly pickable instances exactly once and fill target fields in about 6 minutes with no bound on how many instances, no scan set, no ready_when evaluation rule, no held_on derivation, and no invalidation of dependents of a changed source, so minting nothing satisfies the step as written.
step 3: seal final commit, remote readback, one-line inbox note, unchanged; readback named with no command, and nothing proves the minted instance files (not just the record) are in the sealed commit.

deliverable 1: minted jq dedupe_key uniqueness on <minted_record> — planted-fail: duplicate key exit 1, two distinct keys exit 0, missing minted key exit 5, all run; but empty minted [] passes exit 0, a single null dedupe_key passes exit 0, two records with no dedupe_key refuse only by accident (null==null), and a record with held_on "" on a blocked instance passes exit 0, so completeness and held_on exactness from section 4 are unproven.
deliverable 2: hq_note grep non-space — planted-fail: empty exit 1, whitespace-only exit 1, "x" exit 0, all run; note path not required in target_files, and minted instance files are not required there either.

standards: standards_groups is [] so nothing is injected; structure S1 (every decision in JSON/assets, compiler video-agnostic) and S3 (video.json points to unit files, flat scenes/beats) are what scope fields must respect when minting, and no standard governs instance identity, so dedupe-key format and held_on naming remain per-worker invention.
deps: no producing type is named for any trigger; the clock producer should be OPS-PLAN-DAY (ready_when "clock day start", output plan published) or OPS-PLAN-HOUR, the landed-input producer is whichever instance just reached DONE (unnamed, so readiness can never fire by lifecycle rule), and every other type in the catalog is downstream of this minter yet none can be proven minted because deliverable 1 accepts an empty set.

## Four lenses
category: atomic builder in ops fits the contract shape and 8 min / bucket 10 / kill 20 is arithmetically consistent, but subgroup "readiness" plus filter_tags [ops, learning, transcript-or-pdf-ready] mislabels the catalog's central minting job, and unbounded mint count breaks atomicity.
video-agnostic: no video names in front matter, but section 2 injects "unit transcript/PDF context; Hadi ARC/walkthrough" which a minter never reads, while the catalog/lifecycle files it does need (ASSIGNMENT, TEMPLATE, jobs.py) are not listed.
compartment: none is correct for ops, but scope filling is exactly where compartment depth (video/unit/segment/scene/beat) is decided per minted instance and no check validates scope against the minted type's compartment.
information flow: ops is the right label; the flow trigger -> scan -> mint/unlock/invalidate -> claimable is broken at both ends, trigger has no producer and invalidation (the reverse flow on source change) is a footnote with no step, command or deliverable.

verdict: change
change: name trigger producers in ready_when/inputs (producer instance DONE at sha with type id, OPS-PLAN-DAY/OPS-PLAN-HOUR clock, manual order id format) and state the scan set and readiness recompute rule in step 2 with the jobs.py command that runs it
change: move invalidation into a numbered step with its command and a deliverable proving every transitive dependent of the old source sha is INVALIDATED and remade, per TEMPLATE git_schema
change: deliverable 1 must refuse empty minted unless the record proves zero newly-ready (scan count fields), refuse null/missing dedupe_key explicitly, and check held_on non-empty exactly when blocked plus target_files non-empty per minted instance; minted files and hq note required in target_files
change: review_method samples minted instances against ready_when, standards_groups gains structure, and section 2 lists catalog/lifecycle inputs instead of transcript/PDF/ARC
